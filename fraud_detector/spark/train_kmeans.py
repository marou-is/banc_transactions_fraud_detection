import numpy as np
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import DoubleType
from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import BinaryClassificationEvaluator

spark = SparkSession.builder.appName("fraud-kmeans").getOrCreate()
df = spark.read.parquet("hdfs:///user/maria_dev/fraud/prepared")

cols = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest",
        "newbalanceDest", "errOrig", "errDest", "nb_tx", "avg_amt",
        "max_amt", "nb_risky", "ratio_avg"]
# les montants sont tres asymetriques : signe * log(1+|x|)
for c in cols:
    df = df.withColumn(c, F.signum(F.col(c)) * F.log1p(F.abs(F.col(c))))

train, test = df.randomSplit([0.8, 0.2], seed=42)
sample = train.sample(False, 0.2, seed=42)          # allege la VM

prep = Pipeline(stages=[
    VectorAssembler(inputCols=cols, outputCol="raw"),
    StandardScaler(inputCol="raw", outputCol="features", withMean=True, withStd=True),
]).fit(sample)
sample = prep.transform(sample).cache()
test = prep.transform(test)

km = KMeans(k=8, seed=42, featuresCol="features", maxIter=30).fit(sample)
centers = [np.array(c) for c in km.clusterCenters()]

score = F.udf(lambda v, c: float(np.linalg.norm(v.toArray() - centers[c])), DoubleType())

s_train = km.transform(sample).withColumn("score", score("features", "prediction"))
s_test = km.transform(test).withColumn("score", score("features", "prediction")).cache()

# seuil fixe SANS le label : 99,7e percentile des scores d'entrainement
thr = s_train.approxQuantile("score", [0.997], 0.001)[0]
s_test = s_test.withColumn("pred_anom", (F.col("score") > thr).cast("double"))

tp = s_test.filter("label=1 AND pred_anom=1").count()
fp = s_test.filter("label=0 AND pred_anom=1").count()
fn = s_test.filter("label=1 AND pred_anom=0").count()
p = float(tp) / (tp + fp) if tp + fp else 0.0
r = float(tp) / (tp + fn) if tp + fn else 0.0
f1 = 2 * p * r / (p + r) if p + r else 0.0
print("seuil=%.4f" % thr)
print("TP=%d FP=%d FN=%d" % (tp, fp, fn))
print("Precision=%.4f  Recall=%.4f  F1=%.4f" % (p, r, f1))
print("PR-AUC=%.4f" % BinaryClassificationEvaluator(
        metricName="areaUnderPR", rawPredictionCol="score").evaluate(s_test))
spark.stop()

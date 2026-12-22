from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import DoubleType
from pyspark.ml import Pipeline
from pyspark.ml.feature import (StringIndexer, OneHotEncoderEstimator,
                                VectorAssembler, StandardScaler)
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator

spark = SparkSession.builder.appName("fraud-lr").getOrCreate()
df = spark.read.parquet("hdfs:///user/maria_dev/fraud/prepared")
train, test = df.randomSplit([0.8, 0.2], seed=42)

pos = train.filter("label = 1").count()
neg = train.filter("label = 0").count()
ratio = float(neg) / pos
train = train.withColumn("w", F.when(F.col("label") == 1, ratio).otherwise(1.0))

num_cols = ["step", "amount", "oldbalanceOrg", "newbalanceOrig",
            "oldbalanceDest", "newbalanceDest", "errOrig", "errDest",
            "nb_tx", "total_amt", "avg_amt", "std_amt", "max_amt",
            "nb_risky", "ratio_avg"]

pipe = Pipeline(stages=[
    StringIndexer(inputCol="type", outputCol="type_idx"),
    OneHotEncoderEstimator(inputCols=["type_idx"], outputCols=["type_vec"]),
    VectorAssembler(inputCols=num_cols + ["type_vec"], outputCol="raw"),
    StandardScaler(inputCol="raw", outputCol="features", withMean=False, withStd=True),
    LogisticRegression(featuresCol="features", labelCol="label",
                       weightCol="w", maxIter=50, regParam=0.01),
])
model = pipe.fit(train)
pred = model.transform(test)

p1 = F.udf(lambda v: float(v[1]), DoubleType())
pred = pred.withColumn("p1", p1("probability")).cache()

print("PR-AUC=%.4f" % BinaryClassificationEvaluator(
        metricName="areaUnderPR", rawPredictionCol="p1").evaluate(pred))

thresholds = [0.5, 0.7, 0.9, 0.95, 0.99]
aggs = []
for t in thresholds:
    k = str(t).replace(".", "_")
    aggs += [F.sum(F.when((F.col("p1") >= t) & (F.col("label") == 1), 1).otherwise(0)).alias("tp_" + k),
             F.sum(F.when((F.col("p1") >= t) & (F.col("label") == 0), 1).otherwise(0)).alias("fp_" + k),
             F.sum(F.when((F.col("p1") < t) & (F.col("label") == 1), 1).otherwise(0)).alias("fn_" + k)]
row = pred.agg(*aggs).collect()[0]

print("seuil  Precision  Recall   F1      (TP, FP, FN)")
for t in thresholds:
    k = str(t).replace(".", "_")
    tp, fp, fn = row["tp_" + k], row["fp_" + k], row["fn_" + k]
    p = float(tp) / (tp + fp) if tp + fp else 0.0
    r = float(tp) / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    print("%.2f   %.4f     %.4f   %.4f  (%d, %d, %d)" % (t, p, r, f1, tp, fp, fn))
spark.stop()

import sys, json
from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoderEstimator, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator

mode = sys.argv[1] if len(sys.argv) > 1 else "random"        # random | temporal
noerr = len(sys.argv) > 2 and sys.argv[2] == "noerr"
name = "rf_%s%s" % (mode, "_noerr" if noerr else "")
base = "hdfs:///user/maria_dev/fraud/"

spark = SparkSession.builder.appName("fraud-" + name).getOrCreate()
df = spark.read.parquet(base + "prepared")

if mode == "temporal":
    train, test = df.filter("step <= 600"), df.filter("step > 600")
else:
    train, test = df.randomSplit([0.8, 0.2], seed=42)

print("TRAIN:"); train.groupBy("label").count().show()
print("TEST:");  test.groupBy("label").count().show()

pos = train.filter("label = 1").count()
neg = train.filter("label = 0").count()
frac = min(1.0, 10.0 * pos / neg)
train = train.filter("label = 1").union(
        train.filter("label = 0").sample(False, frac, seed=42))

num_cols = ["step", "amount", "oldbalanceOrg", "newbalanceOrig",
            "oldbalanceDest", "newbalanceDest", "errOrig", "errDest",
            "nb_tx", "total_amt", "avg_amt", "std_amt", "max_amt",
            "nb_risky", "ratio_avg"]
if noerr:
    num_cols = [c for c in num_cols if c not in ("errOrig", "errDest")]

pipe = Pipeline(stages=[
    StringIndexer(inputCol="type", outputCol="type_idx"),
    OneHotEncoderEstimator(inputCols=["type_idx"], outputCols=["type_vec"]),
    VectorAssembler(inputCols=num_cols + ["type_vec"], outputCol="features"),
    RandomForestClassifier(featuresCol="features", labelCol="label",
                           numTrees=50, maxDepth=8, seed=42),
])
model = pipe.fit(train)
model.write().overwrite().save(base + "models/" + name)      # modele

pred = model.transform(test)
tp = pred.filter("label=1 AND prediction=1").count()
fp = pred.filter("label=0 AND prediction=1").count()
fn = pred.filter("label=1 AND prediction=0").count()
tn = pred.filter("label=0 AND prediction=0").count()
p = float(tp) / (tp + fp) if tp + fp else 0.0
r = float(tp) / (tp + fn) if tp + fn else 0.0
f1 = 2 * p * r / (p + r) if p + r else 0.0
auc = BinaryClassificationEvaluator(metricName="areaUnderPR").evaluate(pred)

print("RF mode=%s noerr=%s" % (mode, noerr))
print("TP=%d FP=%d FN=%d TN=%d" % (tp, fp, fn, tn))
print("Precision=%.4f  Recall=%.4f  F1=%.4f  PR-AUC=%.4f" % (p, r, f1, auc))

rf = model.stages[-1]
for n, imp in sorted(zip(num_cols + ["type_dummy"], rf.featureImportances.toArray()),
                     key=lambda x: -x[1])[:10]:
    print("%-16s %.4f" % (n, imp))

metrics = {"model": "RF", "mode": mode, "noerr": noerr,
           "TP": tp, "FP": fp, "FN": fn, "TN": tn,
           "precision": p, "recall": r, "f1": f1, "pr_auc": auc}
spark.sparkContext.parallelize([json.dumps(metrics)], 1) \
     .saveAsTextFile(base + "metrics/" + name)               # metriques
spark.stop()

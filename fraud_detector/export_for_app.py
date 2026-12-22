# A lancer SUR LA VM : spark-submit --master local[3] --driver-memory 3g export_for_app.py
# Exporte les modeles Random Forest (arbres en JSON) + un echantillon de test, lisibles sans Spark.
# v3 : ordre des variables lu dans les metadonnees du modele, splits categoriels geres,
# verification du rejeu Python contre Spark a la fin.
import json, csv, os, sys
from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel

B = "hdfs:///user/maria_dev/fraud/"
OUT = os.path.expanduser("~/fraud-project/export")
MODELS = ["rf_random", "rf_temporal", "rf_random_noerr"]

if not os.path.isdir(OUT + "/models"):
    os.makedirs(OUT + "/models")

spark = SparkSession.builder.appName("export-app").getOrCreate()
df = spark.read.parquet(B + "prepared")
print("colonnes de prepared : %s" % df.columns)

# --- ordre exact des variables dans le vecteur de variables du modele ---
m0 = PipelineModel.load(B + "models/" + MODELS[0])
fcol = m0.stages[-1].getFeaturesCol()
one = m0.transform(df.limit(1))
try:
    md = one.schema[fcol].metadata["ml_attr"]["attrs"]
    pairs = []
    for kind in ("numeric", "binary", "nominal"):
        for a in md.get(kind, []):
            pairs.append((a["idx"], a["name"]))
    pairs.sort()
    features = [n for _, n in pairs]
except Exception as e:
    print("pas de metadonnees (%s), ordre reconstruit depuis l'assembleur" % e)
    features = list(m0.stages[2].getInputCols())
print("features (%d) : %s" % (len(features), features))

seen = set()

def leaf(n):
    st = [float(x) for x in n.impurityStats().stats()]
    s = sum(st)
    return [round(x / s, 6) for x in st]

def node(n):
    cls = n.getClass().getSimpleName()
    if cls == "LeafNode":
        return leaf(n)
    sp = n.split()
    sc = sp.getClass().getSimpleName()
    seen.add(sc)
    f = int(sp.featureIndex())
    if sc == "ContinuousSplit":
        try:
            t = float(sp.threshold())
        except Exception:
            t = float(sp.toOld().threshold())
        return {"f": f, "t": t, "l": node(n.leftChild()), "r": node(n.rightChild())}
    # CategoricalSplit : Spark envoie a gauche si la valeur est dans leftCategories
    try:
        cats = [int(round(float(c))) for c in sp.leftCategories()]
    except Exception:
        cats = [int(round(float(c))) for c in sp.toOld().categories().get()]
    return {"f": f, "c": cats, "l": node(n.leftChild()), "r": node(n.rightChild())}

def py_score(m, x):
    v0 = v1 = 0.0
    for t in m["trees"]:
        p = t
        while isinstance(p, dict):
            v = x[p["f"]]
            if "c" in p:
                p = p["l"] if int(round(v)) in p["c"] else p["r"]
            else:
                p = p["l"] if v <= p["t"] else p["r"]
        v0, v1 = v0 + p[0], v1 + p[1]
    return v1 / (v0 + v1)

loaded = {}
for name in MODELS:
    m = PipelineModel.load(B + "models/" + name)
    labels = list(m.stages[0].labels)
    trees = [node(t.rootNode()) for t in m.stages[-1]._java_obj.trees()]
    js = {"features": features, "labels": labels, "type_one": labels[0], "trees": trees}
    json.dump(js, open("%s/models/%s.json" % (OUT, name), "w"))
    loaded[name] = (m, js)
    print("exporte %s : %d arbres, labels=%s" % (name, len(trees), labels))
print("types de noeuds rencontres : %s" % sorted(seen))

# --- verification : le rejeu Python doit donner les memes probabilites que Spark ---
sample5 = df.randomSplit([0.8, 0.2], seed=42)[1].limit(5).collect()
sdf = spark.createDataFrame(sample5)
for name in MODELS:
    m, js = loaded[name]
    out = m.transform(sdf)
    pr = [r[0][1] for r in out.select("probability").collect()]
    fv = [r[0].toArray() for r in out.select(fcol).collect()]
    for i in range(len(fv)):
        print("VERIF %s ligne %d : Spark %.6f  Python %.6f" % (name, i, pr[i], py_score(js, list(fv[i]))))

# --- echantillon lisible pour l'app ---
_, test = df.randomSplit([0.8, 0.2], seed=42)
s = test.filter("label = 1").union(test.filter("label = 0").sample(False, 0.003, seed=1))
mode = "wb" if sys.version_info[0] == 2 else "w"
w = csv.writer(open(OUT + "/sample.csv", mode))
w.writerow(s.columns)
for r in s.collect():
    w.writerow(list(r))
print("echantillon ecrit dans " + OUT)
spark.stop()

"""Verifie que le backend rejoue bien les modeles Spark (a lancer a cote de app.py)."""
import csv
import backend as B

models = B.load_models()
rows = list(csv.DictReader(open(B.D + "/sample.csv")))
print("%d transactions, %d fraudes" % (len(rows), sum(float(r["label"]) == 1 for r in rows)))
for name, m in models.items():
    tp = fp = fn = tn = 0
    for r in rows:
        row = {k: (v if k == "type" else float(v)) for k, v in r.items()}
        pred, y = B.score(m, row) >= 0.5, row["label"] == 1
        tp += pred and y
        fp += pred and not y
        fn += (not pred) and y
        tn += (not pred) and not y
    print("%-16s TP=%d FP=%d FN=%d TN=%d" % (name, tp, fp, fn, tn))

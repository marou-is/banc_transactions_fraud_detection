"""Backend : rejoue les Random Forest entraines avec Spark (arbres exportes en JSON)."""
import glob, json, os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export")

def load_models():
    return {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(D + "/models/*.json"))}

def _leaf(node, x):
    while isinstance(node, dict):                           # Spark : continu <= seuil, categoriel in c -> gauche
        v = x[node["f"]]
        left = (v in node["c"]) if "c" in node else (v <= node["t"])
        node = node["l"] if left else node["r"]
    return node

def derive(r):
    r = dict(r)
    r["errOrig"] = r["newbalanceOrig"] + r["amount"] - r["oldbalanceOrg"]
    r["errDest"] = r["oldbalanceDest"] + r["amount"] - r["newbalanceDest"]
    r["ratio_avg"] = r["amount"] / (r["avg_amt"] + 1)
    return r

def score(model, row):
    """Probabilite de fraude = vote moyen des feuilles (identique a Spark MLlib)."""
    r = derive(row)
    r["type_dummy"] = 1.0 if r["type"] == model["type_one"] else 0.0
    x = [float(r[f]) for f in model["features"]]
    v0 = v1 = 0.0
    for t in model["trees"]:
        p = _leaf(t, x)
        v0, v1 = v0 + p[0], v1 + p[1]
    return v1 / (v0 + v1)

def score_df(model, df):
    return df.apply(lambda s: score(model, s.to_dict()), axis=1)
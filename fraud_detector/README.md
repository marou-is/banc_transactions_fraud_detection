# Démo Streamlit : détection de fraude

## 1. Exporter les modèles depuis la VM (PuTTY, utilisateur maria_dev)
Copiez `export_for_app.py` dans `~/fraud-project/spark/` (cat > ... << 'EOF'), puis :
    cd ~/fraud-project/spark && export PYSPARK_PYTHON=python
    spark-submit --master local[3] --driver-memory 3g export_for_app.py
Résultat : `~/fraud-project/export/` avec `models/*.json` et `sample.csv`.

## 2. Copier vers Windows (cmd)
    cd "C:\Program Files\PuTTY"
    pscp -P 2222 -r maria_dev@127.0.0.1:/home/maria_dev/fraud-project/export C:\chemin\vers\fraud_demo\

## 3. Lancer
    pip install -r requirements.txt
    streamlit run app.py

Aucun Spark ni Java n'est nécessaire sur le PC : les arbres sont rejoués en Python.

## Si l'export échoue
Une erreur `py4j ... has no attribute/method` vient de l'accès aux arbres Spark : envoyez le message exact.
Le fichier `models/*.json` doit se terminer par ses 50 arbres ; vérifiez avec `ls -lh export/models`.
Les probabilités de la démo doivent correspondre à Spark : comparez-en une avec `sample.csv` (label) pour valider.

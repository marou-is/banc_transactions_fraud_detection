# Streamlit Demo: Fraud Detection

## 1. Export the models from the VM (PuTTY, user `maria_dev`)

Copy `export_for_app.py` to `~/fraud-project/spark/` (using `cat > ... << 'EOF'`), then run:

```bash
cd ~/fraud-project/spark && export PYSPARK_PYTHON=python
spark-submit --master local[3] --driver-memory 3g export_for_app.py
```

Result: `~/fraud-project/export/` containing `models/*.json` and `sample.csv`.

## 2. Copy the files to Windows (cmd)

```cmd
cd "C:\Program Files\PuTTY"
pscp -P 2222 -r maria_dev@127.0.0.1:/home/maria_dev/fraud-project/export C:\path\to\fraud_demo\
```

## 3. Run the demo

```bash
pip install -r requirements.txt
streamlit run app.py
```

No Spark or Java installation is required on the PC: the trees are replayed in Python.

## If the export fails

- An error such as `py4j ... has no attribute/method` comes from accessing the Spark trees: send the exact error message.
- The `models/*.json` files should contain all 50 trees. Check with `ls -lh export/models`.
- The demo's probabilities should match Spark's: compare one of them with `sample.csv` (label) to validate the result.

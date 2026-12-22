import pandas as pd
import streamlit as st
import backend as B
import ui

M, S = ui.models(), ui.sample()
RES = pd.DataFrame([
    ("Règles Hive", 0.0032, 0.9979, 0.0064, None),
    ("KMeans (non supervisé)", 0.3046, 0.3412, 0.3219, 0.2627),
    ("Régression logistique (seuil 0,90)", 0.7446, 0.3752, 0.4990, 0.4804),
    ("Random Forest sans err*", 0.6825, 0.8130, 0.7420, 0.8419),
    ("Random Forest (split aléatoire)", 0.9808, 0.9951, 0.9879, 0.9948),
    ("Random Forest (split temporel)", 0.9994, 1.0000, 0.9997, 0.9999),
], columns=["Méthode", "Précision", "Rappel", "F1", "PR-AUC"]).set_index("Méthode")

st.markdown("""
<div class="page-intro">
  <p class="eyebrow">Méthode</p>
  <h1>Ce qui porte le score.</h1>
  <p>Les arbres viennent de Spark. L'application les rejoue en Python, sans cluster.</p>
</div>
""", unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["Performances", "Tester un modèle", "Pipeline", "Limites"])

with t1:
    st.dataframe(RES, use_container_width=True)
    st.bar_chart(RES["F1"], horizontal=True, color=ui.RED)
    st.caption("Split temporel : 3,67 % de fraudes dans le test (0,30 % en aléatoire). Comparez le rappel et le PR-AUC, pas la précision.")

with t2:
    if S is None:
        st.info("Copiez `export/sample.csv` pour activer cet onglet.")
    else:
        a, b = st.columns(2)
        nm = a.selectbox("Modèle", list(M))
        th = b.slider("Seuil d'alerte", 0.05, 0.95, 0.5, 0.05)

        @st.cache_data
        def scored(nm):
            return B.score_df(M[nm], S)
        df = S.assign(proba=scored(nm))
        pred = df.proba >= th
        tp, fp = int((pred & (df.label == 1)).sum()), int((pred & (df.label == 0)).sum())
        fn, tn = int((~pred & (df.label == 1)).sum()), int((~pred & (df.label == 0)).sum())
        st.dataframe(pd.DataFrame([[tp, fn], [fp, tn]], index=["Fraude réelle", "Légitime réelle"],
                                  columns=["Alerte", "Pas d'alerte"]))
        st.caption("L'échantillon contient toutes les fraudes du test et 0,3 % des transactions normales : la précision y serait gonflée.")
        cols = ["type", "step", "amount", "oldbalanceOrg", "newbalanceOrig", "label", "proba"]
        st.dataframe(df.sort_values("proba", ascending=False)[cols].head(50), use_container_width=True)

with t3:
    st.markdown("""
<div class="grid3">
  <article class="step"><em>01</em><b>HDFS</b><p>Le fichier PaySim (470 Mo, 6 362 620 lignes) est stocké en blocs de 128 Mo.</p></article>
  <article class="step"><em>02</em><b>MapReduce</b><p>Statistiques par compte destinataire : nombre, total, moyenne, écart-type, maximum.</p></article>
  <article class="step"><em>03</em><b>Hive</b><p>Règles métier, point de comparaison avant les modèles.</p></article>
  <article class="step"><em>04</em><b>Spark MLlib</b><p>Variables dérivées (errOrig, errDest, ratio_avg), sous-échantillonnage, Random Forest de 50 arbres et profondeur 8.</p></article>
  <article class="step"><em>05</em><b>Cette application</b><p>Rejoue les arbres exportés en JSON, sans Spark.</p></article>
</div>
<p class="quiet" style="margin-top:1rem">Les fraudes n'existent que dans TRANSFER et CASH_OUT : le modèle travaille sur 2,77 M des 6,36 M de lignes.</p>
""", unsafe_allow_html=True)

with t4:
    st.markdown("""
<ul class="reasons">
  <li>Données synthétiques : les scores réels seraient plus bas.</li>
  <li>Statistiques de compte calculées sur tout le fichier (fuite indirecte, surtout en split temporel).</li>
  <li>Seuil de la régression logistique choisi sur le jeu de test.</li>
  <li>Exécution unique, sans validation croisée.</li>
  <li>Démo batch : un système bancaire réel scorerait en temps réel, avec l'historique du client.</li>
</ul>
""", unsafe_allow_html=True)

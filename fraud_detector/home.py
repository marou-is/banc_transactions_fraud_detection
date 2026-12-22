import streamlit as st

st.markdown("""
<section class="hero">
  <p class="eyebrow">Sentinelle · Détection de fraude</p>
  <h1>Chaque transaction.<br>Un regard clair.<br><em>Avant qu'elle ne passe.</em></h1>
  <p class="lede">Le modèle donne un niveau de risque et les raisons en clair. Vous décidez : bloquer ou autoriser.</p>
  <div class="hero-actions">
    <a class="btn solid" href="/analyser">Analyser une transaction</a>
    <a class="btn ghost" href="/methode">Voir la méthode</a>
  </div>
  <p class="hero-foot"><span>Soldes, montants, écarts — le signal avant l'alerte</span><span>01 — 03</span></p>
</section>
""", unsafe_allow_html=True)

st.markdown("""
<div class="section-head">
  <h2>L'essentiel</h2>
  <p>PaySim — 6,36 millions de transactions, relues hors de Spark.</p>
</div>
<div class="grid3">
  <article class="stat"><b>8 213</b><span>fraudes cachées parmi 6,36 millions de transactions</span></article>
  <article class="stat"><b>99,5 %</b><span>des fraudes détectées par le modèle</span></article>
  <article class="stat"><b>98 %</b><span>des alertes sont de vraies fraudes</span></article>
</div>
<div class="section-head">
  <h2>Comment ça marche</h2>
  <p>Trois gestes, du choix à la décision.</p>
</div>
<div class="grid3">
  <article class="step"><em>01</em><b>Choisir</b><p>Prenez un exemple réel ou saisissez une transaction.</p></article>
  <article class="step"><em>02</em><b>Lire le risque</b><p>Le modèle donne une probabilité et explique les signaux.</p></article>
  <article class="step"><em>03</em><b>Décider</b><p>Bloquez ou autorisez : la décision est enregistrée.</p></article>
</div>
""", unsafe_allow_html=True)

st.caption("Projet Big Data : HDFS, MapReduce, Hive et Spark. Le détail du pipeline est dans Méthode.")

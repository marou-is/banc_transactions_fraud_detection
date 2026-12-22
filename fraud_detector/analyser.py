import streamlit as st
import backend as B
import ui

M, S = ui.models(), ui.sample()
model = M.get("rf_random") or list(M.values())[0]
st.session_state.setdefault("log", [])
st.session_state.setdefault("n", 0)

st.markdown("""
<div class="page-intro">
  <p class="eyebrow">Analyse</p>
  <h1>Quelle transaction ?</h1>
  <p>Un exemple du jeu de test, ou une saisie libre. Le score est celui du Random Forest exporté.</p>
</div>
""", unsafe_allow_html=True)

choices = ["Exemple de fraude", "Exemple de transaction normale", "Saisir moi-même"]
src = st.radio("Source", choices if S is not None else choices[2:], horizontal=True, label_visibility="collapsed")

if src != "Saisir moi-même":
    if st.button("Autre exemple"):
        st.session_state.n += 1
    pool = S[S.label == (1 if "fraude" in src else 0)]
    r = pool.sample(1, random_state=st.session_state.n).iloc[0].to_dict()
else:
    a, b, c = st.columns(3)
    r = {"type": a.selectbox("Type", ["TRANSFER", "CASH_OUT"]), "step": 100,
         "amount": a.number_input("Montant", 0.0, value=5000.0),
         "oldbalanceOrg": b.number_input("Solde émetteur avant", 0.0, value=20000.0),
         "newbalanceOrig": b.number_input("Solde émetteur après", 0.0, value=15000.0),
         "oldbalanceDest": c.number_input("Solde destinataire avant", 0.0, value=0.0),
         "newbalanceDest": c.number_input("Solde destinataire après", 0.0, value=5000.0)}
    r.update(nb_tx=1, total_amt=r["amount"], avg_amt=r["amount"], std_amt=0.0, max_amt=r["amount"], nb_risky=1)

st.markdown("""
<div class="section-head"><h2>La transaction</h2></div>
<div class="tx">
  <div><span>Type</span><b>%s</b></div>
  <div><span>Montant</span><b>%s</b></div>
  <div><span>Émetteur</span><b>%s → %s</b></div>
  <div><span>Destinataire</span><b>%s → %s</b></div>
</div>
""" % (r["type"], ui.money(r["amount"]),
       ui.money(r["oldbalanceOrg"]), ui.money(r["newbalanceOrig"]),
       ui.money(r["oldbalanceDest"]), ui.money(r["newbalanceDest"])), unsafe_allow_html=True)

p = B.score(model, r)
title, bg, fg, advice = ui.verdict(p)
border = ui.WINE if bg == "#FFFFFF" else bg
st.markdown(
    '<div class="verdict" style="background:%s;color:%s;border:1px solid %s">'
    '<p class="eyebrow" style="color:%s">Risque estimé</p>'
    '<h2 style="color:%s">%s</h2><p>%s · %.0f %%</p>'
    '<div class="bar"><i style="width:%.0f%%;background:%s"></i></div></div>'
    % (bg, fg, border, ui.SALMON if bg != ui.SALMON else ui.WINE, fg, title, advice, 100 * p, 100 * p, fg),
    unsafe_allow_html=True)

st.markdown('<div class="section-head"><h2>Pourquoi</h2></div>', unsafe_allow_html=True)
rs = ui.reasons(r)
if rs:
    st.markdown('<ul class="reasons">' + "".join("<li>%s</li>" % x for x in rs) + "</ul>", unsafe_allow_html=True)
else:
    st.markdown('<p class="quiet">Aucun signal inhabituel repéré.</p>', unsafe_allow_html=True)

st.markdown('<div class="section-head"><h2>Votre décision</h2><p>Elle reste dans cette session.</p></div>', unsafe_allow_html=True)
d1, d2, _ = st.columns([1, 1, 2])
if d1.button("Bloquer", type="primary", use_container_width=True):
    st.session_state.log.append("bloquée")
    st.toast("Transaction bloquée.")
if d2.button("Autoriser", use_container_width=True):
    st.session_state.log.append("autorisée")
    st.toast("Transaction autorisée.")
lg = st.session_state.log
st.caption("Décisions prises : %d (bloquées : %d, autorisées : %d)" % (len(lg), lg.count("bloquée"), lg.count("autorisée")))

if src != "Saisir moi-même":
    with st.expander("Voir la réalité (pour la démonstration)"):
        st.write("Cette transaction était : **%s**." % ("une fraude" if r["label"] == 1 else "légitime"))

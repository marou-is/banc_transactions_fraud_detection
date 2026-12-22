import streamlit as st
import streamlit.components.v1 as components
import ui

st.set_page_config(page_title="Sentinelle — Détection de fraude", layout="wide", initial_sidebar_state="collapsed")
st.markdown(ui.CSS, unsafe_allow_html=True)
ui.shell()

# Les liens internes du menu s'ouvrent dans le même onglet (les liens externes restent en nouvel onglet)
components.html("""
<script>
const w = window.parent;
const fix = () => {
  w.document.querySelectorAll('a[target="_blank"]').forEach(a => {
    if (new URL(a.href, w.location.href).origin === w.location.origin) {
      a.target = "_self";
      a.removeAttribute("rel");
    }
  });
};
fix();
if (!w.__navFix) {
  w.__navFix = true;
  new MutationObserver(fix).observe(w.document.body, {childList: true, subtree: true});
}
</script>
""", height=0)

pg = st.navigation([
    st.Page("home.py", title="Accueil", default=True, url_path="accueil"),
    st.Page("analyser.py", title="Analyser", url_path="analyser"),
    st.Page("details.py", title="Méthode", url_path="methode"),
], position="hidden")
pg.run()

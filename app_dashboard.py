# Tableau de bord ECOGENIUS avec Streamlit
# 1) Exécuter d'abord le code du groupe (il crée les fichiers CSV).
# 2) Mettre ce fichier dans le même dossier que les CSV.
# 3) Dans un terminal : pip install streamlit pandas
#                       streamlit run app_dashboard.py

import pandas as pd
import streamlit as st

st.set_page_config(page_title="ECOGENIUS", layout="wide")
st.title("ECOGENIUS – Consommation d'énergie de la maison")
st.caption("Simulation de 30 jours (juillet 2026), pas d'une heure.")

# --- Lecture des fichiers créés par le code du groupe ---
env = pd.read_csv("environnement.csv")
A = pd.read_csv("consommation_A.csv")
B = pd.read_csv("consommation_B.csv")
C = pd.read_csv("consommation_C.csv")
for df in (A, B, C):
    df["jour"] = env["jour"] + 1          # jour du mois (1 à 30)
    df["heure"] = env["heure"]

total = {"A": A["total"].sum(), "B": B["total"].sum(), "C": C["total"].sum()}

# --- Cartes : total et économie de chaque scénario ---
col1, col2, col3 = st.columns(3)
col1.metric("A – Référence", f"{total['A']:.2f} kWh")
for col, k, nom in ((col2, "B", "B – Gestes simples"), (col3, "C", "C – Règles automatiques")):
    eco = (total["A"] - total[k]) / total["A"] * 100
    col.metric(nom, f"{total[k]:.2f} kWh", f"-{eco:.1f} % vs A", delta_color="inverse")

# --- Choix du scénario à détailler ---
choix = st.radio("Scénario à détailler", ["A", "B", "C"], horizontal=True)
data = {"A": A, "B": B, "C": C}[choix]

# --- Consommation par jour (les trois scénarios) ---
st.subheader("Consommation jour par jour (kWh)")
par_jour = pd.DataFrame({k: d.groupby("jour")["total"].sum() for k, d in (("A", A), ("B", B), ("C", C))})
st.line_chart(par_jour)

# --- Consommation par appareil ---
c1, c2 = st.columns(2)
with c1:
    st.subheader(f"Par appareil – scénario {choix}")
    appareils = data.drop(columns=["total", "jour", "heure"]).sum().sort_values()
    st.bar_chart(appareils)
with c2:
    st.subheader(f"Profil moyen d'une journée – {choix}")
    st.line_chart(data.groupby("heure")["total"].mean())

# --- Détection du frigo mal fermé ---
st.subheader("Détection d'anomalie : le réfrigérateur")
facteur = st.slider("Facteur du seuil", 0.8, 2.5, 1.5, 0.1)
frigo_jour = A.groupby("jour")["frigo"].sum()
seuil = facteur * frigo_jour.median()
anormaux = frigo_jour[frigo_jour > seuil].index.tolist()
st.bar_chart(frigo_jour)
st.write(f"Médiane : {frigo_jour.median():.2f} kWh — seuil : {seuil:.2f} kWh")
if anormaux:
    st.error(f"Alerte : jours anormaux = {anormaux}")
else:
    st.success("Aucun jour anormal avec ce seuil.")

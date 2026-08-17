import streamlit as st
import pandas as pd
from datetime import datetime

# 1. Configuration de la page
st.set_page_config(
    page_title="CourtZone - App Sportive",
    page_icon="🏀",
    layout="wide"
)

# 2. Initialisation des données en mémoire
if "matches" not in st.session_state:
    st.session_state.matches = [
        {"Équipe A": "Lions", "Score A": 88, "Score B": 82, "Équipe B": "Eagles", "Statut": "Terminé", "Date": "12/08/2026"},
        {"Équipe A": "Vipers", "Score A": 75, "Score B": 79, "Équipe B": "Sharks", "Statut": "Terminé", "Date": "11/08/2026"},
        {"Équipe A": "Eagles", "Score A": 0, "Score B": 0, "Équipe B": "Vipers", "Statut": "À venir", "Date": "15/08/2026"},
    ]

if "players" not in st.session_state:
    st.session_state.players = [
        {"Nom": "Jordan M.", "Équipe": "Lions", "Poste": "Arrière", "PTS/Match": 24.5},
        {"Nom": "Tobi S.", "Équipe": "Eagles", "Poste": "Meneur", "PTS/Match": 18.2},
        {"Nom": "Alex K.", "Équipe": "Lions", "Poste": "Ailier", "PTS/Match": 21.0},
        {"Nom": "David L.", "Équipe": "Vipers", "Poste": "Pivot", "PTS/Match": 16.4},
    ]

TEAMS = ["Lions", "Eagles", "Vipers", "Sharks"]

# 3. Fonction pour calculer le classement automatiquement
def calculate_standings():
    stats = {team: {"Joués": 0, "Victoires": 0, "Défaites": 0, "Pts Marqués": 0, "Pts Encaissés": 0, "Points": 0} for team in TEAMS}

    for match in st.session_state.matches:
        if match["Statut"] == "Terminé":
            ta, tb = match["Équipe A"], match["Équipe B"]
            sa, sb = match["Score A"], match["Score B"]

            if ta in stats and tb in stats:
                stats[ta]["Joués"] += 1
                stats[tb]["Joués"] += 1
                stats[ta]["Pts Marqués"] += sa
                stats[ta]["Pts Encaissés"] += sb
                stats[tb]["Pts Marqués"] += sb
                stats[tb]["Pts Encaissés"] += sa

                if sa > sb:
                    stats[ta]["Victoires"] += 1
                    stats[ta]["Points"] += 2  # 2 points par victoire
                    stats[tb]["Défaites"] += 1
                    stats[tb]["Points"] += 1  # 1 point pour match joué
                else:
                    stats[tb]["Victoires"] += 1
                    stats[tb]["Points"] += 2
                    stats[ta]["Défaites"] += 1
                    stats[ta]["Points"] += 1

    df = pd.DataFrame.from_dict(stats, orient="index")
    df["Différ."] = df["Pts Marqués"] - df["Pts Encaissés"]
    df = df.sort_values(by=["Points", "Différ."], ascending=False)
    return df

# 4. Interface Principale & Navigation
st.title("🏀 CourtZone Hub")
st.caption("Gestion de tournois, résultats et statistiques")

menu = st.sidebar.radio("Menu principal", ["📊 Classement", "📅 Matchs & Résultats", "➕ Ajouter / Modifier un Match", "👤 Joueurs & Stats"])

# --- PAGE 1: CLASSEMENT ---
if menu == "📊 Classement":
    st.subheader("Classement du Tournoi")
    df_standings = calculate_standings()
    st.dataframe(df_standings, use_container_width=True)

# --- PAGE 2: MATCHS & RÉSULTATS ---
elif menu == "📅 Matchs & Résultats":
    st.subheader("Calendrier et Résultats")
    for match in st.session_state.matches:
        col1, col2, col3 = st.columns([2, 4, 2])
        with col1:
            st.write(f"📅 **{match['Date']}**")
        with col2:
            if match["Statut"] == "Terminé":
                st.write(f"**{match['Équipe A']}**  ` {match['Score A']} - {match['Score B']} `  **{match['Équipe B']}**")
            else:
                st.write(f"**{match['Équipe A']}** vs **{match['Équipe B']}**")
        with col3:
            badge = "✅ Terminé" if match["Statut"] == "Terminé" else "⏳ À venir"
            st.caption(badge)
        st.divider()

# --- PAGE 3: AJOUTER UN MATCH ---
elif menu == "➕ Ajouter / Modifier un Match":
    st.subheader("Enregistrer un nouveau résultat")
    
    with st.form("add_match_form"):
        c1, c2 = st.columns(2)
        with c1:
            team_a = st.selectbox("Équipe Domicile", TEAMS, index=0)
            score_a = st.number_input("Score Domicile", min_value=0, value=0)
        with c2:
            team_b = st.selectbox("Équipe Extérieur", TEAMS, index=1)
            score_b = st.number_input("Score Extérieur", min_value=0, value=0)
        
        match_date = st.date_input("Date du match", datetime.now())
        status = st.selectbox("Statut du match", ["Terminé", "À venir"])
        
        submitted = st.form_submit_button("Enregistrer le match")
        if submitted:
            if team_a == team_b:
                st.error("Une équipe ne peut pas jouer contre elle-même !")
            else:
                st.session_state.matches.append({
                    "Équipe A": team_a,
                    "Score A": score_a,
                    "Score B": score_b,
                    "Équipe B": team_b,
                    "Statut": status,
                    "Date": match_date.strftime("%d/%m/%Y")
                })
                st.success("Match ajouté ! Le classement a été mis à jour.")

# --- PAGE 4: JOUEURS ---
elif menu == "👤 Joueurs & Stats":
    st.subheader("Statistiques des Joueurs")
    df_players = pd.DataFrame(st.session_state.players)
    st.dataframe(df_players, use_container_width=True)

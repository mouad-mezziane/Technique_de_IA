# ================================================================
# 11_comparaison_KNN_Decision_Tree.py
# Prediction de DC power of a-Si (W)
# Comparaison : KNN et Decision Tree, avec 3 puis 5 features
# ================================================================

from pathlib import Path
from datetime import datetime, time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import joblib

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ================================================================
# ETAPE 1 : CHEMINS ET PARAMETRES
# ================================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_DIR / "Fichiers_Excel" / "10 dataset_final_propre_V2.xlsx"
RESULTS_DIR = PROJECT_DIR / "Resultats_Machine_Learning"

KNN_DIR = RESULTS_DIR / "KNN"
TREE_DIR = RESULTS_DIR / "Arbre de décision"
COMPARISON_DIR = RESULTS_DIR / "Comparaison_Finale"

TARGET = "DC power of a-Si (W)"

FEATURES_3 = [
    "Ambient temperature (°C)",
    "Global plane of array irradiance (W/m²)",
    "a-Si module temperature (°C)",
]
FEATURES_5 = FEATURES_3 + ["Date_numeric", "Time_numeric"]

K_VALUES = [3, 5, 7, 9, 11]
TREE_DEPTHS = [3, 5, 10, 15, 20, None]

TEST_SIZE = 0.20
VALIDATION_SIZE = 0.20
RANDOM_STATE = 42


# ================================================================
# ETAPE 2 : FONCTIONS
# ================================================================

def heure_en_minutes(valeur):
    """Convertit une heure Excel ou texte en minutes depuis minuit."""
    if pd.isna(valeur):
        return np.nan

    if isinstance(valeur, (datetime, time, pd.Timestamp)):
        return valeur.hour * 60 + valeur.minute + valeur.second / 60

    if isinstance(valeur, (int, float, np.integer, np.floating)):
        if 0 <= float(valeur) < 1:
            return float(valeur) * 1440

    parties = str(valeur).strip().split(":")
    if len(parties) >= 2:
        try:
            h = int(parties[0])
            m = int(parties[1])
            s = float(parties[2]) if len(parties) >= 3 else 0
            return h * 60 + m + s / 60
        except ValueError:
            return np.nan

    return np.nan


def calculer_metriques(y_reel, y_predit):
    mse = mean_squared_error(y_reel, y_predit)
    return {
        "MAE (W)": mean_absolute_error(y_reel, y_predit),
        "MSE (W²)": mse,
        "RMSE (W)": np.sqrt(mse),
        "R2": r2_score(y_reel, y_predit),
    }


def creer_dossiers():
    chemins = [
        KNN_DIR / "Metriques_Evaluation (Tableaux Excel)",
        KNN_DIR / "Modeles_Entraines (Modeles)",
        KNN_DIR / "Visualisation_Resultats (Graphiques)",
        KNN_DIR / "Predictions_Exportees (Fichiers Excel)",
        TREE_DIR / "Metriques_Evaluation (Tableaux Excel)",
        TREE_DIR / "Modeles_Entraines (Modeles)",
        TREE_DIR / "Visualisation_Resultats (Graphiques)",
        TREE_DIR / "Predictions_Exportees (Fichiers Excel)",
        COMPARISON_DIR / "Metriques_Evaluation (Tableaux Excel)",
        COMPARISON_DIR / "Visualisation_Resultats (Graphiques)",
    ]
    for chemin in chemins:
        chemin.mkdir(parents=True, exist_ok=True)


def sauvegarder_graphiques(nom, experience, reel, predit, dossier):
    indices = np.arange(len(reel))
    residus = np.asarray(reel) - np.asarray(predit)

    plt.figure(figsize=(12, 5))
    plt.plot(indices, reel, label="Valeurs reelles")
    plt.plot(indices, predit, label="Valeurs predites")
    plt.xlabel("Echantillons du test (ordre chronologique)")
    plt.ylabel("DC power of a-Si (W)")
    plt.title(f"{nom} - {experience} : Reel vs Predit")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(dossier / f"{nom}_{experience}_reel_vs_predit.png", dpi=300)
    plt.close()

    plt.figure(figsize=(6, 6))
    plt.scatter(reel, predit, alpha=0.45)
    minimum = min(float(np.min(reel)), float(np.min(predit)))
    maximum = max(float(np.max(reel)), float(np.max(predit)))
    plt.plot([minimum, maximum], [minimum, maximum], "--")
    plt.xlabel("Puissance reelle (W)")
    plt.ylabel("Puissance predite (W)")
    plt.title(f"{nom} - {experience} : Nuage de points")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(dossier / f"{nom}_{experience}_nuage_points.png", dpi=300)
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.hist(residus, bins=30, edgecolor="black")
    plt.xlabel("Residus (W)")
    plt.ylabel("Frequence")
    plt.title(f"{nom} - {experience} : Distribution des residus")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(dossier / f"{nom}_{experience}_residus.png", dpi=300)
    plt.close()


# ================================================================
# ETAPE 3 : CHARGEMENT ET PREPARATION DES DONNEES
# ================================================================

print("\n" + "=" * 65)
print("COMPARAISON KNN ET DECISION TREE")
print("=" * 65)

if not DATA_FILE.exists():
    raise FileNotFoundError(f"Fichier Excel introuvable : {DATA_FILE}")

df = pd.read_excel(DATA_FILE)
df.columns = df.columns.str.strip()

colonnes_requises = ["Date", "Time (hh:mm)", *FEATURES_3, TARGET]
absentes = [c for c in colonnes_requises if c not in df.columns]
if absentes:
    raise ValueError(f"Colonnes absentes : {absentes}")

dates = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
minutes = df["Time (hh:mm)"].apply(heure_en_minutes)

if dates.isna().any():
    raise ValueError("Une ou plusieurs dates sont invalides.")
if minutes.isna().any():
    raise ValueError("Une ou plusieurs heures sont invalides.")

# Date_numeric commence a 2 : 18/06/2016 -> 2, 19/06/2016 -> 3, etc.
date_initiale = dates.min()
df["Date_numeric"] = (dates - date_initiale).dt.days + 2

# Time_numeric est le nombre de minutes depuis 07:00.
# 07:00 -> 0 ; 07:05 -> 5 ; 18:00 -> 660.
df["Time_numeric"] = minutes - 420

for colonne in FEATURES_3 + [TARGET]:
    df[colonne] = pd.to_numeric(df[colonne], errors="coerce")

if df[FEATURES_5 + [TARGET]].isna().any().any():
    erreurs = df[FEATURES_5 + [TARGET]].isna().sum()
    raise ValueError(f"Valeurs manquantes/non numeriques :\n{erreurs[erreurs > 0]}")

# On conserve l'ordre Excel et on verifie qu'il est chronologique.
date_heure = dates + pd.to_timedelta(minutes, unit="m")
if not date_heure.is_monotonic_increasing:
    raise ValueError(
        "Les lignes ne sont pas dans l'ordre chronologique. "
        "Le script s'arrete sans reordonner le fichier."
    )

print("Nombre total de lignes :", len(df))
print("Date_numeric :", int(df['Date_numeric'].iloc[0]), "pour", dates.iloc[0].strftime("%d/%m/%Y"))
print("Time_numeric :", int(df['Time_numeric'].iloc[0]), "pour", df['Time (hh:mm)'].iloc[0])


# ================================================================
# ETAPE 4 : TRAIN / VALIDATION / TEST EN ORDRE CHRONOLOGIQUE
# ================================================================

X = df[FEATURES_5].copy()
y = df[TARGET].copy()

n = len(df)
i_test = int(n * (1 - TEST_SIZE))

X_train = X.iloc[:i_test]
X_test = X.iloc[i_test:]
y_train = y.iloc[:i_test]
y_test = y.iloc[i_test:]

i_val = int(len(X_train) * (1 - VALIDATION_SIZE))
X_fit = X_train.iloc[:i_val]
X_val = X_train.iloc[i_val:]
y_fit = y_train.iloc[:i_val]
y_val = y_train.iloc[i_val:]

print("\nSeparation temporelle :")
print(f"Training final : {len(X_train)} lignes")
print(f"Testing final  : {len(X_test)} lignes")
print(f"Entrainement pour selection : {len(X_fit)} lignes")
print(f"Validation pour selection   : {len(X_val)} lignes")
print("Aucun melange aleatoire (shuffle) n'est effectue.")


# ================================================================
# ETAPE 5 : ENTRAINEMENT, SELECTION ET EVALUATION
# ================================================================

def executer_modele(type_modele, features, experience):
    if type_modele == "KNN":
        dossier_base = KNN_DIR
        nom_affiche = "KNN"
    else:
        dossier_base = TREE_DIR
        nom_affiche = "Decision_Tree"

    dossier_metrics = dossier_base / "Metriques_Evaluation (Tableaux Excel)"
    dossier_modeles = dossier_base / "Modeles_Entraines (Modeles)"
    dossier_graphes = dossier_base / "Visualisation_Resultats (Graphiques)"
    dossier_predictions = dossier_base / "Predictions_Exportees (Fichiers Excel)"

    X_fit_exp = X_fit[features]
    X_val_exp = X_val[features]
    X_train_exp = X_train[features]
    X_test_exp = X_test[features]

    meilleur_rmse = np.inf
    meilleurs_parametres = None

    print("\n" + "-" * 65)
    print(f"{nom_affiche} | {experience}")
    print("-" * 65)

    # Selection des parametres sur validation uniquement.
    if type_modele == "KNN":
        for k in K_VALUES:
            candidat = Pipeline([
                ("scaler", StandardScaler()),
                ("model", KNeighborsRegressor(n_neighbors=k)),
            ])
            candidat.fit(X_fit_exp, y_fit)
            pred_val = candidat.predict(X_val_exp)
            rmse = np.sqrt(mean_squared_error(y_val, pred_val))
            print(f"K = {k:2d} | RMSE validation = {rmse:.4f} W")

            if rmse < meilleur_rmse:
                meilleur_rmse = rmse
                meilleurs_parametres = {"n_neighbors": k}

    else:
        for profondeur in TREE_DEPTHS:
            candidat = DecisionTreeRegressor(
                max_depth=profondeur,
                random_state=RANDOM_STATE,
            )
            candidat.fit(X_fit_exp, y_fit)
            pred_val = candidat.predict(X_val_exp)
            rmse = np.sqrt(mean_squared_error(y_val, pred_val))
            print(f"max_depth = {str(profondeur):>4s} | RMSE validation = {rmse:.4f} W")

            if rmse < meilleur_rmse:
                meilleur_rmse = rmse
                meilleurs_parametres = {"max_depth": profondeur}

    print("Parametres selectionnes :", meilleurs_parametres)

    # Reentrainement avec l'ensemble des 80 % de Training.
    if type_modele == "KNN":
        modele_final = Pipeline([
            ("scaler", StandardScaler()),
            ("model", KNeighborsRegressor(**meilleurs_parametres)),
        ])
    else:
        modele_final = DecisionTreeRegressor(
            **meilleurs_parametres,
            random_state=RANDOM_STATE,
        )

    modele_final.fit(X_train_exp, y_train)

    # Evaluation finale sur les 20 % les plus recents.
    predictions = modele_final.predict(X_test_exp)
    metriques = calculer_metriques(y_test, predictions)

    print("\nResultats TEST :")
    for nom, valeur in metriques.items():
        print(f"{nom} : {valeur:.4f}")

    nom_fichier = f"{nom_affiche}_{experience}"

    joblib.dump(
        modele_final,
        dossier_modeles / f"{nom_fichier}.joblib",
    )

    # Export Excel des predictions et des erreurs.
    predictions_df = pd.DataFrame({
        "Date": df["Date"].iloc[i_test:].values,
        "Time (hh:mm)": df["Time (hh:mm)"].iloc[i_test:].values,
        "DC power reel (W)": y_test.values,
        "DC power predit (W)": predictions,
        "Erreur (W)": y_test.values - predictions,
        "Erreur absolue (W)": np.abs(y_test.values - predictions),
    })
    predictions_df.to_excel(
        dossier_predictions / f"{nom_fichier}_predictions.xlsx",
        index=False,
    )

    ligne = {
        "Modele": nom_affiche,
        "Experience": experience,
        "Nombre de features": len(features),
        "Features": " | ".join(features),
        "Parametres optimaux": str(meilleurs_parametres),
        "RMSE validation (W)": meilleur_rmse,
        **metriques,
    }
    pd.DataFrame([ligne]).to_excel(
        dossier_metrics / f"{nom_fichier}_metriques.xlsx",
        index=False,
    )

    sauvegarder_graphiques(
        nom_affiche,
        experience,
        y_test.values,
        predictions,
        dossier_graphes,
    )

    return ligne


# ================================================================
# ETAPE 6 : LES QUATRE EXPERIENCES
# ================================================================

creer_dossiers()

resultats = [
    executer_modele("KNN", FEATURES_3, "3_Features"),
    executer_modele("KNN", FEATURES_5, "5_Features"),
    executer_modele("TREE", FEATURES_3, "3_Features"),
    executer_modele("TREE", FEATURES_5, "5_Features"),
]


# ================================================================
# ETAPE 7 : COMPARAISON FINALE
# ================================================================

tableau = pd.DataFrame(resultats)

dossier_comparaison_excel = (
    COMPARISON_DIR / "Metriques_Evaluation (Tableaux Excel)"
)
dossier_comparaison_graphes = (
    COMPARISON_DIR / "Visualisation_Resultats (Graphiques)"
)

fichier_final = dossier_comparaison_excel / "Comparaison_KNN_Decision_Tree.xlsx"
tableau.to_excel(fichier_final, index=False)

print("\n" + "=" * 65)
print("COMPARAISON FINALE")
print("=" * 65)
print(tableau.to_string(index=False))

# Graphique comparatif RMSE.
labels = tableau["Modele"] + " - " + tableau["Experience"].str.replace("_", " ")

plt.figure(figsize=(10, 6))
barres = plt.bar(labels, tableau["RMSE (W)"])
plt.ylabel("RMSE (W)")
plt.title("Comparaison des modeles - RMSE (plus petit = meilleur)")
plt.xticks(rotation=20, ha="right")
plt.grid(axis="y", alpha=0.3)
for barre, valeur in zip(barres, tableau["RMSE (W)"]):
    plt.text(
        barre.get_x() + barre.get_width() / 2,
        barre.get_height(),
        f"{valeur:.2f}",
        ha="center",
        va="bottom",
    )
plt.tight_layout()
plt.savefig(dossier_comparaison_graphes / "Comparaison_RMSE.png", dpi=300)
plt.close()

# Graphique comparatif R2.
plt.figure(figsize=(10, 6))
barres = plt.bar(labels, tableau["R2"])
plt.ylabel("R²")
plt.title("Comparaison des modeles - R² (plus proche de 1 = meilleur)")
plt.xticks(rotation=20, ha="right")
plt.grid(axis="y", alpha=0.3)
for barre, valeur in zip(barres, tableau["R2"]):
    plt.text(
        barre.get_x() + barre.get_width() / 2,
        barre.get_height(),
        f"{valeur:.3f}",
        ha="center",
        va="bottom",
    )
plt.tight_layout()
plt.savefig(dossier_comparaison_graphes / "Comparaison_R2.png", dpi=300)
plt.close()

meilleur = tableau.loc[tableau["RMSE (W)"].idxmin()]

print("\nMeilleur resultat selon RMSE TEST :")
print(meilleur[["Modele", "Experience", "RMSE (W)", "R2"]].to_string())
print("\nFichier de comparaison :", fichier_final)
print("Dossier des resultats :", RESULTS_DIR)
print("\nCOMPARAISON TERMINEE")

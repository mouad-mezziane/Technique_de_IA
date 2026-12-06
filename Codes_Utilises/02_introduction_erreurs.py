import pandas as pd
import numpy as np

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES ORIGINALES
# ==================================================

# Charger le fichier Excel
file_path = "Fichiers_Excel/01 Preprocessed Data - Copie.xlsx"

df_original = pd.read_excel(
    file_path,
    sheet_name="Data for a-Si"
)

# Creer une copie pour les modifications
df_erreurs = df_original.copy()

print("=" * 60)
print("DONNEES ORIGINALES")
print("=" * 60)
print("Nombre de lignes :", df_original.shape[0])
print("Nombre de colonnes :", df_original.shape[1])


# ==================================================
# ETAPE 2 : VALEURS MANQUANTES
# ==================================================

# Introduire trois valeurs manquantes
df_erreurs.loc[10, "Ambient temperature (°C)"] = np.nan

df_erreurs.loc[
    20, "Global plane of array irradiance (W/m²)"
] = np.nan

df_erreurs.loc[
    30, "DC power of a-Si (W)"
] = np.nan


# ==================================================
# ETAPE 3 : VALEURS ABERRANTES
# ==================================================

# Introduire une temperature extreme
df_erreurs.loc[40, "Ambient temperature (°C)"] = 150

# Introduire une puissance extreme
df_erreurs.loc[50, "DC power of a-Si (W)"] = 100000


# ==================================================
# ETAPE 4 : DOUBLON DE LIGNE
# ==================================================

# Dupliquer une ligne existante
ligne_dupliquee = df_erreurs.iloc[[60]].copy()

df_erreurs = pd.concat(
    [df_erreurs, ligne_dupliquee],
    ignore_index=True
)


# ==================================================
# ETAPE 5 : COLONNE NON PERTINENTE
# ==================================================

# Ajouter une colonne sans rapport avec la production solaire
df_erreurs["Random_ID"] = np.arange(len(df_erreurs)) + 1000


# ==================================================
# ETAPE 6 : COLONNE DUPLIQUEE
# ==================================================

# Creer une copie de la temperature ambiante
df_erreurs["Ambient temperature duplicate (°C)"] = (
    df_erreurs["Ambient temperature (°C)"]
)


# ==================================================
# ETAPE 7 : ERREUR DE TYPE
# ==================================================

# Remplacer une valeur numerique par un texte incorrect
df_erreurs["DC power of a-Si (W)"] = (
    df_erreurs["DC power of a-Si (W)"].astype(object)
)

df_erreurs.loc[70, "DC power of a-Si (W)"] = "Erreur"


# ==================================================
# ETAPE 8 : VERIFICATION DES ERREURS
# ==================================================

print("\n" + "=" * 60)
print("VERIFICATION DES ERREURS")
print("=" * 60)

print("\nDimensions finales :")
print("Nombre de lignes :", df_erreurs.shape[0])
print("Nombre de colonnes :", df_erreurs.shape[1])

print("\nValeurs manquantes :")
print(df_erreurs.isnull().sum())

print("\nNombre de doublons complets :")
print(df_erreurs.duplicated().sum())

print("\nTypes de donnees :")
print(df_erreurs.dtypes)

print("\nLignes modifiees :")
print(df_erreurs.loc[[10, 20, 30, 40, 50, 70]])


# ==================================================
# ETAPE 9 : SAUVEGARDE
# ==================================================

# Enregistrer les donnees modifiees
output_file = "Fichiers_Excel/02 donnees_avec_erreurs_V2 + 03_detection_erreurs.xlsx"

df_erreurs.to_excel(
    output_file,
    index=False
)

print("\n" + "=" * 60)
print("TRAITEMENT TERMINE")
print("=" * 60)

print("Fichier cree :", output_file)
print("Le fichier original reste inchange.")




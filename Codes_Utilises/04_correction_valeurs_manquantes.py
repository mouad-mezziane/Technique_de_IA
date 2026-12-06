import pandas as pd

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/02 donnees_avec_erreurs_V2 + 03_detection_erreurs.xlsx"

df = pd.read_excel(file_path)

print("=" * 50)
print("CORRECTION DES VALEURS MANQUANTES")
print("=" * 50)

# ==================================================
# ETAPE 2 : AFFICHER LES VALEURS MANQUANTES
# ==================================================

print("\nAVANT LA CORRECTION :")

colonnes = [
    "Ambient temperature (°C)",
    "Global plane of array irradiance (W/m²)",
    "DC power of a-Si (W)"
]

print(df[colonnes].isnull().sum())

# ==================================================
# ETAPE 3 : CORRECTION PAR INTERPOLATION
# ==================================================

# Correction de la temperature ambiante
df["Ambient temperature (°C)"] = (
    df["Ambient temperature (°C)"].interpolate()
)

# Correction de l'irradiance solaire
df["Global plane of array irradiance (W/m²)"] = (
    df["Global plane of array irradiance (W/m²)"].interpolate()
)



# Correction de la puissance electrique
colonne = "DC power of a-Si (W)"

# Convertir les valeurs en nombres pour le calcul
valeurs = pd.to_numeric(df[colonne], errors="coerce")

# Identifier uniquement les valeurs manquantes
masque = df[colonne].isnull()

# Calculer les valeurs interpolees
valeurs_corrigees = valeurs.interpolate()

# Remplacer uniquement les valeurs manquantes
df.loc[masque, colonne] = valeurs_corrigees[masque]


# ==================================================
# ETAPE 4 : VERIFICATION APRES CORRECTION
# ==================================================

print("\nAPRES LA CORRECTION :")

print(df[colonnes].isnull().sum())


# ==================================================
# ETAPE 5 : SAUVEGARDE
# ==================================================

output_file = "Fichiers_Excel/04 donnees_apres_correction_manquantes.xlsx"


df.to_excel(output_file, index=False)

print("\n" + "=" * 50)
print("CORRECTION TERMINEE")
print("=" * 50)

print("Nouveau fichier :", output_file)


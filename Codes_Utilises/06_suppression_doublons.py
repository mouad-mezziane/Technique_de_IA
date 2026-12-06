import pandas as pd

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/05 donnees_apres_correction_aberrantes.xlsx"

df = pd.read_excel(file_path)

# Nettoyer les noms des colonnes
df.columns = df.columns.str.strip()

print("=" * 50)
print("SUPPRESSION DES DOUBLONS")
print("=" * 50)


# ==================================================
# ETAPE 2 : IDENTIFICATION DES COLONNES ORIGINALES
# ==================================================

colonnes_originales = [
    "Date",
    "Time (hh:mm)",
    "Ambient temperature (°C)",
    "Global plane of array irradiance (W/m²)",
    "a-Si module temperature (°C)",
    "DC power of a-Si (W)"
]


# ==================================================
# ETAPE 3 : DETECTION DES DOUBLONS
# ==================================================

print("\nAVANT LA SUPPRESSION :")

doublons = df.duplicated(subset=colonnes_originales)

print("Nombre de doublons :", doublons.sum())

print("Nombre de lignes :", len(df))


# ==================================================
# ETAPE 4 : SUPPRESSION DES DOUBLONS
# ==================================================

df = df.drop_duplicates(
    subset=colonnes_originales,
    keep="first"
)

# Reinitialiser les numeros des lignes
df = df.reset_index(drop=True)


# ==================================================
# ETAPE 5 : VERIFICATION APRES SUPPRESSION
# ==================================================

print("\nAPRES LA SUPPRESSION :")

doublons_apres = df.duplicated(subset=colonnes_originales)

print("Nombre de doublons :", doublons_apres.sum())

print("Nombre de lignes :", len(df))


# ==================================================
# ETAPE 6 : SAUVEGARDE
# ==================================================

output_file = "Fichiers_Excel/06 donnees_apres_suppression_doublons.xlsx"

df.to_excel(output_file, index=False)

print("\n" + "=" * 50)
print("SUPPRESSION TERMINEE")
print("=" * 50)

print("Nouveau fichier :", output_file)




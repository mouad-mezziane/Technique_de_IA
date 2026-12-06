import pandas as pd

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/04 donnees_apres_correction_manquantes.xlsx"

df = pd.read_excel(file_path)

print("=" * 50)
print("CORRECTION DES VALEURS ABERRANTES")
print("=" * 50)


# ==================================================
# ETAPE 2 : DETECTION DES VALEURS ABERRANTES
# ==================================================

# Identifier les temperatures superieures a 60 °C
erreurs_temperature = df["Ambient temperature (°C)"] > 60

# Identifier les puissances superieures a 10000 W
puissance = pd.to_numeric(
    df["DC power of a-Si (W)"],
    errors="coerce"
)

erreurs_puissance = puissance > 10000

print("\nAVANT LA CORRECTION :")

print("Temperatures aberrantes :",
      erreurs_temperature.sum())

print("Puissances aberrantes :",
      erreurs_puissance.sum())


# ==================================================
# ETAPE 3 : CORRECTION PAR INTERPOLATION
# ==================================================

# Corriger la temperature ambiante
temperature = df["Ambient temperature (°C)"].copy()

temperature[erreurs_temperature] = float("nan")

temperature = temperature.interpolate()

df["Ambient temperature (°C)"] = temperature


# Corriger la puissance electrique
puissance_corrigee = puissance.copy()

puissance_corrigee[erreurs_puissance] = float("nan")

puissance_corrigee = puissance_corrigee.interpolate()

df.loc[erreurs_puissance, "DC power of a-Si (W)"] = (
    puissance_corrigee[erreurs_puissance]
)


# ==================================================
# ETAPE 4 : VERIFICATION APRES CORRECTION
# ==================================================

print("\nAPRES LA CORRECTION :")

print("Temperatures superieures a 60 °C :",
      (df["Ambient temperature (°C)"] > 60).sum())

puissance_finale = pd.to_numeric(
    df["DC power of a-Si (W)"],
    errors="coerce"
)

print("Puissances superieures a 10000 W :",
      (puissance_finale > 10000).sum())


# ==================================================
# ETAPE 5 : SAUVEGARDE
# ==================================================

output_file = "Fichiers_Excel/05 donnees_apres_correction_aberrantes.xlsx"

df.to_excel(output_file, index=False)

print("\n" + "=" * 50)
print("CORRECTION TERMINEE")
print("=" * 50)

print("Nouveau fichier :", output_file)
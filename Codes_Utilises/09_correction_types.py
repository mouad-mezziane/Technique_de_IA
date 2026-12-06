import pandas as pd

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/08 donnees_apres_suppression_colonne_dupliquee.xlsx"

df = pd.read_excel(file_path)

print("=" * 50)
print("CORRECTION DES ERREURS DE TYPE")
print("=" * 50)


# ==================================================
# ETAPE 2 : IDENTIFICATION DE LA COLONNE
# ==================================================

colonne = "DC power of a-Si (W)"

print("\nCOLONNE A VERIFIER :")
print(colonne)


# ==================================================
# ETAPE 3 : DETECTION DES ERREURS DE TYPE
# ==================================================

valeurs_numeriques = pd.to_numeric(
    df[colonne],
    errors="coerce"
)

erreurs = df[colonne].notna() & valeurs_numeriques.isna()

print("\nAVANT LA CORRECTION :")

print("Nombre d'erreurs de type :", erreurs.sum())

print("Valeurs incorrectes :")
print(df.loc[erreurs, colonne])


# ==================================================
# ETAPE 4 : CORRECTION DES ERREURS
# ==================================================

df[colonne] = valeurs_numeriques

df[colonne] = df[colonne].interpolate()


# ==================================================
# ETAPE 5 : VERIFICATION ET SAUVEGARDE
# ==================================================

print("\nAPRES LA CORRECTION :")

print("Nombre de valeurs non numeriques :",
      pd.to_numeric(df[colonne], errors="coerce").isna().sum())

print("Valeur corrigee :")
print(df.loc[[70], colonne])

output_file = "Fichiers_Excel/09 donnees_apres_correction_types.xlsx"

df.to_excel(output_file, index=False)

print("\n" + "=" * 50)
print("CORRECTION TERMINEE")
print("=" * 50)

print("Nouveau fichier :", output_file)




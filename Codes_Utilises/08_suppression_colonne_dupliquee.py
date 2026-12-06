import pandas as pd

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/07 donnees_apres_suppression_colonne_non_pertinente.xlsx"

df = pd.read_excel(file_path)

print("=" * 50)
print("SUPPRESSION DE LA COLONNE DUPLIQUEE")
print("=" * 50)


# ==================================================
# ETAPE 2 : IDENTIFICATION DE LA COLONNE
# ==================================================

colonne = "Ambient temperature duplicate (°C)"

print("\nCOLONNE A SUPPRIMER :")
print(colonne)


# ==================================================
# ETAPE 3 : AFFICHAGE AVANT SUPPRESSION
# ==================================================

print("\nAVANT LA SUPPRESSION :")

print("Nombre de colonnes :", df.shape[1])

print("Noms des colonnes :")
print(df.columns.tolist())


# ==================================================
# ETAPE 4 : SUPPRESSION DE LA COLONNE
# ==================================================

df = df.drop(columns=[colonne])


# ==================================================
# ETAPE 5 : VERIFICATION ET SAUVEGARDE
# ==================================================

print("\nAPRES LA SUPPRESSION :")

print("Nombre de colonnes :", df.shape[1])

print("Noms des colonnes :")
print(df.columns.tolist())

output_file = "Fichiers_Excel/08 donnees_apres_suppression_colonne_dupliquee.xlsx"

df.to_excel(output_file, index=False)

print("\n" + "=" * 50)
print("SUPPRESSION TERMINEE")
print("=" * 50)

print("Nouveau fichier :", output_file)


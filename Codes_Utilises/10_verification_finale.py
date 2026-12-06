import pandas as pd
from openpyxl import load_workbook

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/09 donnees_apres_correction_types.xlsx"

df = pd.read_excel(file_path)

# Nettoyer les noms des colonnes
df.columns = df.columns.str.strip()

print("=" * 55)
print("VERIFICATION FINALE DES DONNEES")
print("=" * 55)


# ==================================================
# ETAPE 2 : VERIFICATION DES VALEURS MANQUANTES
# ==================================================

print("\n1. VALEURS MANQUANTES")

valeurs_manquantes = df.isnull().sum()

print(valeurs_manquantes)
print("Total :", valeurs_manquantes.sum())


# ==================================================
# ETAPE 3 : VERIFICATION DES VALEURS ABERRANTES
# ==================================================

print("\n2. VALEURS ABERRANTES")

temperatures = pd.to_numeric(
    df["Ambient temperature (°C)"],
    errors="coerce"
)

puissances = pd.to_numeric(
    df["DC power of a-Si (W)"],
    errors="coerce"
)

print("Temperatures superieures a 60 °C :",
      (temperatures > 60).sum())

print("Puissances superieures a 10000 W :",
      (puissances > 10000).sum())


# ==================================================
# ETAPE 4 : VERIFICATION DES DOUBLONS
# ==================================================

print("\n3. DOUBLONS DE LIGNES")

colonnes_originales = [
    "Date",
    "Time (hh:mm)",
    "Ambient temperature (°C)",
    "Global plane of array irradiance (W/m²)",
    "a-Si module temperature (°C)",
    "DC power of a-Si (W)"
]

doublons = df.duplicated(subset=colonnes_originales)

print("Nombre de doublons :", doublons.sum())


# ==================================================
# ETAPE 5 : VERIFICATION DES COLONNES
# ==================================================

print("\n4. COLONNES INUTILES ET DUPLIQUEES")

print("Random_ID presente :",
      "Random_ID" in df.columns)

print("Colonne temperature dupliquee presente :",
      "Ambient temperature duplicate (°C)" in df.columns)

print("Nombre de colonnes finales :", df.shape[1])


# ==================================================
# ETAPE 6 : VERIFICATION DES TYPES DE DONNEES
# ==================================================

print("\n5. VERIFICATION DES TYPES DE DONNEES")

colonnes_numeriques = [
    "Ambient temperature (°C)",
    "Global plane of array irradiance (W/m²)",
    "a-Si module temperature (°C)",
    "DC power of a-Si (W)"
]

for colonne in colonnes_numeriques:

    valeurs = pd.to_numeric(df[colonne], errors="coerce")

    erreurs = df[colonne].notna() & valeurs.isna()

    print(colonne, ":", erreurs.sum(), "erreur(s)")


# ==================================================
# ETAPE 7 : FORMATAGE DES DONNEES
# ==================================================

# Formater la date
df["Date"] = pd.to_datetime(
    df["Date"]
).dt.strftime("%d/%m/%Y")

# Formater l'heure sans avertissement
df["Time (hh:mm)"] = pd.to_datetime(
    df["Time (hh:mm)"].astype(str),
    format="%H:%M:%S",
    errors="coerce"
).dt.strftime("%H:%M").str.lstrip("0")

# Convertir les colonnes numeriques
for colonne in colonnes_numeriques:

    df[colonne] = pd.to_numeric(
        df[colonne],
        errors="coerce"
    )

# Arrondir les mesures a deux decimales
colonnes_decimales = [
    "Ambient temperature (°C)",
    "Global plane of array irradiance (W/m²)",
    "a-Si module temperature (°C)"
]

for colonne in colonnes_decimales:

    df[colonne] = df[colonne].round(2)


# ==================================================
# ETAPE 8 : RESULTAT FINAL
# ==================================================

print("\n" + "=" * 55)
print("RESUME FINAL")
print("=" * 55)

print("Nombre de lignes :", df.shape[0])
print("Nombre de colonnes :", df.shape[1])

print("\nNoms des colonnes finales :")
print(df.columns.tolist())

print("\nApercu des donnees finales :")
print(df.head())


# ==================================================
# ETAPE 9 : SAUVEGARDE DU FICHIER EXCEL
# ==================================================

output_file = "Fichiers_Excel/10 dataset_final_propre_V2.xlsx"

# Sauvegarder les donnees
df.to_excel(output_file, index=False)

# Ouvrir le fichier Excel
classeur = load_workbook(output_file)

feuille = classeur.active

# Appliquer le format avec deux decimales
for cellule in feuille[1]:

    if cellule.value in colonnes_decimales:

        numero_colonne = cellule.column

        for ligne in range(2, feuille.max_row + 1):

            feuille.cell(
                row=ligne,
                column=numero_colonne
            ).number_format = "0.00"

# Sauvegarder le formatage
classeur.save(output_file)


# ==================================================
# ETAPE 10 : FIN
# ==================================================

print("\n" + "=" * 55)
print("VERIFICATION FINALE TERMINEE")
print("=" * 55)

print("Fichier final :", output_file)






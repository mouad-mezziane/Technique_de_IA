import pandas as pd

# Charger le fichier Excel
file_path = "Fichiers_Excel/01 Preprocessed Data - Copie.xlsx"

# Lire les données de la feuille a-Si
df = pd.read_excel(
    file_path,
    sheet_name="Data for a-Si"
)

# Afficher les premières lignes
print("\n===== APERCU DES DONNEES =====")
print(df.head())

# Afficher le nombre de lignes et de colonnes
print("\n===== DIMENSIONS =====")
print("Nombre de lignes :", df.shape[0])
print("Nombre de colonnes :", df.shape[1])

# Afficher les noms des colonnes
print("\n===== NOMS DES COLONNES =====")
print(df.columns.tolist())

# Afficher les types de données
print("\n===== TYPES DE DONNEES =====")
print(df.dtypes)

# Afficher les informations générales
print("\n===== INFORMATIONS GENERALES =====")
df.info()
















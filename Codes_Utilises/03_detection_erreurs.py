import pandas as pd

# ==================================================
# ETAPE 1 : CHARGEMENT DES DONNEES
# ==================================================

file_path = "Fichiers_Excel/02 donnees_avec_erreurs_V2 + 03_detection_erreurs.xlsx"

df = pd.read_excel(file_path)

print("=" * 55)
print("DETECTION DES ERREURS")
print("=" * 55)

print("Nombre de lignes :", df.shape[0])
print("Nombre de colonnes :", df.shape[1])


# ==================================================
# ETAPE 2 : DETECTION DES VALEURS MANQUANTES
# ==================================================

print("\n1. DETECTION DES VALEURS MANQUANTES")

valeurs_manquantes = df.isnull().sum()

print(valeurs_manquantes)
print("Total :", valeurs_manquantes.sum())


# ==================================================
# ETAPE 3 : DETECTION DES VALEURS ABERRANTES
# METHODE IQR
# ==================================================

print("\n2. DETECTION DES VALEURS ABERRANTES")

colonnes = [
    "Ambient temperature (°C)",
    "DC power of a-Si (W)"
]

for colonne in colonnes:

    valeurs = pd.to_numeric(df[colonne], errors="coerce")

    Q1 = valeurs.quantile(0.25)
    Q3 = valeurs.quantile(0.75)

    IQR = Q3 - Q1

    limite_inf = Q1 - 1.5 * IQR
    limite_sup = Q3 + 1.5 * IQR

    outliers = df[
        (valeurs < limite_inf) |
        (valeurs > limite_sup)
    ]

    print("\nColonne :", colonne)
    print("Nombre de valeurs aberrantes :", len(outliers))
    print(outliers[[colonne]].head(10))


# ==================================================
# ETAPE 4 : DETECTION DES DOUBLONS DE LIGNES
# ==================================================

df.columns = df.columns.str.strip()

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
# ETAPE 5 : DETECTION DES COLONNES INUTILES
# ==================================================

print("\n4. DETECTION DES COLONNES NON PERTINENTES")

if "Random_ID" in df.columns:
    print("Colonne non pertinente detectee : Random_ID")
else:
    print("Aucune colonne non pertinente detectee.")


# ==================================================
# ETAPE 6 : DETECTION DES COLONNES DUPLIQUEES
# ==================================================

print("\n5. DETECTION DES COLONNES DUPLIQUEES")

colonne_1 = "Ambient temperature (°C)"
colonne_2 = "Ambient temperature duplicate (°C)"

if df[colonne_1].equals(df[colonne_2]):
    print("Colonne dupliquee detectee :", colonne_2)
else:
    print("Aucune colonne dupliquee detectee.")


# ==================================================
# ETAPE 7 : DETECTION DES ERREURS DE TYPE
# ==================================================

print("\n6. DETECTION DES ERREURS DE TYPE")

colonne_cible = "DC power of a-Si (W)"

valeurs_numeriques = pd.to_numeric(
    df[colonne_cible],
    errors="coerce"
)

erreurs_type = df[
    df[colonne_cible].notna() &
    valeurs_numeriques.isna()
]

print("Nombre d'erreurs de type :", len(erreurs_type))
print(erreurs_type[[colonne_cible]])


# ==================================================
# FIN DE LA DETECTION
# ==================================================

print("\n" + "=" * 55)
print("DETECTION TERMINEE")
print("Aucune modification n'a ete effectuee.")
print("=" * 55)



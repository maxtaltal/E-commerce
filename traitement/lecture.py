import pandas as pd
COLONNES = ["reference", "client", "ville", "code_postal", "produit", "quantite",
"prix_unitaire", "date"]
COLONNES_NUMERIQUES = ["quantite", "prix_unitaire"]


def charger_csv(chemin):
    df = pd.read_csv(chemin, dtype={"code_postal": str}, encoding="utf-8")
    return df


def explorer_donnees(chemin):
    df = charger_csv(chemin)
    types = {}
    for colonne in df.columns:
        types[colonne] = str(df[colonne].dtype)

    manquantes = {}
    valeurs_na = df.isna().sum()
    for colonne in df.columns:
        manquantes[colonne] = int(valeurs_na[colonne])

    non_numeriques = []
    for colonne in COLONNES_NUMERIQUES:
        if not pd.api.types.is_numeric_dtype(df[colonne]):
            non_numeriques.append(colonne)

    exploration = {
        "forme": df.shape,
        "colonnes": list(df.columns),
        "types": types,
        "manquantes": manquantes,
        "non_numeriques": non_numeriques,
    }
    return exploration


def supprimer_champs_vides(df):
    avant = len(df)
    masque_vide = df["reference"].isna()
    for colonne in COLONNES:
        vide = df[colonne].isna() | (df[colonne].str.strip() == "")
        masque_vide = masque_vide | vide
    df = df.loc[~masque_vide].copy()
    return df, avant - len(df)


def supprimer_doublons(df):
 avant = len(df)
 df["reference"] = df["reference"].str.strip().str.upper()
 df = df.drop_duplicates(subset="reference", keep="first").copy()
 return df, avant - len(df)

def normaliser_texte(df):
    for colonne in COLONNES:
        df[colonne] = df[colonne].str.strip()
    df["client"] = df["client"].str.title()
    df["ville"] = df["ville"].str.title()
    return df


def code_postal_valide(code_postal):
    if len(code_postal) != 5 or not code_postal.isdigit():
        return False
    return True


def filtrer_codes_postaux(df):
    avant = len(df)
    masque_valide = df["code_postal"].apply(code_postal_valide)
    df = df.loc[masque_valide].copy()
    return df, avant - len(df)

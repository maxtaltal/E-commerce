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

def convertir_nombre(valeur):
    texte = valeur.replace(",", ".")
    try:
        return float(texte)
    except ValueError:
        return None


def filtrer_valeurs_numeriques(df):
    df["quantite"] = df["quantite"].apply(convertir_nombre)
    df["prix_unitaire"] = df["prix_unitaire"].apply(convertir_nombre)

    avant = len(df)
    masque_lisible = df["quantite"].notna() & df["prix_unitaire"].notna()
    df = df.loc[masque_lisible].copy()
    nb_illisibles = avant - len(df)

    avant = len(df)
    masque_correct = (df["quantite"] > 0) & (df["prix_unitaire"] > 0)
    df = df.loc[masque_correct].copy()
    nb_aberrantes = avant - len(df)

    return df, nb_illisibles, nb_aberrantes

def ajouter_total(df):
    df["quantite"] = df["quantite"].astype(int)
    df["total_commande"] = (df["quantite"] * df["prix_unitaire"]).round(2)
    return df


def nettoyer_donnees(chemin):
    df = pd.read_csv(chemin, dtype=str, encoding="utf-8")
    lignes_lues = len(df)
    rejets = {"champ_vide": 0, "doublon": 0, "code_postal": 0, "valeur_illisible": 0, "valeur_aberrante": 0}

    df, nb = supprimer_champs_vides(df)
    rejets["champ_vide"] = rejets["champ_vide"] + nb

    df, nb = supprimer_doublons(df)
    rejets["doublon"] = rejets["doublon"] + nb

    df = normaliser_texte(df)

    df, nb = filtrer_codes_postaux(df)
    rejets["code_postal"] = rejets["code_postal"] + nb

    df, nb_illisibles, nb_aberrantes = filtrer_valeurs_numeriques(df)
    rejets["valeur_illisible"] = rejets["valeur_illisible"] + nb_illisibles
    rejets["valeur_aberrante"] = rejets["valeur_aberrante"] + nb_aberrantes

    df = ajouter_total(df)
    df = df.reset_index(drop=True)
    lignes_retenues = len(df)
    return df, lignes_lues, lignes_retenues, rejets


if __name__ == "__main__":
    print(explorer_donnees("1_commandes.csv"))
    df_test, lues, retenues, rejets_test = nettoyer_donnees("1_commandes.csv")
    print(lues, retenues, rejets_test)
    print(df_test.head())


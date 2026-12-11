# hachage.py

def hacher(valeur, taille_table, methode):
    """Calcule l'indice de hachage selon la fonction sélectionnée."""
    if methode == "Modulo (Nombres)":
        try:
            return int(valeur) % taille_table
        except ValueError:
            return sum(ord(char) for char in str(valeur)) % taille_table
            
    elif methode == "Somme ASCII (Mots)":
        return sum(ord(char) for char in str(valeur)) % taille_table
        
    elif methode == "Polynôme (Mots)":
        h = 0
        for char in str(valeur):
            h = (31 * h + ord(char)) % taille_table
        return h

    return 0

def inserer_visuel(table, valeur, methode):
    """Insère une clé dans la table avec résolution des collisions par sondage linéaire."""
    n = len(table)
    if all(case is not None for case in table):
        yield table, -1, "pleine", -1
        return

    index_initial = hacher(valeur, n, methode)
    yield table, index_initial, "hachage", -1

    index_actuel = index_initial
    nb_sondages = 0

    while table[index_actuel] is not None:
        yield table, index_actuel, "collision", nb_sondages
        index_actuel = (index_actuel + 1) % n
        nb_sondages += 1
        yield table, index_actuel, "sondage", nb_sondages

    table[index_actuel] = valeur
    yield table, index_actuel, "insere", nb_sondages

# tas.py

def est_prioritaire(val1, val2, type_tas):
    """Compare deux éléments selon le type de tas (Max ou Min)."""
    if type_tas == "Max":
        return val1 > val2
    else:
        return val1 < val2

def tamiser_descendant_visuel(T, i, n, type_tas):
    """Restaure la propriété du tas par percolation descendante depuis l'indice i."""
    prioritaire = i
    gauche = 2 * i + 1
    droit = 2 * i + 2
    
    yield T, i, -1, "analyse", -1

    if gauche < n:
        yield T, prioritaire, gauche, "compare", -1
        if est_prioritaire(T[gauche], T[prioritaire], type_tas):
            prioritaire = gauche

    if droit < n:
        yield T, prioritaire, droit, "compare", -1
        if est_prioritaire(T[droit], T[prioritaire], type_tas):
            prioritaire = droit

    if prioritaire != i:
        T[i], T[prioritaire] = T[prioritaire], T[i]
        yield T, i, prioritaire, "swap", -1
        yield from tamiser_descendant_visuel(T, prioritaire, n, type_tas)
    else:
        yield T, i, -1, "valide", -1

def construire_tas_visuel(T, type_tas):
    """Construit un tas valide en place en Θ(n) (algorithme de Floyd)."""
    n = len(T)
    for i in range(n // 2 - 1, -1, -1):
        yield from tamiser_descendant_visuel(T, i, n, type_tas)

def extraire_racine_visuelle(T, type_tas):
    """Extrait la racine du tas et rétablit l'invariant en Θ(log n)."""
    n = len(T)
    if n == 0:
        return
    
    yield T, 0, -1, "extraire", -1
    
    if n == 1:
        T.pop()
        yield T, -1, -1, "fin_extraction", -1
        return

    T[0] = T.pop()
    yield T, 0, -1, "swap", -1 

    yield from tamiser_descendant_visuel(T, 0, len(T), type_tas)
    yield T, -1, -1, "fin_extraction", -1

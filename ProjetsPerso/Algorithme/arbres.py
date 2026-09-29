class NoeudABR:
    def __init__(self, valeur):
        self.valeur = valeur
        self.gauche = None
        self.droit = None

def inserer_visuel(noeud_actuel, valeur, racine_globale=None):
    # Initialisation de la racine globale pour la première photographie
    if racine_globale is None:
        racine_globale = noeud_actuel

    # Cas de base : l'arbre est vide, on crée la racine
    if noeud_actuel is None:
        return NoeudABR(valeur)

    # 1. Action Visuelle : On signale que l'ordinateur inspecte ce noeud
    yield racine_globale, noeud_actuel.valeur, valeur, "compare"

    # 2. Logique d'insertion ABR (Gauche si plus petit, Droit si plus grand)
    if valeur < noeud_actuel.valeur:
        if noeud_actuel.gauche is None:
            noeud_actuel.gauche = NoeudABR(valeur)
            # Action Visuelle : L'élément a trouvé sa place et est inséré
            yield racine_globale, noeud_actuel.gauche.valeur, valeur, "insere"
        else:
            yield from inserer_visuel(noeud_actuel.gauche, valeur, racine_globale)
            
    elif valeur > noeud_actuel.valeur:
        if noeud_actuel.droit is None:
            noeud_actuel.droit = NoeudABR(valeur)
            yield racine_globale, noeud_actuel.droit.valeur, valeur, "insere"
        else:
            yield from inserer_visuel(noeud_actuel.droit, valeur, racine_globale)
            
    return noeud_actuel


# --- LES 3 PARCOURS ACADÉMIQUES ---

def parcours_prefixe_visuel(noeud, racine_globale):
    if noeud is not None:
        # 1. Nœud (On visite la racine en premier)
        yield racine_globale, noeud.valeur, "visite"
        # 2. Gauche
        yield from parcours_prefixe_visuel(noeud.gauche, racine_globale)
        # 3. Droit
        yield from parcours_prefixe_visuel(noeud.droit, racine_globale)

def parcours_infixe_visuel(noeud, racine_globale):
    if noeud is not None:
        # 1. Gauche
        yield from parcours_infixe_visuel(noeud.gauche, racine_globale)
        # 2. Nœud (On visite la racine au milieu : donne le tri croissant !)
        yield racine_globale, noeud.valeur, "visite"
        # 3. Droit
        yield from parcours_infixe_visuel(noeud.droit, racine_globale)

def parcours_suffixe_visuel(noeud, racine_globale):
    if noeud is not None:
        # 1. Gauche
        yield from parcours_suffixe_visuel(noeud.gauche, racine_globale)
        # 2. Droit
        yield from parcours_suffixe_visuel(noeud.droit, racine_globale)
        # 3. Nœud (On visite la racine à la toute fin)
        yield racine_globale, noeud.valeur, "visite"

        
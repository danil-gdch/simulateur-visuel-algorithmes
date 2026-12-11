class NoeudABR:
    def __init__(self, valeur):
        self.valeur = valeur
        self.gauche = None
        self.droit = None

def inserer_visuel(noeud_actuel, valeur, racine_globale=None):
    if racine_globale is None:
        racine_globale = noeud_actuel

    if noeud_actuel is None:
        return NoeudABR(valeur)

    yield racine_globale, noeud_actuel.valeur, valeur, "compare"

    if valeur < noeud_actuel.valeur:
        if noeud_actuel.gauche is None:
            noeud_actuel.gauche = NoeudABR(valeur)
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

def parcours_prefixe_visuel(noeud, racine_globale):
    if noeud is not None:
        yield racine_globale, noeud.valeur, "visite"
        yield from parcours_prefixe_visuel(noeud.gauche, racine_globale)
        yield from parcours_prefixe_visuel(noeud.droit, racine_globale)

def parcours_infixe_visuel(noeud, racine_globale):
    if noeud is not None:
        yield from parcours_infixe_visuel(noeud.gauche, racine_globale)
        yield racine_globale, noeud.valeur, "visite"
        yield from parcours_infixe_visuel(noeud.droit, racine_globale)

def parcours_suffixe_visuel(noeud, racine_globale):
    if noeud is not None:
        yield from parcours_suffixe_visuel(noeud.gauche, racine_globale)
        yield from parcours_suffixe_visuel(noeud.droit, racine_globale)
        yield racine_globale, noeud.valeur, "visite"

        

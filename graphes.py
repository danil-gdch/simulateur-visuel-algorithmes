import math

def dijkstra_visuel(graphe, depart, arrivee):
    distances = {sommet: math.inf for sommet in graphe}
    distances[depart] = 0
    predecesseurs = {sommet: None for sommet in graphe}
    
    non_visites = list(graphe.keys())
    visites = []

    while non_visites:
        noeud_actuel = min(non_visites, key=lambda sommet: distances[sommet])
        
        if distances[noeud_actuel] == math.inf or noeud_actuel == arrivee:
            break

        non_visites.remove(noeud_actuel)
        
        yield distances, predecesseurs, visites, noeud_actuel, None, "installation"

        for voisin, poids in graphe[noeud_actuel].items():
            if voisin in non_visites:
                yield distances, predecesseurs, visites, noeud_actuel, voisin, "analyse_route"
                
                nouvelle_distance = distances[noeud_actuel] + poids
                
                # relachement de l'arc
                if nouvelle_distance < distances[voisin]:
                    distances[voisin] = nouvelle_distance
                    predecesseurs[voisin] = noeud_actuel
                    
                    yield distances, predecesseurs, visites, noeud_actuel, voisin, "mise_a_jour"
        
        visites.append(noeud_actuel)
        
    yield distances, predecesseurs, visites, noeud_actuel, None, "termine"

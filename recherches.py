def dichotomie_visuelle(tableau, cible):
    gauche = 0
    droite = len(tableau) - 1
    
    while gauche <= droite:
        milieu = (gauche + droite) // 2
        
        yield gauche, droite, milieu, "analyse"
        
        if tableau[milieu] == cible:
            yield gauche, droite, milieu, "trouve"
            return milieu
            
        elif tableau[milieu] < cible:
            gauche = milieu + 1
        else:
            droite = milieu - 1
            
    yield gauche, droite, -1, "absent"
    return -1

def partition_visuelle(T, deb, fin):
    pivot = T[fin]
    i = deb - 1
    
    for j in range(deb, fin):
        # Action 1 : On signale une COMPARAISON avec le pivot
        yield T, j, fin, "compare", fin 
        
        if T[j] <= pivot:
            i += 1
            T[i], T[j] = T[j], T[i]
            # Action 2 : On signale un ÉCHANGE
            if i != j: # (inutile d'animer si l'élément s'échange avec lui-même)
                yield T, i, j, "swap", fin 

    # Placement final du pivot
    T[i + 1], T[fin] = T[fin], T[i + 1]
    # On signale le déplacement final du pivot
    yield T, i + 1, fin, "swap", i + 1 
    
    return i + 1

def tri_rapide_visuel(T, deb, fin):
    if deb < fin:
        pivot_idx = yield from partition_visuelle(T, deb, fin)
        yield from tri_rapide_visuel(T, deb, pivot_idx - 1)
        yield from tri_rapide_visuel(T, pivot_idx + 1, fin)
        

def tri_selection_visuel(T, deb, fin):
    # La signature (T, deb, fin) est gardée pour être compatible avec ton bouton
    n = len(T)
    for i in range(n):
        min_idx = i
        for j in range(i+1, n):
            yield T, min_idx, j, "compare", -1
            if T[j] < T[min_idx]:
                min_idx = j
        if min_idx != i:
            T[i], T[min_idx] = T[min_idx], T[i]
            yield T, i, min_idx, "swap", -1

def tri_insertion_visuel(T, deb, fin):
    n = len(T)
    for i in range(1, n):
        cle = T[i]
        j = i - 1
        while j >= 0:
            yield T, j, j+1, "compare", -1
            if T[j] > cle:
                T[j + 1] = T[j]
                yield T, j, j+1, "swap", -1
                j -= 1
            else:
                break
        T[j + 1] = cle
        yield T, j+1, -1, "swap", -1
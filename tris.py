def partition_visuelle(T, deb, fin):
    pivot = T[fin]
    i = deb - 1
    
    for j in range(deb, fin):
        yield T, j, fin, "compare", fin 
        
        if T[j] <= pivot:
            i += 1
            T[i], T[j] = T[j], T[i]
            if i != j: 
                yield T, i, j, "swap", fin 

    T[i + 1], T[fin] = T[fin], T[i + 1]
    yield T, i + 1, fin, "swap", i + 1 
    
    return i + 1

def tri_rapide_visuel(T, deb, fin):
    if deb < fin:
        pivot_idx = yield from partition_visuelle(T, deb, fin)
        yield from tri_rapide_visuel(T, deb, pivot_idx - 1)
        yield from tri_rapide_visuel(T, pivot_idx + 1, fin)
        

def tri_selection_visuel(T, deb, fin):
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


def fusionner_visuel(T, deb, milieu, fin):
    # Sous-tableaux auxiliaires
    L = T[deb:milieu + 1]
    R = T[milieu + 1:fin + 1]

    for index in range(deb, fin + 1):
        yield T, index, -1, "extraire", -1

    i = 0
    j = 0
    k = deb

    while i < len(L) and j < len(R):
        yield T, deb + i, milieu + 1 + j, "compare", -1
        
        if L[i] <= R[j]:
            T[k] = L[i]
            yield T, k, -1, "swap", -1
            i += 1
        else:
            T[k] = R[j]
            yield T, k, -1, "swap", -1
            j += 1
        k += 1
    while i < len(L):
        T[k] = L[i]
        yield T, k, -1, "swap", -1
        i += 1
        k += 1

    while j < len(R):
        T[k] = R[j]
        yield T, k, -1, "swap", -1
        j += 1
        k += 1

def tri_fusion_visuel(T, deb, fin):
    if deb < fin:
        milieu = (deb + fin) // 2
        # 1 : Diviser
        yield from tri_fusion_visuel(T, deb, milieu)
        yield from tri_fusion_visuel(T, milieu + 1, fin)
        # 2 : Fusionner
        yield from fusionner_visuel(T, deb, milieu, fin)

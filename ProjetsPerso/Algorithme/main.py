import customtkinter as ctk
import random
import tris
import arbres  # NOUVEAU : Branchement de ton moteur d'arbres

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SimulateurAlgo(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Laboratoire Visuel d'Algorithmique")
        # On agrandit légèrement la fenêtre pour que l'arbre ait de la place
        self.geometry("950x700")

        # --- LE SYSTÈME D'ONGLETS ---
        self.onglets = ctk.CTkTabview(self)
        self.onglets.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_tri = self.onglets.add("Tri Rapide")
        self.tab_abr = self.onglets.add("Arbre Binaire (ABR)")

        self.vitesse_var = ctk.DoubleVar(value=200)

        # --- INITIALISATION : TRI RAPIDE ---
        self.largeur_canvas = 850
        self.hauteur_canvas = 450
        self.taille_tableau = 25
        self.donnees = []
        self.historique_tri = []
        self.index_etape_tri = 0
        self.en_lecture_tri = False
        
        self.creer_interface_tri()
        self.generer_tableau()

        # --- INITIALISATION : ARBRES BINAIRES ---
        self.racine_abr = None
        
        self.creer_interface_abr()

    def creer_pastille_legende(self, parent, couleur, texte):
        cadre = ctk.CTkFrame(parent, fg_color="transparent")
        cadre.pack(side="left", padx=15)
        pastille = ctk.CTkLabel(cadre, text="■", text_color=couleur, font=("Arial", 18))
        pastille.pack(side="left", padx=(0, 5))
        ctk.CTkLabel(cadre, text=texte).pack(side="left")

    
    # ==========================================
    # PARTIE 1 : LABORATOIRE DE TRIS
    # ==========================================
    def creer_interface_tri(self):
        cadre_controles = ctk.CTkFrame(self.tab_tri)
        cadre_controles.pack(pady=10, fill="x")

        ctk.CTkButton(cadre_controles, text="Nouveau", width=80, command=self.generer_tableau).pack(side="left", padx=10)
        
        # NOUVEAU : Le sélecteur d'algorithme
        self.algo_tri_var = ctk.StringVar(value="Tri Rapide")
        self.menu_algo = ctk.CTkOptionMenu(
            cadre_controles, 
            values=["Tri Rapide", "Tri Sélection", "Tri Insertion"], 
            variable=self.algo_tri_var, 
            width=130
        )
        self.menu_algo.pack(side="left", padx=5)

        ctk.CTkButton(cadre_controles, text="Calculer Tri", command=self.preparer_tri).pack(side="left", padx=5)

        self.btn_prec = ctk.CTkButton(cadre_controles, text="<", width=30, command=self.etape_precedente_tri, state="disabled")
        self.btn_prec.pack(side="left", padx=15)

        self.btn_pause_tri = ctk.CTkButton(cadre_controles, text="Lecture", width=60, command=self.basculer_pause_tri, state="disabled")
        self.btn_pause_tri.pack(side="left", padx=5)

        self.btn_suiv = ctk.CTkButton(cadre_controles, text=">", width=30, command=self.etape_suivante_tri, state="disabled")
        self.btn_suiv.pack(side="left", padx=5)

        ctk.CTkLabel(cadre_controles, text="Vitesse :").pack(side="left", padx=(15, 5))
        ctk.CTkSlider(cadre_controles, from_=10, to=500, variable=self.vitesse_var, width=100).pack(side="left", padx=5)

        # Les compteurs de complexité
        cadre_compteurs = ctk.CTkFrame(self.tab_tri, fg_color="transparent")
        cadre_compteurs.pack(pady=0, fill="x")
        
        self.label_comp_tri = ctk.CTkLabel(cadre_compteurs, text="Comparaisons : 0", font=("Arial", 16, "bold"), text_color="#9b59b6")
        self.label_comp_tri.pack(side="left", padx=20)
        
        self.label_ech_tri = ctk.CTkLabel(cadre_compteurs, text="Échanges : 0", font=("Arial", 16, "bold"), text_color="#e74c3c")
        self.label_ech_tri.pack(side="left", padx=20)

        cadre_legende = ctk.CTkFrame(self.tab_tri, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        for coul, txt in [("#1f6aa5", "Attente"), ("#f1c40f", "Pivot"), ("#9b59b6", "Compare"), ("#e74c3c", "Échange"), ("#2ecc71", "Trié")]:
            self.creer_pastille_legende(cadre_legende, coul, txt)

        self.canvas_tri = ctk.CTkCanvas(self.tab_tri, width=self.largeur_canvas, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_tri.pack(pady=10)

    def generer_tableau(self):
        self.en_lecture_tri = False
        self.donnees = [random.randint(20, 400) for _ in range(self.taille_tableau)]
        self.dessiner_tableau(self.donnees, ['#1f6aa5'] * self.taille_tableau)
        self.btn_pause_tri.configure(state="disabled", text="Lecture")
        self.btn_prec.configure(state="disabled")
        self.btn_suiv.configure(state="disabled")
        # Réinitialisation des compteurs visuels
        self.label_comp_tri.configure(text="Comparaisons : 0")
        self.label_ech_tri.configure(text="Échanges : 0")

    def preparer_tri(self):
        # 1. Aiguillage mathématique basé sur le menu déroulant
        algo_choisi = self.algo_tri_var.get()
        donnees_copie = list(self.donnees)
        n = len(donnees_copie)
        
        if algo_choisi == "Tri Rapide":
            generateur = tris.tri_rapide_visuel(donnees_copie, 0, n - 1)
        elif algo_choisi == "Tri Sélection":
            generateur = tris.tri_selection_visuel(donnees_copie, 0, n - 1)
        elif algo_choisi == "Tri Insertion":
            generateur = tris.tri_insertion_visuel(donnees_copie, 0, n - 1)

        # 2. Enregistrement sur le magnétoscope
        self.historique_tri = []
        nb_comp = 0
        nb_ech = 0
        
        for etat, idx1, idx2, action, pivot_idx in generateur:
            if action == "compare": nb_comp += 1
            elif action == "swap": nb_ech += 1
            self.historique_tri.append((list(etat), idx1, idx2, action, pivot_idx, nb_comp, nb_ech))
            
        self.index_etape_tri = 0
        for btn in [self.btn_prec, self.btn_pause_tri, self.btn_suiv]: 
            btn.configure(state="normal")
        
        self.basculer_pause_tri()

    def basculer_pause_tri(self):
        self.en_lecture_tri = not self.en_lecture_tri
        if self.en_lecture_tri:
            self.btn_pause_tri.configure(text="Pause")
            self.lire_historique_tri()
        else:
            self.btn_pause_tri.configure(text="Lecture")

    def lire_historique_tri(self):
        if not self.en_lecture_tri: return
        if self.index_etape_tri < len(self.historique_tri):
            self.afficher_image_tri(self.index_etape_tri)
            self.index_etape_tri += 1
            self.after(int(self.vitesse_var.get()), self.lire_historique_tri)
        else:
            self.en_lecture_tri = False
            self.btn_pause_tri.configure(text="Terminé", state="disabled")
            self.dessiner_tableau(self.historique_tri[-1][0], ['#2ecc71'] * self.taille_tableau)

    def etape_precedente_tri(self):
        self.en_lecture_tri = False 
        self.btn_pause_tri.configure(text="Lecture")
        if self.index_etape_tri > 0:
            self.index_etape_tri -= 1
            self.afficher_image_tri(self.index_etape_tri)

    def etape_suivante_tri(self):
        self.en_lecture_tri = False
        self.btn_pause_tri.configure(text="Lecture")
        if self.index_etape_tri < len(self.historique_tri) - 1:
            self.index_etape_tri += 1
            self.afficher_image_tri(self.index_etape_tri)

    def afficher_image_tri(self, index):
        # On récupère les 7 variables enregistrées (dont les 2 compteurs)
        etat, idx1, idx2, action, piv, nb_comp, nb_ech = self.historique_tri[index]
        
        # Mise à jour de l'affichage textuel
        self.label_comp_tri.configure(text=f"Comparaisons : {nb_comp}")
        self.label_ech_tri.configure(text=f"Échanges : {nb_ech}")
        
        # Mise à jour des couleurs
        couleurs = ['#1f6aa5'] * self.taille_tableau
        if piv != -1: couleurs[piv] = '#f1c40f'
        c_act = '#e74c3c' if action == "swap" else '#9b59b6'
        if idx1 != -1 and idx1 != piv: couleurs[idx1] = c_act
        if idx2 != -1 and idx2 != piv: couleurs[idx2] = c_act
        self.dessiner_tableau(etat, couleurs)

    def dessiner_tableau(self, donnees, couleurs):
        self.canvas_tri.delete("all")
        l_barre = self.largeur_canvas / self.taille_tableau
        for i, v in enumerate(donnees):
            x0, y0 = i * l_barre, self.hauteur_canvas - v
            x1, y1 = (i + 1) * l_barre, self.hauteur_canvas
            self.canvas_tri.create_rectangle(x0, y0, x1, y1, fill=couleurs[i], outline="#1a1a1a")
            self.canvas_tri.create_text(x0 + (l_barre / 2), y0 - 12, text=str(v), fill="white", font=("Arial", 9, "bold"))
        self.update_idletasks()

    # ==========================================
    # PARTIE 2 : ARBRES BINAIRES
    # ==========================================
    def creer_interface_abr(self):
        cadre_ctrl = ctk.CTkFrame(self.tab_abr)
        cadre_ctrl.pack(pady=10, fill="x")

        self.entree_valeur = ctk.CTkEntry(cadre_ctrl, width=100, placeholder_text="Ex: 42")
        self.entree_valeur.pack(side="left", padx=10)
        self.entree_valeur.bind("<Return>", lambda event: self.lancer_insertion_abr())
        
        ctk.CTkButton(cadre_ctrl, text="Insérer", command=self.lancer_insertion_abr).pack(side="left", padx=5)
        ctk.CTkButton(cadre_ctrl, text="Vider l'Arbre", command=self.vider_arbre, fg_color="#c0392b", hover_color="#e74c3c").pack(side="right", padx=10)

        # NOUVEAU : Zone des Parcours
        cadre_parcours = ctk.CTkFrame(self.tab_abr, fg_color="transparent")
        cadre_parcours.pack(pady=5, fill="x")
        
        ctk.CTkButton(cadre_parcours, text="Préfixe", width=80, command=lambda: self.lancer_parcours("prefixe")).pack(side="left", padx=5)
        ctk.CTkButton(cadre_parcours, text="Infixe", width=80, command=lambda: self.lancer_parcours("infixe")).pack(side="left", padx=5)
        ctk.CTkButton(cadre_parcours, text="Suffixe", width=80, command=lambda: self.lancer_parcours("suffixe")).pack(side="left", padx=5)
        
        self.label_resultat = ctk.CTkLabel(cadre_parcours, text="", font=("Arial", 16, "bold"), text_color="#e67e22")
        self.label_resultat.pack(side="left", padx=20)

        # Légende mise à jour
        cadre_legende = ctk.CTkFrame(self.tab_abr, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        self.creer_pastille_legende(cadre_legende, "#1f6aa5", "Existant")
        self.creer_pastille_legende(cadre_legende, "#9b59b6", "Comparaison")
        self.creer_pastille_legende(cadre_legende, "#2ecc71", "Inséré")
        self.creer_pastille_legende(cadre_legende, "#e67e22", "Visité (Parcours)") # Orange pour le parcours

        self.canvas_abr = ctk.CTkCanvas(self.tab_abr, width=self.largeur_canvas, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_abr.pack(pady=10)

    def vider_arbre(self):
        self.racine_abr = None
        self.label_resultat.configure(text="")
        self.canvas_abr.delete("all")

    def lancer_insertion_abr(self):
        try: valeur = int(self.entree_valeur.get())
        except ValueError: return
        self.entree_valeur.delete(0, 'end')
        
        generateur = arbres.inserer_visuel(self.racine_abr, valeur)
        self.animer_action_abr(generateur)

    # --- NOUVEAU : Moteur de Parcours ---
    def lancer_parcours(self, type_parcours):
        if not self.racine_abr: return
        self.label_resultat.configure(text=f"{type_parcours.capitalize()} : ")
        
        if type_parcours == "prefixe": gen = arbres.parcours_prefixe_visuel(self.racine_abr, self.racine_abr)
        elif type_parcours == "infixe": gen = arbres.parcours_infixe_visuel(self.racine_abr, self.racine_abr)
        else: gen = arbres.parcours_suffixe_visuel(self.racine_abr, self.racine_abr)
        
        self.animer_action_abr(gen, est_parcours=True)

    def animer_action_abr(self, generateur, est_parcours=False):
        try:
            # On récupère les données envoyées par arbres.py (4 variables si insertion, 3 si parcours)
            donnees = next(generateur)
            racine_temp, noeud_inspecte = donnees[0], donnees[1]
            type_action = donnees[-1]
            
            self.canvas_abr.delete("all")
            self.dessiner_noeud(racine_temp, self.largeur_canvas / 2, 40, self.largeur_canvas / 4, noeud_inspecte, type_action)
            
            # Si c'est un parcours, on ajoute le nombre en direct au texte
            if est_parcours and type_action == "visite":
                texte_actuel = self.label_resultat.cget("text")
                # On évite d'ajouter le même nœud plusieurs fois si l'animation bégaie
                if not texte_actuel.endswith(str(noeud_inspecte) + " - "):
                    self.label_resultat.configure(text=texte_actuel + str(noeud_inspecte) + " - ")
            
            self.after(int(self.vitesse_var.get()) * 3, self.animer_action_abr, generateur, est_parcours)
            
        except StopIteration as e:
            if not est_parcours: self.racine_abr = e.value # Met à jour la racine uniquement si c'est une insertion
            self.canvas_abr.delete("all")
            self.dessiner_noeud(self.racine_abr, self.largeur_canvas / 2, 40, self.largeur_canvas / 4, None, None)
            
            if est_parcours:
                # Nettoyer le " - " à la fin du texte
                txt = self.label_resultat.cget("text")
                if txt.endswith(" - "): self.label_resultat.configure(text=txt[:-3])

    def dessiner_noeud(self, noeud, x, y, ecart_x, noeud_actif, type_action):
        if noeud is None: return

        if noeud.gauche:
            x_gauche, y_gauche = x - ecart_x, y + 60
            self.canvas_abr.create_line(x, y, x_gauche, y_gauche, fill="white", width=2)
            self.dessiner_noeud(noeud.gauche, x_gauche, y_gauche, ecart_x / 2, noeud_actif, type_action)
            
        if noeud.droit:
            x_droit, y_droit = x + ecart_x, y + 60
            self.canvas_abr.create_line(x, y, x_droit, y_droit, fill="white", width=2)
            self.dessiner_noeud(noeud.droit, x_droit, y_droit, ecart_x / 2, noeud_actif, type_action)

        couleur = "#1f6aa5"
        if noeud_actif == noeud.valeur:
            if type_action == "compare": couleur = "#9b59b6"
            elif type_action == "insere": couleur = "#2ecc71"
            elif type_action == "visite": couleur = "#e67e22" # Bulle orange pour le scanner

        self.canvas_abr.create_oval(x-20, y-20, x+20, y+20, fill=couleur, outline="white")
        self.canvas_abr.create_text(x, y, text=str(noeud.valeur), fill="white", font=("Arial", 11, "bold"))

if __name__ == "__main__":
    app = SimulateurAlgo()
    app.mainloop()
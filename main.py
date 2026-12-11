import math
import random
import customtkinter as ctk

import arbres
import graphes
import hachage
import recherches
import tas
import tris

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SimulateurAlgo(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Laboratoire Visuel d'Algorithmique")
        self.geometry("950x700")

        # Système d'onglets
        self.onglets = ctk.CTkTabview(self)
        self.onglets.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_tri = self.onglets.add("Tri Rapide")
        self.tab_abr = self.onglets.add("Arbre Binaire (ABR)")
        self.tab_graphe = self.onglets.add("Théorie des Graphes")
        self.tab_recherche = self.onglets.add("Dichotomie")
        self.tab_tas = self.onglets.add("Tas Binaires")
        self.tab_hachage = self.onglets.add("Hachage")

        self.vitesse_var = ctk.DoubleVar(value=200)
        self.largeur_canvas = 850
        self.hauteur_canvas = 450

        # Initialisation : Tris
        self.taille_tableau = 25
        self.donnees = []
        self.historique_tri = []
        self.index_etape_tri = 0
        self.en_lecture_tri = False
        self.creer_interface_tri()
        self.generer_tableau()

        # Initialisation : Arbres Binaires de Recherche
        self.racine_abr = None
        self.creer_interface_abr()

        # Initialisation : Graphes (Dijkstra)
        self.creer_interface_graphe()
        self.generer_reseau_routier()

        # Initialisation : Recherche Dichotomique
        self.creer_interface_recherche()
        self.generer_tableau_trie()

        # Initialisation : Tas Binaires
        self.creer_interface_tas()
        self.generer_donnees_tas()

        # Initialisation : Tables de Hachage
        self.creer_interface_hachage()
        self.generer_table_hachage()

    def creer_pastille_legende(self, parent, couleur, texte):
        cadre = ctk.CTkFrame(parent, fg_color="transparent")
        cadre.pack(side="left", padx=15)
        pastille = ctk.CTkLabel(cadre, text="■", text_color=couleur, font=("Arial", 18))
        pastille.pack(side="left", padx=(0, 5))
        ctk.CTkLabel(cadre, text=texte).pack(side="left")

    # ==========================================
    # PARTIE 1 : ALGORITHMES DE TRI
    # ==========================================
    def creer_interface_tri(self):
        cadre_controles = ctk.CTkFrame(self.tab_tri)
        cadre_controles.pack(pady=10, fill="x")

        ctk.CTkButton(cadre_controles, text="Nouveau", width=80, command=self.generer_tableau).pack(side="left", padx=10)

        self.algo_tri_var = ctk.StringVar(value="Tri Rapide")
        self.menu_algo = ctk.CTkOptionMenu(
            cadre_controles,
            values=["Tri Rapide", "Tri Sélection", "Tri Insertion", "Tri Fusion"],
            variable=self.algo_tri_var,
            width=130,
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

        cadre_compteurs = ctk.CTkFrame(self.tab_tri, fg_color="transparent")
        cadre_compteurs.pack(pady=0, fill="x")

        self.label_comp_tri = ctk.CTkLabel(cadre_compteurs, text="Comparaisons : 0", font=("Arial", 16, "bold"), text_color="#9b59b6")
        self.label_comp_tri.pack(side="left", padx=20)

        self.label_ech_tri = ctk.CTkLabel(cadre_compteurs, text="Échanges : 0", font=("Arial", 16, "bold"), text_color="#e74c3c")
        self.label_ech_tri.pack(side="left", padx=20)

        self.label_complexite = ctk.CTkLabel(cadre_compteurs, text="Complexité : -", font=("Arial", 14, "italic"), text_color="#aaaaaa")
        self.label_complexite.pack(side="left", padx=30)

        cadre_legende = ctk.CTkFrame(self.tab_tri, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        for coul, txt in [("#1f6aa5", "Attente"), ("#f1c40f", "Pivot"), ("#9b59b6", "Compare"), ("#e74c3c", "Échange"), ("#2ecc71", "Trié")]:
            self.creer_pastille_legende(cadre_legende, coul, txt)

        self.canvas_tri = ctk.CTkCanvas(self.tab_tri, width=self.largeur_canvas, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_tri.pack(pady=10)

    def generer_tableau(self):
        self.en_lecture_tri = False
        self.donnees = [random.randint(20, 400) for _ in range(self.taille_tableau)]
        self.dessiner_tableau(self.donnees, ["#1f6aa5"] * self.taille_tableau)
        self.btn_pause_tri.configure(state="disabled", text="Lecture")
        self.btn_prec.configure(state="disabled")
        self.btn_suiv.configure(state="disabled")
        self.label_comp_tri.configure(text="Comparaisons : 0")
        self.label_ech_tri.configure(text="Échanges : 0")

    def preparer_tri(self):
        algo_choisi = self.algo_tri_var.get()
        donnees_copie = list(self.donnees)
        n = len(donnees_copie)
        generateur = None

        if algo_choisi == "Tri Rapide":
            self.label_complexite.configure(text="Théorie : Moy O(n log n) | Pire O(n²)")
            generateur = tris.tri_rapide_visuel(donnees_copie, 0, n - 1)
        elif algo_choisi == "Tri Fusion":
            self.label_complexite.configure(text="Théorie : Temps O(n log n) | Espace O(n)")
            generateur = tris.tri_fusion_visuel(donnees_copie, 0, n - 1)
        elif algo_choisi == "Tri Sélection":
            self.label_complexite.configure(text="Théorie : Temps O(n²) strict")
            generateur = tris.tri_selection_visuel(donnees_copie, 0, n - 1)
        elif algo_choisi == "Tri Insertion":
            self.label_complexite.configure(text="Théorie : Pire O(n²) | Meilleur O(n)")
            generateur = tris.tri_insertion_visuel(donnees_copie, 0, n - 1)

        self.historique_tri = []
        nb_comp = 0
        nb_ech = 0

        if generateur:
            for donnees_yield in generateur:
                if not isinstance(donnees_yield, (list, tuple)) or len(donnees_yield) < 4:
                    continue

                etat = list(donnees_yield[0])
                idx1 = donnees_yield[1]
                idx2 = donnees_yield[2]
                action = donnees_yield[3]
                pivot_idx = donnees_yield[4] if len(donnees_yield) > 4 else -1

                if action == "compare":
                    nb_comp += 1
                elif action == "swap":
                    nb_ech += 1

                self.historique_tri.append((etat, idx1, idx2, action, pivot_idx, nb_comp, nb_ech))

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
        if not self.en_lecture_tri:
            return
        if self.index_etape_tri < len(self.historique_tri):
            self.afficher_image_tri(self.index_etape_tri)
            self.index_etape_tri += 1
            self.after(int(self.vitesse_var.get()), self.lire_historique_tri)
        else:
            self.en_lecture_tri = False
            self.btn_pause_tri.configure(text="Terminé", state="disabled")
            self.dessiner_tableau(self.historique_tri[-1][0], ["#2ecc71"] * self.taille_tableau)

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
        etat, idx1, idx2, action, piv, nb_comp, nb_ech = self.historique_tri[index]

        self.label_comp_tri.configure(text=f"Comparaisons : {nb_comp}")
        self.label_ech_tri.configure(text=f"Échanges/Écritures : {nb_ech}")

        couleurs = ["#1f6aa5"] * self.taille_tableau

        if action == "extraire":
            couleurs = ["#1a1a1a"] * self.taille_tableau
            couleurs[idx1] = "#e67e22"
        else:
            if piv != -1:
                couleurs[piv] = "#f1c40f"
            c_act = "#e74c3c" if action == "swap" else "#9b59b6"
            if idx1 != -1 and idx1 != piv:
                couleurs[idx1] = c_act
            if idx2 != -1 and idx2 != piv:
                couleurs[idx2] = c_act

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
    # PARTIE 2 : ARBRES BINAIRES DE RECHERCHE
    # ==========================================
    def creer_interface_abr(self):
        cadre_ctrl = ctk.CTkFrame(self.tab_abr)
        cadre_ctrl.pack(pady=10, fill="x")

        self.entree_valeur = ctk.CTkEntry(cadre_ctrl, width=100, placeholder_text="Ex: 42")
        self.entree_valeur.pack(side="left", padx=10)
        self.entree_valeur.bind("<Return>", lambda event: self.lancer_insertion_abr())

        ctk.CTkButton(cadre_ctrl, text="Insérer", command=self.lancer_insertion_abr).pack(side="left", padx=5)
        ctk.CTkButton(cadre_ctrl, text="Vider l'Arbre", command=self.vider_arbre, fg_color="#c0392b", hover_color="#e74c3c").pack(side="right", padx=10)

        cadre_parcours = ctk.CTkFrame(self.tab_abr, fg_color="transparent")
        cadre_parcours.pack(pady=5, fill="x")

        ctk.CTkButton(cadre_parcours, text="Préfixe", width=80, command=lambda: self.lancer_parcours("prefixe")).pack(side="left", padx=5)
        ctk.CTkButton(cadre_parcours, text="Infixe", width=80, command=lambda: self.lancer_parcours("infixe")).pack(side="left", padx=5)
        ctk.CTkButton(cadre_parcours, text="Suffixe", width=80, command=lambda: self.lancer_parcours("suffixe")).pack(side="left", padx=5)

        self.label_resultat = ctk.CTkLabel(cadre_parcours, text="", font=("Arial", 16, "bold"), text_color="#e67e22")
        self.label_resultat.pack(side="left", padx=20)

        cadre_legende = ctk.CTkFrame(self.tab_abr, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        self.creer_pastille_legende(cadre_legende, "#1f6aa5", "Existant")
        self.creer_pastille_legende(cadre_legende, "#9b59b6", "Comparaison")
        self.creer_pastille_legende(cadre_legende, "#2ecc71", "Inséré")
        self.creer_pastille_legende(cadre_legende, "#e67e22", "Visité (Parcours)")

        cadre_theorie = ctk.CTkFrame(self.tab_abr, fg_color="transparent")
        cadre_theorie.pack(pady=(0, 5), fill="x")
        ctk.CTkLabel(
            cadre_theorie,
            text="Recherche / Insertion : Moyenne Θ(log n) | Pire cas (Déséquilibré) : Θ(n)",
            font=("Arial", 13, "italic"),
            text_color="#aaaaaa",
        ).pack()

        self.canvas_abr = ctk.CTkCanvas(self.tab_abr, width=self.largeur_canvas, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_abr.pack(pady=10)

    def vider_arbre(self):
        self.racine_abr = None
        self.label_resultat.configure(text="")
        self.canvas_abr.delete("all")

    def lancer_insertion_abr(self):
        try:
            valeur = int(self.entree_valeur.get())
        except ValueError:
            return
        self.entree_valeur.delete(0, "end")

        generateur = arbres.inserer_visuel(self.racine_abr, valeur)
        self.animer_action_abr(generateur)

    def lancer_parcours(self, type_parcours):
        if not self.racine_abr:
            return
        self.label_resultat.configure(text=f"{type_parcours.capitalize()} : ")

        if type_parcours == "prefixe":
            gen = arbres.parcours_prefixe_visuel(self.racine_abr, self.racine_abr)
        elif type_parcours == "infixe":
            gen = arbres.parcours_infixe_visuel(self.racine_abr, self.racine_abr)
        else:
            gen = arbres.parcours_suffixe_visuel(self.racine_abr, self.racine_abr)

        self.animer_action_abr(gen, est_parcours=True)

    def animer_action_abr(self, generateur, est_parcours=False):
        try:
            donnees = next(generateur)
            racine_temp, noeud_inspecte = donnees[0], donnees[1]
            type_action = donnees[-1]

            self.canvas_abr.delete("all")
            self.dessiner_noeud(racine_temp, self.largeur_canvas / 2, 40, self.largeur_canvas / 4, noeud_inspecte, type_action)

            if est_parcours and type_action == "visite":
                texte_actuel = self.label_resultat.cget("text")
                if not texte_actuel.endswith(str(noeud_inspecte) + " - "):
                    self.label_resultat.configure(text=texte_actuel + str(noeud_inspecte) + " - ")

            self.after(int(self.vitesse_var.get()) * 3, self.animer_action_abr, generateur, est_parcours)

        except StopIteration as e:
            if not est_parcours:
                self.racine_abr = e.value
            self.canvas_abr.delete("all")
            self.dessiner_noeud(self.racine_abr, self.largeur_canvas / 2, 40, self.largeur_canvas / 4, None, None)

            if est_parcours:
                txt = self.label_resultat.cget("text")
                if txt.endswith(" - "):
                    self.label_resultat.configure(text=txt[:-3])

    def dessiner_noeud(self, noeud, x, y, ecart_x, noeud_actif, type_action):
        if noeud is None:
            return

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
            if type_action == "compare":
                couleur = "#9b59b6"
            elif type_action == "insere":
                couleur = "#2ecc71"
            elif type_action == "visite":
                couleur = "#e67e22"

        self.canvas_abr.create_oval(x - 20, y - 20, x + 20, y + 20, fill=couleur, outline="white")
        self.canvas_abr.create_text(x, y, text=str(noeud.valeur), fill="white", font=("Arial", 11, "bold"))

    # ==========================================
    # PARTIE 3 : THÉORIE DES GRAPHES (DIJKSTRA)
    # ==========================================
    def creer_interface_graphe(self):
        self.villes = ["Paris", "Troyes", "Dijon", "Lyon", "Orléans", "Auxerre", "Besançon"]

        cadre_ctrl = ctk.CTkFrame(self.tab_graphe)
        cadre_ctrl.pack(pady=10, fill="x")

        ctk.CTkLabel(cadre_ctrl, text="Départ :").pack(side="left", padx=(10, 2))
        self.var_depart = ctk.StringVar(value="Paris")
        ctk.CTkOptionMenu(cadre_ctrl, values=self.villes, variable=self.var_depart, width=110).pack(side="left", padx=5)

        ctk.CTkLabel(cadre_ctrl, text="Arrivée :").pack(side="left", padx=(10, 2))
        self.var_arrivee = ctk.StringVar(value="Lyon")
        ctk.CTkOptionMenu(cadre_ctrl, values=self.villes, variable=self.var_arrivee, width=110).pack(side="left", padx=5)

        ctk.CTkButton(cadre_ctrl, text="Calculer", command=self.preparer_dijkstra, width=80).pack(side="left", padx=15)

        self.btn_prec_g = ctk.CTkButton(cadre_ctrl, text="<", width=30, command=self.etape_precedente_dijkstra, state="disabled")
        self.btn_prec_g.pack(side="left", padx=5)

        self.btn_pause_g = ctk.CTkButton(cadre_ctrl, text="Lecture", width=60, command=self.basculer_pause_dijkstra, state="disabled")
        self.btn_pause_g.pack(side="left", padx=5)

        self.btn_suiv_g = ctk.CTkButton(cadre_ctrl, text=">", width=30, command=self.etape_suivante_dijkstra, state="disabled")
        self.btn_suiv_g.pack(side="left", padx=5)

        cadre_infos_graphe = ctk.CTkFrame(cadre_ctrl, fg_color="transparent")
        cadre_infos_graphe.pack(side="left", padx=15)

        self.label_resultat_dijkstra = ctk.CTkLabel(cadre_infos_graphe, text="", font=("Arial", 14, "bold"), text_color="#2ecc71")
        self.label_resultat_dijkstra.pack()

        ctk.CTkLabel(cadre_infos_graphe, text="Complexité Dijkstra : O(S²)", font=("Arial", 11, "italic"), text_color="#aaaaaa").pack()

        cadre_legende = ctk.CTkFrame(self.tab_graphe, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        self.creer_pastille_legende(cadre_legende, "#1f6aa5", "Non visité")
        self.creer_pastille_legende(cadre_legende, "#f1c40f", "Ville active")
        self.creer_pastille_legende(cadre_legende, "#9b59b6", "Analyse")
        self.creer_pastille_legende(cadre_legende, "#2ecc71", "Chemin")

        cadre_visu = ctk.CTkFrame(self.tab_graphe, fg_color="transparent")
        cadre_visu.pack(fill="both", expand=True, pady=5)

        self.canvas_graphe = ctk.CTkCanvas(cadre_visu, width=650, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_graphe.pack(side="left", padx=(0, 10))

        cadre_trace = ctk.CTkFrame(cadre_visu, width=220)
        cadre_trace.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(cadre_trace, text="MÉMOIRE (TRACE)", font=("Arial", 12, "bold"), text_color="#f1c40f").pack(pady=5)
        self.textbox_trace = ctk.CTkTextbox(cadre_trace, font=("Courier", 13, "bold"), fg_color="#1a1a1a", text_color="#2ecc71")
        self.textbox_trace.pack(fill="both", expand=True, padx=5, pady=5)
        self.textbox_trace.configure(state="disabled")

    def generer_reseau_routier(self):
        self.villes_coords = {
            "Paris": (100, 100),
            "Troyes": (300, 150),
            "Dijon": (500, 250),
            "Lyon": (400, 400),
            "Orléans": (50, 250),
            "Auxerre": (250, 280),
            "Besançon": (600, 200),
        }

        self.graphe_adjacence = {
            "Paris": {"Troyes": 15.0, "Orléans": 12.0, "Auxerre": 18.0},
            "Troyes": {"Paris": 15.0, "Dijon": 10.0, "Besançon": 14.0},
            "Orléans": {"Paris": 12.0, "Auxerre": 10.0, "Lyon": 40.0},
            "Auxerre": {"Paris": 18.0, "Orléans": 10.0, "Dijon": 15.0, "Lyon": 22.0},
            "Dijon": {"Troyes": 10.0, "Auxerre": 15.0, "Besançon": 8.0, "Lyon": 10.8},
            "Besançon": {"Troyes": 14.0, "Dijon": 8.0},
            "Lyon": {"Orléans": 40.0, "Auxerre": 22.0, "Dijon": 10.8},
        }

        self.en_lecture_dijkstra = False
        self.historique_dijkstra = []
        self.index_etape_graphe = 0
        self.depart_actuel = "Paris"
        self.arrivee_actuelle = "Lyon"

        distances_init = {v: math.inf for v in self.graphe_adjacence}
        distances_init["Paris"] = 0
        self.dessiner_graphe(distances_init, {}, [], None, None, "init")
        self.mettre_a_jour_trace(distances_init, {}, [], None)

    def preparer_dijkstra(self):
        self.depart_actuel = self.var_depart.get()
        self.arrivee_actuelle = self.var_arrivee.get()

        generateur = graphes.dijkstra_visuel(self.graphe_adjacence, self.depart_actuel, self.arrivee_actuelle)
        self.historique_dijkstra = []
        for dist, pred, vis, noeud, vois, action in generateur:
            self.historique_dijkstra.append((dict(dist), dict(pred), list(vis), noeud, vois, action))

        self.index_etape_graphe = 0
        for btn in [self.btn_prec_g, self.btn_pause_g, self.btn_suiv_g]:
            btn.configure(state="normal")
        self.label_resultat_dijkstra.configure(text="")

        self.afficher_etape_graphe(0)
        self.basculer_pause_dijkstra()

    def basculer_pause_dijkstra(self):
        self.en_lecture_dijkstra = not self.en_lecture_dijkstra
        if self.en_lecture_dijkstra:
            self.btn_pause_g.configure(text="Pause")
            self.lire_historique_dijkstra()
        else:
            self.btn_pause_g.configure(text="Lecture")

    def lire_historique_dijkstra(self):
        if not self.en_lecture_dijkstra:
            return
        if self.index_etape_graphe < len(self.historique_dijkstra):
            self.afficher_etape_graphe(self.index_etape_graphe)
            self.index_etape_graphe += 1
            self.after(int(self.vitesse_var.get()) * 3, self.lire_historique_dijkstra)
        else:
            self.en_lecture_dijkstra = False
            self.btn_pause_g.configure(text="Terminé", state="disabled")

            pred = self.historique_dijkstra[-1][1]
            chemin = []
            actuel = self.arrivee_actuelle

            if self.historique_dijkstra[-1][0][self.arrivee_actuelle] == math.inf:
                self.label_resultat_dijkstra.configure(text="Aucun chemin !", text_color="#e74c3c")
                return

            while actuel:
                chemin.insert(0, actuel)
                if actuel == self.depart_actuel:
                    break
                actuel = pred.get(actuel)

            cout_total = self.historique_dijkstra[-1][0][self.arrivee_actuelle]
            texte_chemin = " -> ".join([c[0] for c in chemin])
            self.label_resultat_dijkstra.configure(text=f"Chemin : {texte_chemin} ({cout_total:.1f}€)", text_color="#2ecc71")

    def etape_precedente_dijkstra(self):
        self.en_lecture_dijkstra = False
        self.btn_pause_g.configure(text="Lecture")
        if self.index_etape_graphe > 0:
            self.index_etape_graphe -= 1
            self.afficher_etape_graphe(self.index_etape_graphe)

    def etape_suivante_dijkstra(self):
        self.en_lecture_dijkstra = False
        self.btn_pause_g.configure(text="Lecture")
        if self.index_etape_graphe < len(self.historique_dijkstra) - 1:
            self.index_etape_graphe += 1
            self.afficher_etape_graphe(self.index_etape_graphe)

    def afficher_etape_graphe(self, index):
        dist, pred, vis, noeud, vois, action = self.historique_dijkstra[index]
        self.dessiner_graphe(dist, pred, vis, noeud, vois, action)
        self.mettre_a_jour_trace(dist, pred, vis, noeud)

    def mettre_a_jour_trace(self, distances, predecesseurs, visites, noeud_actuel):
        texte = "VILLE  | DIST | PRED\n"
        texte += "-" * 20 + "\n"

        for ville in self.villes:
            d = distances.get(ville, math.inf)
            d_str = "∞" if d == math.inf else f"{d:4.1f}"

            p = predecesseurs.get(ville)
            p_str = p[0] if p else "-"

            etat = " "
            if ville in visites:
                etat = "✓"
            elif ville == noeud_actuel:
                etat = ">"

            texte += f"{etat}{ville[:5]:<5} | {d_str:>4} |  {p_str}\n"

        self.textbox_trace.configure(state="normal")
        self.textbox_trace.delete("1.0", "end")
        self.textbox_trace.insert("1.0", texte)
        self.textbox_trace.configure(state="disabled")

    def dessiner_graphe(self, distances, predecesseurs, visites, noeud_actuel, voisin_actuel, action):
        self.canvas_graphe.delete("all")

        chemin_final = []
        if action == "termine":
            actuel = self.arrivee_actuelle
            while actuel:
                chemin_final.append(actuel)
                if actuel == self.depart_actuel:
                    break
                actuel = predecesseurs.get(actuel)

        # Tracés des arêtes
        for ville1, voisins in self.graphe_adjacence.items():
            x1, y1 = self.villes_coords[ville1]
            for ville2, poids in voisins.items():
                x2, y2 = self.villes_coords[ville2]
                if ville1 > ville2:
                    continue

                couleur_ligne = "#555555"
                epaisseur = 2

                if action == "analyse_route" and (
                    (ville1 == noeud_actuel and ville2 == voisin_actuel)
                    or (ville2 == noeud_actuel and ville1 == voisin_actuel)
                ):
                    couleur_ligne = "#9b59b6"
                    epaisseur = 4
                elif action == "termine" and (ville1 in chemin_final and ville2 in chemin_final):
                    idx1, idx2 = chemin_final.index(ville1), chemin_final.index(ville2)
                    if abs(idx1 - idx2) == 1:
                        couleur_ligne = "#2ecc71"
                        epaisseur = 4

                self.canvas_graphe.create_line(x1, y1, x2, y2, fill=couleur_ligne, width=epaisseur)
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                self.canvas_graphe.create_rectangle(mx - 12, my - 8, mx + 12, my + 8, fill="#2b2b2b", outline="")
                self.canvas_graphe.create_text(mx, my, text=str(poids), fill="#aaaaaa", font=("Arial", 9))

        # Tracés des sommets
        for ville, (x, y) in self.villes_coords.items():
            couleur_bulle = "#1f6aa5"

            if ville in visites:
                couleur_bulle = "#34495e"
            if ville == noeud_actuel:
                couleur_bulle = "#f1c40f"
            if ville == voisin_actuel and action == "analyse_route":
                couleur_bulle = "#9b59b6"
            if action == "termine" and ville in chemin_final:
                couleur_bulle = "#2ecc71"

            self.canvas_graphe.create_oval(x - 20, y - 20, x + 20, y + 20, fill=couleur_bulle, outline="white", width=2)
            self.canvas_graphe.create_text(x, y, text=ville[0], fill="white", font=("Arial", 12, "bold"))

            cout = distances.get(ville, math.inf)
            texte_cout = "∞" if cout == math.inf else f"{cout:.1f}"
            self.canvas_graphe.create_rectangle(x - 15, y - 40, x + 15, y - 25, fill="#e74c3c", outline="")
            self.canvas_graphe.create_text(x, y - 32, text=texte_cout, fill="white", font=("Arial", 9, "bold"))
            self.canvas_graphe.create_text(x, y + 30, text=ville, fill="#ffffff", font=("Arial", 10))

    # ==========================================
    # PARTIE 4 : RECHERCHE DICHOTOMIQUE
    # ==========================================
    def creer_interface_recherche(self):
        cadre_ctrl = ctk.CTkFrame(self.tab_recherche)
        cadre_ctrl.pack(pady=10, fill="x")

        ctk.CTkButton(cadre_ctrl, text="Nouveau", width=80, command=self.generer_tableau_trie).pack(side="left", padx=10)

        self.entree_cible = ctk.CTkEntry(cadre_ctrl, width=70, placeholder_text="Cible")
        self.entree_cible.pack(side="left", padx=5)
        self.entree_cible.bind("<Return>", lambda event: self.preparer_recherche())

        ctk.CTkButton(cadre_ctrl, text="Chercher", command=self.preparer_recherche, width=80).pack(side="left", padx=5)

        self.btn_prec_r = ctk.CTkButton(cadre_ctrl, text="<", width=30, command=self.etape_precedente_rech, state="disabled")
        self.btn_prec_r.pack(side="left", padx=15)

        self.btn_pause_r = ctk.CTkButton(cadre_ctrl, text="Lecture", width=60, command=self.basculer_pause_rech, state="disabled")
        self.btn_pause_r.pack(side="left", padx=5)

        self.btn_suiv_r = ctk.CTkButton(cadre_ctrl, text=">", width=30, command=self.etape_suivante_rech, state="disabled")
        self.btn_suiv_r.pack(side="left", padx=5)

        self.label_etapes_rech = ctk.CTkLabel(cadre_ctrl, text="Étapes : 0", font=("Arial", 14, "bold"), text_color="#f1c40f")
        self.label_etapes_rech.pack(side="left", padx=20)

        self.label_resultat_rech = ctk.CTkLabel(cadre_ctrl, text="", font=("Arial", 14, "bold"))
        self.label_resultat_rech.pack(side="left", padx=5)

        cadre_theorie_rech = ctk.CTkFrame(self.tab_recherche, fg_color="transparent")
        cadre_theorie_rech.pack(pady=0, fill="x")
        ctk.CTkLabel(
            cadre_theorie_rech,
            text="Prérequis absolu : Le tableau DOIT être trié ! | Complexité : Temps Θ(log n) | Espace Θ(1)",
            font=("Arial", 13, "italic"),
            text_color="#aaaaaa",
        ).pack()

        cadre_legende = ctk.CTkFrame(self.tab_recherche, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        self.creer_pastille_legende(cadre_legende, "#1f6aa5", "Zone active")
        self.creer_pastille_legende(cadre_legende, "#1a1a1a", "Éliminé")
        self.creer_pastille_legende(cadre_legende, "#9b59b6", "Milieu")
        self.creer_pastille_legende(cadre_legende, "#f1c40f", "Point. Gauche")
        self.creer_pastille_legende(cadre_legende, "#e67e22", "Point. Droit")

        self.canvas_rech = ctk.CTkCanvas(self.tab_recherche, width=self.largeur_canvas, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_rech.pack(pady=10)

    def generer_tableau_trie(self):
        self.en_lecture_rech = False
        self.donnees_rech = sorted([random.randint(20, 350) for _ in range(self.taille_tableau)])
        self.historique_rech = []
        self.index_etape_rech = 0

        self.dessiner_tableau_rech(self.donnees_rech, 0, self.taille_tableau - 1, -1, "init")

        self.btn_pause_r.configure(state="disabled", text="Lecture")
        self.btn_prec_r.configure(state="disabled")
        self.btn_suiv_r.configure(state="disabled")
        self.label_resultat_rech.configure(text="")
        self.label_etapes_rech.configure(text="Étapes : 0")

    def preparer_recherche(self):
        try:
            cible = int(self.entree_cible.get())
        except ValueError:
            return

        generateur = recherches.dichotomie_visuelle(self.donnees_rech, cible)
        self.historique_rech = list(generateur)

        self.index_etape_rech = 0
        for btn in [self.btn_prec_r, self.btn_pause_r, self.btn_suiv_r]:
            btn.configure(state="normal")

        self.basculer_pause_rech()

    def basculer_pause_rech(self):
        self.en_lecture_rech = not self.en_lecture_rech
        if self.en_lecture_rech:
            self.btn_pause_r.configure(text="Pause")
            self.lire_historique_rech()
        else:
            self.btn_pause_r.configure(text="Lecture")

    def lire_historique_rech(self):
        if not self.en_lecture_rech:
            return
        if self.index_etape_rech < len(self.historique_rech):
            self.afficher_etape_rech(self.index_etape_rech)
            self.index_etape_rech += 1
            self.after(int(self.vitesse_var.get()) * 5, self.lire_historique_rech)
        else:
            self.en_lecture_rech = False
            self.btn_pause_r.configure(text="Terminé", state="disabled")

    def etape_precedente_rech(self):
        self.en_lecture_rech = False
        self.btn_pause_r.configure(text="Lecture")
        if self.index_etape_rech > 0:
            self.index_etape_rech -= 1
            self.afficher_etape_rech(self.index_etape_rech)

    def etape_suivante_rech(self):
        self.en_lecture_rech = False
        self.btn_pause_r.configure(text="Lecture")
        if self.index_etape_rech < len(self.historique_rech) - 1:
            self.index_etape_rech += 1
            self.afficher_etape_rech(self.index_etape_rech)

    def afficher_etape_rech(self, index):
        gauche, droite, milieu, action = self.historique_rech[index]
        self.dessiner_tableau_rech(self.donnees_rech, gauche, droite, milieu, action)

        self.label_etapes_rech.configure(text=f"Étapes : {index + 1}")

        if action == "trouve":
            self.label_resultat_rech.configure(text=f"Trouvé à l'index {milieu} !", text_color="#2ecc71")
        elif action == "absent":
            self.label_resultat_rech.configure(text="Cible absente.", text_color="#e74c3c")
        else:
            self.label_resultat_rech.configure(text="Recherche...", text_color="#f1c40f")

    def dessiner_tableau_rech(self, donnees, gauche, droite, milieu, action):
        self.canvas_rech.delete("all")
        l_barre = self.largeur_canvas / len(donnees)
        decalage_y = 25

        for i, v in enumerate(donnees):
            if i < gauche or i > droite:
                couleur = "#1a1a1a"
                texte_coul = "#444444"
                contour = ""
            else:
                couleur = "#1f6aa5"
                texte_coul = "white"
                contour = "#1a1a1a"

            if i == milieu:
                if action == "trouve":
                    couleur = "#2ecc71"
                elif action == "absent":
                    couleur = "#e74c3c"
                else:
                    couleur = "#9b59b6"
                texte_coul = "white"

            x0, y0 = i * l_barre, self.hauteur_canvas - v - decalage_y
            x1, y1 = (i + 1) * l_barre, self.hauteur_canvas - decalage_y

            self.canvas_rech.create_rectangle(x0, y0, x1, y1, fill=couleur, outline=contour)
            self.canvas_rech.create_text(x0 + (l_barre / 2), y0 - 12, text=str(v), fill=texte_coul, font=("Arial", 9, "bold"))

            if action != "init":
                if i == gauche:
                    self.canvas_rech.create_text(x0 + (l_barre / 2), self.hauteur_canvas - 10, text="▲ G", fill="#f1c40f", font=("Arial", 11, "bold"))
                if i == droite:
                    self.canvas_rech.create_text(x0 + (l_barre / 2), self.hauteur_canvas - 10, text="▲ D", fill="#e67e22", font=("Arial", 11, "bold"))

        self.update_idletasks()

    # ==========================================
    # PARTIE 5 : TAS BINAIRES (HEAPS)
    # ==========================================
    def creer_interface_tas(self):
        cadre_ctrl = ctk.CTkFrame(self.tab_tas)
        cadre_ctrl.pack(pady=10, fill="x")

        ctk.CTkButton(cadre_ctrl, text="Générer Aléatoire", width=120, command=self.generer_donnees_tas).pack(side="left", padx=10)

        self.type_tas_var = ctk.StringVar(value="Max")
        ctk.CTkOptionMenu(cadre_ctrl, values=["Max", "Min"], variable=self.type_tas_var, width=70).pack(side="left", padx=5)

        ctk.CTkButton(cadre_ctrl, text="1. Build-Heap (Construire)", command=self.preparer_construction_tas, width=150).pack(side="left", padx=5)

        self.btn_extraire_tas = ctk.CTkButton(cadre_ctrl, text="2. Extraire Racine", command=self.preparer_extraction_tas, width=120, state="disabled")
        self.btn_extraire_tas.pack(side="left", padx=5)

        self.btn_pause_t = ctk.CTkButton(cadre_ctrl, text="Lecture", width=60, command=self.basculer_pause_tas, state="disabled")
        self.btn_pause_t.pack(side="left", padx=15)

        self.label_action_tas = ctk.CTkLabel(cadre_ctrl, text="", font=("Arial", 14, "bold"), text_color="#f1c40f")
        self.label_action_tas.pack(side="left", padx=20)

        cadre_legende = ctk.CTkFrame(self.tab_tas, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        self.creer_pastille_legende(cadre_legende, "#1f6aa5", "Attente")
        self.creer_pastille_legende(cadre_legende, "#9b59b6", "Analyse / Compare")
        self.creer_pastille_legende(cadre_legende, "#e74c3c", "Échange (Tamisage)")
        self.creer_pastille_legende(cadre_legende, "#2ecc71", "À sa place")

        cadre_theorie_tas = ctk.CTkFrame(self.tab_tas, fg_color="transparent")
        cadre_theorie_tas.pack(pady=(0, 5), fill="x")
        ctk.CTkLabel(
            cadre_theorie_tas,
            text="Complexité : Build-Heap Θ(n) | Extraction Racine Θ(log n)",
            font=("Arial", 13, "italic"),
            text_color="#aaaaaa",
        ).pack()

        self.canvas_tas = ctk.CTkCanvas(self.tab_tas, width=self.largeur_canvas, height=self.hauteur_canvas, bg="#2b2b2b", highlightthickness=0)
        self.canvas_tas.pack(pady=10)

    def generer_donnees_tas(self):
        self.en_lecture_tas = False
        self.donnees_tas = [random.randint(10, 99) for _ in range(15)]
        self.historique_tas = []
        self.index_etape_tas = 0

        self.btn_pause_t.configure(state="disabled", text="Lecture")
        self.btn_extraire_tas.configure(state="disabled")
        self.label_action_tas.configure(text="Tableau brut O(1)")

        self.dessiner_tas(self.donnees_tas, -1, -1, "init")

    def preparer_construction_tas(self):
        donnees_copie = list(self.donnees_tas)
        type_tas = self.type_tas_var.get()
        generateur = tas.construire_tas_visuel(donnees_copie, type_tas)
        self.lancer_magnetoscope_tas(generateur, f"Build-Heap (Tas-{type_tas}) : Θ(n)")

    def preparer_extraction_tas(self):
        donnees_copie = list(self.donnees_tas)
        type_tas = self.type_tas_var.get()
        generateur = tas.extraire_racine_visuelle(donnees_copie, type_tas)
        self.lancer_magnetoscope_tas(generateur, "Extraction Racine : Θ(log n)")

    def lancer_magnetoscope_tas(self, generateur, titre):
        self.historique_tas = []

        for donnees_yield in generateur:
            if not isinstance(donnees_yield, (list, tuple)) or len(donnees_yield) < 4:
                continue
            etat = list(donnees_yield[0])
            idx1 = donnees_yield[1]
            idx2 = donnees_yield[2]
            action = donnees_yield[3]
            self.historique_tas.append((etat, idx1, idx2, action))

        self.index_etape_tas = 0
        self.label_action_tas.configure(text=titre)
        self.btn_pause_t.configure(state="normal")
        self.basculer_pause_tas()

    def basculer_pause_tas(self):
        self.en_lecture_tas = not self.en_lecture_tas
        if self.en_lecture_tas:
            self.btn_pause_t.configure(text="Pause")
            self.lire_historique_tas()
        else:
            self.btn_pause_t.configure(text="Lecture")

    def lire_historique_tas(self):
        if not self.en_lecture_tas:
            return
        if self.index_etape_tas < len(self.historique_tas):
            self.afficher_etape_tas(self.index_etape_tas)
            self.index_etape_tas += 1
            self.after(int(self.vitesse_var.get()) * 4, self.lire_historique_tas)
        else:
            self.en_lecture_tas = False
            self.btn_pause_t.configure(text="Terminé", state="disabled")
            self.btn_extraire_tas.configure(state="normal")
            if len(self.historique_tas) > 0:
                self.donnees_tas = list(self.historique_tas[-1][0])

    def afficher_etape_tas(self, index):
        etat, idx1, idx2, action = self.historique_tas[index]
        self.dessiner_tas(etat, idx1, idx2, action)

    def dessiner_tas(self, donnees, idx1, idx2, action):
        self.canvas_tas.delete("all")
        n = len(donnees)
        if n == 0:
            return

        hauteur_arbre = self.hauteur_canvas - 100

        # Représentation tableau (en bas)
        l_case = self.largeur_canvas / max(15, n)
        y_tab = self.hauteur_canvas - 60

        for i, val in enumerate(donnees):
            couleur = "#1f6aa5"
            if action == "extraire" and i == 0:
                couleur = "#e74c3c"
            elif i == idx1:
                couleur = "#e74c3c" if action == "swap" else "#9b59b6"
            elif i == idx2:
                couleur = "#e74c3c" if action == "swap" else "#9b59b6"
            elif action == "valide" and i == idx1:
                couleur = "#2ecc71"

            x0 = i * l_case
            self.canvas_tas.create_rectangle(x0, y_tab, x0 + l_case, y_tab + 40, fill=couleur, outline="#1a1a1a")
            self.canvas_tas.create_text(x0 + l_case / 2, y_tab + 20, text=str(val), fill="white", font=("Arial", 10, "bold"))
            self.canvas_tas.create_text(x0 + l_case / 2, y_tab + 55, text=str(i), fill="#aaaaaa", font=("Arial", 8))

        # Représentation arborescente (en haut)
        coords = {}
        niveaux = math.floor(math.log2(n)) + 1 if n > 0 else 0

        for i in range(n):
            niveau = math.floor(math.log2(i + 1)) if i > 0 else 0
            pos_dans_niveau = i - (2**niveau - 1)
            largeur_niveau = 2**niveau

            x = (self.largeur_canvas / (largeur_niveau + 1)) * (pos_dans_niveau + 1)
            y = 30 + niveau * (hauteur_arbre / niveaux)
            coords[i] = (x, y)

        for i in range(n):
            x, y = coords[i]
            gauche, droit = 2 * i + 1, 2 * i + 2

            if gauche < n:
                xg, yg = coords[gauche]
                c_ligne = "white"
                if (i == idx1 and gauche == idx2) or (i == idx2 and gauche == idx1):
                    c_ligne = "#e74c3c" if action == "swap" else "#9b59b6"
                self.canvas_tas.create_line(x, y, xg, yg, fill=c_ligne, width=2)

            if droit < n:
                xd, yd = coords[droit]
                c_ligne = "white"
                if (i == idx1 and droit == idx2) or (i == idx2 and droit == idx1):
                    c_ligne = "#e74c3c" if action == "swap" else "#9b59b6"
                self.canvas_tas.create_line(x, y, xd, yd, fill=c_ligne, width=2)

        for i, val in enumerate(donnees):
            x, y = coords[i]

            couleur = "#1f6aa5"
            if action == "extraire" and i == 0:
                couleur = "#e74c3c"
            elif i == idx1:
                couleur = "#e74c3c" if action == "swap" else "#9b59b6"
            elif i == idx2:
                couleur = "#e74c3c" if action == "swap" else "#9b59b6"
            elif action == "valide" and i == idx1:
                couleur = "#2ecc71"

            self.canvas_tas.create_oval(x - 15, y - 15, x + 15, y + 15, fill=couleur, outline="white")
            self.canvas_tas.create_text(x, y, text=str(val), fill="white", font=("Arial", 10, "bold"))

        self.update_idletasks()

    # ==========================================
    # PARTIE 6 : TABLES DE HACHAGE
    # ==========================================
    def creer_interface_hachage(self):
        cadre_config = ctk.CTkFrame(self.tab_hachage, fg_color="transparent")
        cadre_config.pack(pady=(10, 5), fill="x")

        ctk.CTkLabel(cadre_config, text="Taille initiale :").pack(side="left", padx=10)
        self.slider_taille_hachage = ctk.CTkSlider(cadre_config, from_=5, to=30, number_of_steps=25, width=120)
        self.slider_taille_hachage.set(15)
        self.slider_taille_hachage.pack(side="left", padx=5)

        ctk.CTkButton(cadre_config, text="Nouvelle Table", width=100, command=self.generer_table_hachage).pack(side="left", padx=15)

        self.switch_rehash = ctk.CTkSwitch(cadre_config, text="Redimensionnement Auto (Seuil 2/3)", onvalue=True, offvalue=False)
        self.switch_rehash.select()
        self.switch_rehash.pack(side="left", padx=20)

        cadre_action = ctk.CTkFrame(self.tab_hachage, fg_color="transparent")
        cadre_action.pack(pady=5, fill="x")

        self.methode_hachage_var = ctk.StringVar(value="Modulo (Nombres)")
        ctk.CTkOptionMenu(
            cadre_action,
            values=["Modulo (Nombres)", "Somme ASCII (Mots)", "Polynôme (Mots)"],
            variable=self.methode_hachage_var,
            width=160,
        ).pack(side="left", padx=10)

        self.entree_hachage = ctk.CTkEntry(cadre_action, width=120, placeholder_text="Donnée")
        self.entree_hachage.pack(side="left", padx=5)
        self.entree_hachage.bind("<Return>", lambda event: self.lancer_insertion_hachage())

        ctk.CTkButton(cadre_action, text="Insérer", command=self.lancer_insertion_hachage, width=80).pack(side="left", padx=5)

        self.label_info_hachage = ctk.CTkLabel(cadre_action, text="", font=("Arial", 14, "bold"), text_color="#f1c40f")
        self.label_info_hachage.pack(side="left", padx=20)

        cadre_legende = ctk.CTkFrame(self.tab_hachage, fg_color="transparent")
        cadre_legende.pack(pady=5, fill="x")
        self.creer_pastille_legende(cadre_legende, "#1a1a1a", "Vide")
        self.creer_pastille_legende(cadre_legende, "#1f6aa5", "Stocké")
        self.creer_pastille_legende(cadre_legende, "#9b59b6", "Cible")
        self.creer_pastille_legende(cadre_legende, "#e74c3c", "Collision")
        self.creer_pastille_legende(cadre_legende, "#2ecc71", "Inséré")
        self.creer_pastille_legende(cadre_legende, "#d35400", "REHASH (Θ(n))")

        self.canvas_hachage = ctk.CTkCanvas(self.tab_hachage, width=self.largeur_canvas, height=200, bg="#2b2b2b", highlightthickness=0)
        self.canvas_hachage.pack(pady=20)

    def generer_table_hachage(self):
        taille = int(self.slider_taille_hachage.get())
        self.table_hachage = [None] * taille
        self.label_info_hachage.configure(text=f"Table vide (Taille = {taille})", text_color="#ffffff")
        self.dessiner_table_hachage(self.table_hachage, -1, "init", -1)

    def lancer_insertion_hachage(self):
        valeur = self.entree_hachage.get().strip()
        if not valeur:
            return
        self.entree_hachage.delete(0, "end")

        methode = self.methode_hachage_var.get()
        n = len(self.table_hachage)
        nb_elements = sum(1 for x in self.table_hachage if x is not None)

        # Redimensionnement dynamique si le facteur de charge atteint 2/3
        if self.switch_rehash.get() and n > 0:
            facteur_charge = (nb_elements + 1) / n
            if facteur_charge >= (2 / 3):
                self.executer_rehashing(n * 2, methode)
                self.update_idletasks()
                n = len(self.table_hachage)

        generateur = hachage.inserer_visuel(self.table_hachage, valeur, methode)
        self.animer_hachage(generateur, valeur)

    def executer_rehashing(self, nouvelle_taille, methode):
        anciens_elements = [x for x in self.table_hachage if x is not None]
        self.table_hachage = [None] * nouvelle_taille

        for val in anciens_elements:
            idx = hachage.hacher(val, nouvelle_taille, methode)
            while self.table_hachage[idx] is not None:
                idx = (idx + 1) % nouvelle_taille
            self.table_hachage[idx] = val

        self.label_info_hachage.configure(
            text=f"REHASHING DÉCLENCHÉ ! Taille doublée : {nouvelle_taille}. Coût : Θ(n)",
            text_color="#d35400",
        )
        self.dessiner_table_hachage(self.table_hachage, -1, "rehash", -1)

    def animer_hachage(self, generateur, valeur_en_cours):
        try:
            table_temp, idx, action, sondages = next(generateur)

            if action == "pleine":
                self.label_info_hachage.configure(text="ERREUR : La table est complètement pleine !", text_color="#e74c3c")
                return
            elif action == "hachage":
                self.label_info_hachage.configure(text=f"Hachage de '{valeur_en_cours}' -> Index théorique : {idx}", text_color="#9b59b6")
            elif action == "collision":
                self.label_info_hachage.configure(text=f"Index {idx} occupé. Collision détectée !", text_color="#e74c3c")
            elif action == "sondage":
                self.label_info_hachage.configure(text=f"Sondage Linéaire (+{sondages}) -> Tentative index {idx}", text_color="#f1c40f")
            elif action == "insere":
                info_sondage = f"(après {sondages} collision(s))" if sondages > 0 else "(Direct, Θ(1))"
                texte_actuel = self.label_info_hachage.cget("text")
                if "REHASHING" in texte_actuel:
                    self.label_info_hachage.configure(
                        text=f"REHASH TERMINÉ. Puis '{valeur_en_cours}' inséré à l'index {idx} {info_sondage}",
                        text_color="#2ecc71",
                    )
                else:
                    self.label_info_hachage.configure(
                        text=f"Succès ! '{valeur_en_cours}' inséré à l'index {idx} {info_sondage}",
                        text_color="#2ecc71",
                    )

            self.dessiner_table_hachage(table_temp, idx, action, sondages)
            self.after(800, self.animer_hachage, generateur, valeur_en_cours)

        except StopIteration:
            pass

    def dessiner_table_hachage(self, table, idx_actif, action, sondages):
        self.canvas_hachage.delete("all")
        n = len(table)
        if n == 0:
            return

        l_case = self.largeur_canvas / max(15, n)
        y = 50

        for i in range(n):
            valeur = table[i]
            x0 = i * l_case

            couleur = "#1a1a1a" if valeur is None else "#1f6aa5"
            contour = "#555555"

            if action == "rehash" and valeur is not None:
                couleur = "#d35400"

            if i == idx_actif:
                if action == "hachage":
                    couleur = "#9b59b6"
                elif action == "collision":
                    couleur = "#e74c3c"
                elif action == "sondage":
                    couleur = "#f1c40f"
                elif action == "insere":
                    couleur = "#2ecc71"
                contour = "white"

            self.canvas_hachage.create_rectangle(x0, y, x0 + l_case, y + 60, fill=couleur, outline=contour, width=2 if i == idx_actif else 1)

            texte = "" if valeur is None else str(valeur)
            if len(texte) > 5 and l_case < 35:
                texte = texte[:3] + ".."

            font_size = 10 if l_case > 30 else 7
            self.canvas_hachage.create_text(x0 + l_case / 2, y + 30, text=texte, fill="white", font=("Arial", font_size, "bold"))
            self.canvas_hachage.create_text(x0 + l_case / 2, y + 80, text=str(i), fill="#aaaaaa", font=("Arial", font_size))

        self.update_idletasks()


if __name__ == "__main__":
    app = SimulateurAlgo()
    app.mainloop()

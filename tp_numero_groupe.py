donnees = [
    ("Sara", "Math", 12, "G1"),
    ("Sara", "Info", 14, "G1"),
    ("Ahmed", "Math", 9, "G2"),
    ("Adam", "Chimie", 18, "G1"),
    ("Sara", "Math", 11, "G1"),
    ("Bouchra", "Info", "abc", "G2"),
    ("", "Math", 10, "G1"),
    ("Yassine", "Info", 22, "G2"),
    ("Ahmed", "Info", 13, "G2"),
    ("Adam", "Math", None, "G1"),
    ("Sara", "Chimie", 16, "G1"),
    ("Adam", "Info", 7, "G1"),
    ("Ahmed", "Math", 9, "G2"),
    ("Hana", "Physique", 15, "G3"),
    ("Hana", "Math", 8, "G3"),
]

def valider(enregistrement):
    nom, matiere, note, groupe = enregistrement
    if not nom or not matiere or not groupe:
        return (False, "raison: nom/matiere/groupe vides")
    try:
        n = float(note)
        if not (0 <= n <= 20):
            return (False, "raison: note hors intervalle [0, 20]")
    except (ValueError, TypeError):
        return (False, "raison: note non numerique")
    return (True, "")

valides = []
erreurs = []
doublons_exact = set()

for e in donnees:
    if donnees.count(e) > 1:
        doublons_exact.add(e)
    
    est_valide, raison = valider(e)
    if est_valide:
        valides.append((e[0], e[1], float(e[2]), e[3]))
    else:
        erreurs.append({"ligne": e, "raison": raison})

matieres_distinctes = {e[1] for e in valides}

hierarchie = {}
for nom, matiere, note, groupe in valides:
    if nom not in hierarchie:
        hierarchie[nom] = {}
    if matiere not in hierarchie[nom]:
        hierarchie[nom][matiere] = []
    hierarchie[nom][matiere].append(note)

groupes_pedago = {}
for nom, matiere, note, groupe in valides:
    if groupe not in groupes_pedago:
        groupes_pedago[groupe] = set()
    groupes_pedago[groupe].add(nom)

def somme_recursive(liste):
    if not liste:
        return 0
    return liste[0] + somme_recursive(liste[1:])

def calculer_moyenne(liste):
    if not liste:
        return 0
    return somme_recursive(liste) / len(liste)

stats_etudiants = {}
for etudiant, matieres in hierarchie.items():
    stats_etudiants[etudiant] = {"matieres": {}, "generale": 0}
    toutes_les_notes = []
    for m, notes in matieres.items():
        moy_m = calculer_moyenne(notes)
        stats_etudiants[etudiant]["matieres"][m] = moy_m
        toutes_les_notes.extend(notes)
    stats_etudiants[etudiant]["generale"] = calculer_moyenne(toutes_les_notes)

alertes = {
    "notes_multiples": [],
    "profils_incomplets": [],
    "groupes_faibles": [],
    "ecarts_importants": []
}

SEUIL_GROUPE = 10

for etudiant, matieres in hierarchie.items():
    for m, notes in matieres.items():
        if len(notes) > 1:
            alertes["notes_multiples"].append((etudiant, m))
    
    if len(matieres) < len(matieres_distinctes):
        alertes["profils_incomplets"].append(etudiant)
    
    toutes_notes = [n for m_notes in matieres.values() for n in m_notes]
    if toutes_notes and (max(toutes_notes) - min(toutes_notes) > 10):
        alertes["ecarts_importants"].append(etudiant)

for grp, etudiants in groupes_pedago.items():
    notes_grp = []
    for e in etudiants:
        for m_notes in hierarchie[e].values():
            notes_grp.extend(m_notes)
    if calculer_moyenne(notes_grp) < SEUIL_GROUPE:
        alertes["groupes_faibles"].append(grp)

print("=== RAPPORT D'ANALYSE ===")
print(f"Valides: {len(valides)}")
print(f"Erreurs: {len(erreurs)}")
for err in erreurs:
    print(f" - {err['ligne']}: {err['raison']}")

print("\n--- STATISTIQUES ---")
for nom, stats in stats_etudiants.items():
    print(f"{nom}: Moyenne Generale = {stats['generale']:.2f}")

print("\n--- ALERTES ---")
for type_alerte, liste in alertes.items():
    if liste:
        print(f"{type_alerte}: {liste}")
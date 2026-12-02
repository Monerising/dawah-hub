"""Ajoute un terme dans glossaire.xlsx (la source du glossaire), avec le statut « À vérifier ».
Usage : python3 outils/glossaire.py "Terme" "arabe ou vide" "Définition" "Provenance" "id1,id2" ["Auteur"]
Provenance : Documents, Ajout équipe, Ajout IA ou Documents + ajout (« Apport équipe » reste accepté).
Pour « Ajout équipe », l'auteur est obligatoire (un membre de meta.equipe dans carte.json). Un terme déjà présent n'est pas modifié."""
import sys, json, pathlib, openpyxl
RACINE = pathlib.Path(__file__).resolve().parent.parent
F = RACINE / "glossaire.xlsx"
PROVS = {"Documents", "Ajout équipe", "Apport équipe", "Ajout IA", "Documents + ajout"}
LISTE = '"Documents,Ajout équipe,Ajout IA,Documents + ajout"'

def equipe():
    return json.loads((RACINE / "carte.json").read_text(encoding="utf-8"))["meta"].get("equipe", [])

def ajouter_terme(terme, arabe, definition, provenance, noeuds, auteur=""):
    terme, auteur = terme.strip(), (auteur or "").strip()
    if provenance == "Apport équipe":
        provenance = "Ajout équipe"
    if provenance not in PROVS:
        raise ValueError(f"Provenance inconnue : {provenance}")
    if provenance == "Ajout équipe" and auteur not in equipe():
        raise ValueError(f"Auteur requis parmi : {', '.join(equipe())}")
    wb = openpyxl.load_workbook(F)
    ws = wb["Glossaire"]
    if ws.cell(1, 7).value != "Auteur":
        ws.cell(1, 7, "Auteur")
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r and r[0] and str(r[0]).strip().lower() == terme.lower():
            raise ValueError(f"DOUBLON : « {terme} » existe déjà dans le glossaire, non modifié.")
    ws.append([terme, (arabe or "").strip() or None, definition.strip(), provenance,
               (noeuds or "").strip() or None, "À vérifier", auteur or None])
    for dv in ws.data_validations.dataValidation:
        if "Ajout IA" in (dv.formula1 or ""):
            dv.formula1 = LISTE
    wb.save(F)

if __name__ == "__main__":
    if len(sys.argv) not in (6, 7):
        sys.exit(__doc__)
    try:
        ajouter_terme(*sys.argv[1:])
        print(f"Terme ajouté : {sys.argv[1]}")
    except ValueError as e:
        sys.exit(str(e))

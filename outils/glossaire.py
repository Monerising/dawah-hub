"""Ajoute un terme dans glossaire.xlsx (la source du glossaire), avec le statut « À vérifier ».
Usage : python3 outils/glossaire.py "Terme" "arabe ou vide" "Définition" "Provenance" "id1,id2"
Provenance : Documents, Ajout IA, Documents + ajout ou Apport équipe. Un terme déjà présent n'est pas modifié."""
import sys, pathlib, openpyxl
PROVS = {"Documents", "Ajout IA", "Documents + ajout", "Apport équipe"}
F = pathlib.Path(__file__).resolve().parent.parent / "glossaire.xlsx"

def ajouter_terme(terme, arabe, definition, provenance, noeuds):
    terme = terme.strip()
    if provenance not in PROVS:
        raise ValueError(f"Provenance inconnue : {provenance}")
    wb = openpyxl.load_workbook(F)
    ws = wb["Glossaire"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r and r[0] and str(r[0]).strip().lower() == terme.lower():
            raise ValueError(f"DOUBLON : « {terme} » existe déjà dans le glossaire, non modifié.")
    ws.append([terme, (arabe or "").strip() or None, definition.strip(), provenance, (noeuds or "").strip() or None, "À vérifier"])
    for dv in ws.data_validations.dataValidation:
        if "Ajout IA" in (dv.formula1 or ""):
            dv.formula1 = '"Documents,Ajout IA,Documents + ajout,Apport équipe"'
    wb.save(F)

if __name__ == "__main__":
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    try:
        ajouter_terme(*sys.argv[1:])
        print(f"Terme ajouté : {sys.argv[1]}")
    except ValueError as e:
        sys.exit(str(e))

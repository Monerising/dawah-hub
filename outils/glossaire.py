"""Ajoute ou met à jour un terme dans glossaire.xlsx (la source du glossaire).
Usage : python3 outils/glossaire.py "Terme" "arabe ou vide" "Définition" "Provenance" "id1,id2"
Provenance : Documents, Ajout IA, Documents + ajout ou Apport équipe. Le statut est toujours « À vérifier ».
Si le terme existe déjà, la commande s'arrête sans rien changer : il faut alors le signaler comme doublon."""
import sys, pathlib, openpyxl
if len(sys.argv) != 6:
    sys.exit(__doc__)
terme, arabe, definition, provenance, noeuds = (a.strip() for a in sys.argv[1:])
if provenance not in {"Documents", "Ajout IA", "Documents + ajout", "Apport équipe"}:
    sys.exit(f"Provenance inconnue : {provenance}")
f = pathlib.Path(__file__).resolve().parent.parent / "glossaire.xlsx"
wb = openpyxl.load_workbook(f)
ws = wb["Glossaire"]
for r in ws.iter_rows(min_row=2, values_only=True):
    if r and r[0] and str(r[0]).strip().lower() == terme.lower():
        sys.exit(f"DOUBLON : « {terme} » existe déjà dans le glossaire. Rien n'a été modifié.")
ws.append([terme, arabe or None, definition, provenance, noeuds or None, "À vérifier"])
for dv in ws.data_validations.dataValidation:
    if "Ajout IA" in (dv.formula1 or ""):
        dv.formula1 = '"Documents,Ajout IA,Documents + ajout,Apport équipe"'
wb.save(f)
print(f"Terme ajouté : {terme}")

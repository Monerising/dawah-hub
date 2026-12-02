"""Applique .trouvaille/ajout.json à carte.json et au glossaire, puis reconstruit index.html.
Usage : python3 outils/ajout.py
Format de ajout.json (toutes les clés sont facultatives) :
{
  "noeuds":    [ {id, parent, etape, type, titre, resume, points?, analogies?, refs?, profils?, liens?, sources?, vigilance?, a_verifier} ],
  "completer": [ {id, texte, vigilance?, a_verifier?} ],   # apport du membre sur un élément existant (champ « apports »)
  "profils":   [ {id, titre, description, parcours: [ {noeud, conseil} ]} ],
  "parcours":  [ {profil, noeud, conseil} ],                                                     # ajoute une étape à un profil existant
  "sources":   [ {id, titre, role} ],
  "termes":    [ {terme, arabe?, definition, noeuds: [ids]} ]
}
La provenance « apport » et la contribution {auteur (Samir, Jallal Din ou Abd-Aldjalil, lu dans le formulaire), date, issue} sont ajoutées automatiquement."""
import json, pathlib, re, subprocess, sys
d = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(d / "outils"))
from glossaire import ajouter_terme

issue = json.loads((d / ".trouvaille" / "issue.json").read_text(encoding="utf-8"))
ajout = json.loads((d / ".trouvaille" / "ajout.json").read_text(encoding="utf-8"))
carte_f = d / "carte.json"
carte = json.loads(carte_f.read_text(encoding="utf-8"))
# Le formulaire produit « ### Auteur » suivi du nom choisi dans la liste déroulante.
corps = issue.get("body") or ""
m = re.search(r"^###\s*Auteur\s*\n+\s*(.+?)\s*$", corps, re.M)
auteur = m.group(1).strip() if m else ""
EQUIPE = carte["meta"].get("equipe", ["Samir", "Jallal Din", "Abd-Aldjalil"])
if auteur not in EQUIPE:
    sys.exit(f"Auteur absent ou inconnu dans la trouvaille : « {auteur} ». Attendu : {', '.join(EQUIPE)}. Rien n'a été modifié.")
contrib = {"auteur": auteur, "date": issue["createdAt"][:10], "issue": issue["number"]}
noeuds = {n["id"]: n for n in carte["noeuds"]}
profils = {p["id"]: p for p in carte["profils"]}
erreurs, notes = [], []

for n in ajout.get("noeuds", []):
    if n["id"] in noeuds:
        erreurs.append(f"id déjà utilisé : {n['id']} (utiliser « completer » ou un autre id)"); continue
    if not n.get("a_verifier"):
        erreurs.append(f"{n['id']} : « a_verifier » doit contenir au moins une entrée"); continue
    titre = n["titre"].strip().lower()
    for m in carte["noeuds"]:
        if m["titre"].strip().lower() == titre:
            notes.append(f"titre identique à {m['id']} : doublon probable")
    n.setdefault("sources", []); n["provenance"] = "apport"; n["contribution"] = contrib
    carte["noeuds"].append(n); noeuds[n["id"]] = n
for c in ajout.get("completer", []):
    n = noeuds.get(c["id"])
    if not n:
        erreurs.append(f"completer : id inconnu {c['id']}"); continue
    if c.get("texte", "").strip():  # l'apport du membre reste à part, crédité à son nom
        n.setdefault("apports", []).append({**contrib, "texte": c["texte"].strip()})
    for k in ("vigilance", "a_verifier"):  # remarques de l'assistant (contradiction, référence à vérifier)
        n.setdefault(k, [])
        n[k] += [x for x in c.get(k, []) if x not in n[k]]
    notes.append(f"{c['id']} complété par {auteur} (à signaler dans le rapport)")
for p in ajout.get("profils", []):
    if p["id"] in profils:
        erreurs.append(f"profil déjà existant : {p['id']}"); continue
    p["provenance"] = "apport"; p["contribution"] = contrib
    carte["profils"].append(p); profils[p["id"]] = p
for s in ajout.get("parcours", []):
    p = profils.get(s["profil"])
    if not p:
        erreurs.append(f"parcours : profil inconnu {s['profil']}"); continue
    p["parcours"].append({"noeud": s["noeud"], "conseil": s["conseil"]})
for s in ajout.get("sources", []):
    if any(x["id"] == s["id"] for x in carte["sources"]):
        erreurs.append(f"source déjà existante : {s['id']}"); continue
    carte["sources"].append(s)

if erreurs:
    sys.exit("RIEN N'A ÉTÉ MODIFIÉ. Erreurs :\n- " + "\n- ".join(erreurs))
gloss_f = d / "glossaire.xlsx"
sauvegarde = (carte_f.read_bytes(), gloss_f.read_bytes())
carte_f.write_text(json.dumps(carte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for t in ajout.get("termes", []):
    try:
        ajouter_terme(t["terme"], t.get("arabe", ""), t["definition"], "Ajout équipe", ",".join(t.get("noeuds", [])), auteur)
        notes.append(f"terme ajouté : {t['terme']}")
    except ValueError as e:
        notes.append(str(e))
r = subprocess.run([sys.executable, str(d / "build.py")], capture_output=True, text=True)
if r.returncode:
    carte_f.write_bytes(sauvegarde[0]); gloss_f.write_bytes(sauvegarde[1])
    sys.exit("build.py a échoué, modifications annulées :\n" + r.stderr[-1500:])
print(r.stdout.strip())
print("\n".join(notes) or "Aucune remarque.")

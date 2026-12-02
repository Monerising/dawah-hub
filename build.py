"""Assemble index.html à partir de template.html + carte.json + glossaire.json.
Usage : python3 build.py  (depuis le dossier carte-gorap). Le fichier produit est autonome (GitHub Pages ou artefact)."""
import json, pathlib
d = pathlib.Path(__file__).parent
carte = json.loads((d / "carte.json").read_text(encoding="utf-8"))
# Le glossaire se modifie dans glossaire.xlsx ; glossaire.json et glossaire.csv en sont régénérés.
PV = {"Documents": "doc", "Ajout équipe": "apport", "Apport équipe": "apport", "Ajout IA": "ajout", "Documents + ajout": "mixte"}
gloss = []
if (d / "glossaire.xlsx").exists():
    import openpyxl, csv
    ws = openpyxl.load_workbook(d / "glossaire.xlsx")["Glossaire"]
    rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]]
    for r in rows:
        t = {"terme": str(r[0]).strip(), "definition": str(r[2] or "").strip(), "provenance": PV.get(r[3], "ajout"),
             "noeuds": [x.strip() for x in str(r[4] or "").split(",") if x.strip()], "statut": r[5] or "À vérifier"}
        if r[1]: t["arabe"] = str(r[1]).strip()
        if len(r) > 6 and r[6]: t["auteur"] = str(r[6]).strip()
        gloss.append(t)
    (d / "glossaire.json").write_text(json.dumps(gloss, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(d / "glossaire.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";"); w.writerow([c.value for c in ws[1]]); [w.writerow(r) for r in rows]
else:
    gloss = json.loads((d / "glossaire.json").read_text(encoding="utf-8"))
ids = {n["id"] for n in carte["noeuds"]}
for n in carte["noeuds"]:
    assert n["parent"] is None or n["parent"] in ids, f"parent inconnu : {n['id']}"
    for l in n.get("liens", []): assert l in ids, f"lien inconnu {l} dans {n['id']}"
PROVS = set(carte["meta"]["provenance"])
for n in carte["noeuds"] + carte["profils"]:
    assert n.get("provenance") in PROVS, f"provenance inconnue dans {n['id']} : {n.get('provenance')}"
assert len(ids) == len(carte["noeuds"]), "identifiant en double dans carte.json"
EQUIPE = set(carte["meta"].get("equipe", []))
def auteur_ok(a, ou):
    assert a in EQUIPE, f"auteur inconnu dans {ou} : {a!r} (attendu : {', '.join(sorted(EQUIPE))})"
for n in carte["noeuds"] + carte["profils"]:
    if n.get("provenance") == "apport":
        assert n.get("contribution", {}).get("auteur"), f"ajout équipe sans auteur : {n['id']}"
        auteur_ok(n["contribution"]["auteur"], n["id"])
    for a in n.get("apports", []):
        auteur_ok(a.get("auteur"), n["id"]); assert a.get("texte"), f"apport vide dans {n['id']}"
for p in carte["profils"]:
    for s in p["parcours"]: assert s["noeud"] in ids, f"parcours {p['id']} : {s['noeud']}"
for t in gloss:
    if t["provenance"] == "apport": auteur_ok(t.get("auteur"), "glossaire : " + t["terme"])
    for x in t["noeuds"]: assert x in ids, f"glossaire {t['terme']} : {x}"
dump = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
html = (d / "template.html").read_text(encoding="utf-8")
html = html.replace("/*__CARTE__*/null", dump(carte)).replace("/*__GLOSSAIRE__*/null", dump(gloss))
(d / "index.html").write_text(html, encoding="utf-8")
print(f"index.html : {len(carte['noeuds'])} éléments, {len(gloss)} termes")

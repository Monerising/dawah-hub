"""Écrit .trouvaille/index.md : un résumé compact de la carte et du glossaire (quelques milliers de tokens
au lieu de ~25 000 pour carte.json), pour que l'assistant n'ait pas à lire tout le fichier."""
import json, pathlib
d = pathlib.Path(__file__).resolve().parent.parent
carte = json.loads((d / "carte.json").read_text(encoding="utf-8"))
gloss = json.loads((d / "glossaire.json").read_text(encoding="utf-8"))
L = ["# Index de la carte", "", "## Étapes"]
L += [f"- {e['id']} : {e['titre']}" for e in carte["etapes"]]
L += ["", "## Éléments (id | parent | étape | type | titre | références)"]
L += [f"- {n['id']} | {n['parent']} | {n['etape']} | {n['type']} | {n['titre']} | {'; '.join(n.get('refs', []))}" for n in carte["noeuds"]]
L += ["", "## Profils (id : titre → étapes du parcours)"]
L += [f"- {p['id']} : {p['titre']} → {', '.join(s['noeud'] for s in p['parcours'])}" for p in carte["profils"]]
L += ["", "## Sources (id : titre)"]
L += [f"- {s['id']} : {s['titre']}" for s in carte["sources"]]
L += ["", "## Termes du glossaire"]
L += ["- " + " ; ".join(t["terme"] for t in gloss)]
out = d / ".trouvaille" / "index.md"
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"{out} : {len(L)} lignes")

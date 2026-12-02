# Da'wah Squad Hub : carte GORAP

Carte mentale interactive de la méthode GORAP (Dieu, Unicité, Révélation, Prophétie) : arguments, objections, sources, profils d'interlocuteurs, parcours de conversation et glossaire.

**Statut : brouillon.** Aucun contenu n'est encore validé par un relecteur. Les références sont à confirmer avant tout usage en formation.

## Fichiers

| Fichier | Rôle |
|---|---|
| `carte.json` | Données de la carte : étapes, sources, éléments, profils, vérifications |
| `glossaire.xlsx` | Glossaire, à modifier ici (Excel / LibreOffice) |
| `glossaire.csv`, `glossaire.json` | Copies régénérées automatiquement à partir du tableur |
| `template.html` | Mise en page de la carte |
| `build.py` | Vérifie les données et produit `index.html` |
| `index.html` | Page publiée sur GitHub Pages (ne pas modifier à la main) |

## Mettre à jour

```bash
pip install openpyxl
python3 build.py
```

Puis committer `index.html` avec les fichiers modifiés. Les supports de formation sources (PDF iERA) ne sont pas publiés dans ce dépôt.

## Proposer une trouvaille

Le bouton **« + Proposer une trouvaille »** de la carte ouvre un formulaire GitHub (compte GitHub nécessaire). Ensuite :

1. Si l'auteur est membre de l'équipe (propriétaire ou collaborateur du dépôt), l'action `Intégrer une trouvaille` se lance seule. Pour une trouvaille envoyée par quelqu'un d'extérieur, un membre de l'équipe ajoute l'étiquette `a-traiter` pour la lancer (cela évite le spam et les frais inutiles).
2. Claude (modèle Sonnet, environ 0,10 à 0,20 $ par trouvaille) suit les consignes de `.github/consignes-trouvaille.md` : à partir d'un index compact de la carte (`outils/index.py`), il écrit ses ajouts que `outils/ajout.py` applique et vérifie. Il range la trouvaille dans `carte.json` et le glossaire (provenance « Apport équipe »), la relie à l'existant, signale doublons et contradictions.
3. Une proposition de modification (PR) est ouverte avec son rapport. **Rien n'est publié avant qu'un membre de l'équipe l'ait relue et fusionnée.**

Réglages nécessaires (une seule fois) :

- *Settings > Secrets and variables > Actions* : secret `ANTHROPIC_API_KEY` (clé API Anthropic).
- Facultatif : *Settings > Actions > General > Workflow permissions*, cocher « Allow GitHub Actions to create and approve pull requests » (si la case est grisée, c'est un réglage de l'organisation Monerising). Sans ce réglage, l'action pousse quand même la branche et donne dans la trouvaille un lien pour ouvrir la PR en un clic.
- Ajouter les membres de l'équipe comme collaborateurs du dépôt.

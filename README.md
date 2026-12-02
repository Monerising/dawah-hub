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

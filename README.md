# Livrable — Géographie de GitHub 2020–2025

Ce dossier contient les données, le code de préparation, l'exploration et un projet QGIS modifiable. Les fichiers bruts sont inclus : aucun téléchargement n'est nécessaire pour refaire les calculs ou travailler sur la carte.

La figure se termine dans **l'application QGIS**, à partir du projet et du GeoPackage fournis. Il n'y a pas de script de construction ou d'export cartographique. Le détail des clics et des réglages est dans **[QGIS_MANUEL.md](QGIS_MANUEL.md)**.

## Ouvrir et retravailler la figure dans QGIS

1. Garder tout le dossier `qgis_project` ensemble.
2. Ouvrir `qgis_project/github_geography_2020_2025.qgz` dans QGIS.
3. Faire **Projet → Enregistrer sous…** pour créer son fichier de travail.
4. Suivre `QGIS_MANUEL.md` pour vérifier ou reprendre les couches, les styles et la mise en page dans les fenêtres de propriétés.
5. Dans **Projet → Gestionnaire de mises en page**, ouvrir **Figure 1**, puis exporter soi-même en PDF et en PNG depuis l'application.

Le projet, les styles, les étiquettes et la mise en page restent modifiables normalement dans QGIS. Les exports déjà présents dans `qgis_project/figures/` servent de référence visuelle ; ils ne remplacent pas le travail manuel de vérification et d'export.

La figure n'utilise pas Internet. Dans le projet principal, le fond OpenStreetMap est facultatif : sans connexion, activer plutôt **Fond gris uni (alternative hors ligne à OSM)**.

## Refaire la préparation et l'exploration

### Logiciels

- Python 3.11 ou plus récent ;
- les paquets de `requirements.txt` pour l'exploration et le notebook ;
- l'application **QGIS** pour la carte ;
- la police **Fira Sans** pour retrouver la typographie de la figure.

La préparation et l'exploration ont été vérifiées avec Python 3.11.15, pandas 3.1.0 et matplotlib 3.11.2. Le projet cartographique a été vérifié avec QGIS 4.2.3. QGIS ne s'installe pas avec le `requirements.txt` fourni.

Installation des dépendances Python dans un environnement local :

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Sous Windows, utiliser `.venv\Scripts\python` à la place de `.venv/bin/python`.

### Tout refaire pour les données

```bash
.venv/bin/python run_all.py
```

Le programme exécute uniquement la préparation puis l'exploration. Il ne lance pas QGIS et ne modifie pas le projet cartographique. Les chemins sont calculés depuis l'emplacement du fichier : la commande fonctionne aussi depuis un autre répertoire courant.

### Lancer les deux étapes séparément

```bash
python scripts/prepare_data.py
python scripts/explore.py
```

### Refaire les figures du rapport

Ouvrir `notebooks/eda_rapport.ipynb` dans JupyterLab ou VS Code et exécuter les cellules dans l'ordre. Pour le relancer directement depuis ce dossier :

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/eda_rapport.ipynb
```

Le notebook recalcule les tableaux depuis les CSV préparés, puis enregistre les figures 2 à 4 en PDF et PNG dans `outputs/report_figures`. Il ne modifie ni le projet QGIS ni sa mise en page.

## Ce qui se trouve où

```text
liverable/
├── run_all.py                 # préparation + exploration
├── requirements.txt           # pandas, matplotlib et exécution du notebook
├── QGIS_MANUEL.md             # construction de la figure dans l'application
├── scripts/
│   ├── prepare_data.py        # fichiers bruts -> 16 CSV préparés
│   └── explore.py             # résumés, audits et graphique USA
├── notebooks/
│   └── eda_rapport.ipynb      # calculs et figures 2 à 4 du rapport
├── config/
│   └── geography_overrides.csv
├── data/
│   ├── raw/                   # instantané brut complet, avec licences
│   ├── prepared/              # 16 CSV de référence
│   └── metadata/              # manifestes et empreintes des sources
├── qgis_project/              # QGZ, GeoPackage, styles, CSV et exports de référence
└── outputs/                   # préparation et exploration recréées
```

`outputs/prepared` est régénéré depuis `data/raw`. `outputs/exploration` contient les tableaux de contrôle et `usa_developers.png`. Le notebook ajoute `outputs/report_figures`, avec quatre CSV de travail et les figures `fig_regions`, `fig_concentration` et `fig_economies` en PDF et PNG.

Le GeoPackage de `qgis_project` est la source cartographique à ouvrir dans QGIS. Les scripts Python ne le régénèrent pas et n'écrasent jamais le QGZ : les modifications faites dans l'application sont donc conservées.

## Contrôles de reproductibilité

La préparation vérifie les **28 empreintes SHA-256** des fichiers sources avant de commencer. Elle compare ensuite chacun des **16 CSV** produits à `data/prepared`. Une différence inattendue arrête le script. Cela permet de modifier le code sans faire passer silencieusement un autre résultat pour la référence.

Avec les fichiers fournis, les 16 CSV sont identiques octet par octet. Le manifeste `data/metadata/preparation.json` est celui de la préparation d'origine, conservé pour la traçabilité. Ses empreintes de code correspondent à l'ancienne structure en plusieurs modules. Le script simplifié fourni ici produit les mêmes données, mais n'a évidemment pas la même empreinte de code.

## Règles de calcul importantes

- Période : **2020–2025**, trimestres T1 à T4.
- Les jointures géographiques utilisent les codes, jamais les noms de pays.
- Une cellule vide signifie **non publié**, pas zéro.
- Avec pandas, l'option `keep_default_na=False, na_values=[""]` évite de transformer le code `NA` de la Namibie en valeur manquante.
- `developer_accounts`, `repositories` et `organizations` sont des stocks : on prend le **T4**, sans additionner les trimestres.
- Les pushes et les poids de collaboration sont additionnés sur les trimestres publiés, avec le nombre de trimestres conservé.
- Le code GitHub `EU` est l'agrégat UE-27. Il est exclu des totaux, parts et cartes pour éviter le double comptage.
- Les agrégats de la Banque mondiale (`region.id == "NA"`) sont isolés dans `excluded_wb_aggregates.csv`.
- Les correspondances ambiguës ou absentes sont conservées dans les audits, au lieu d'être devinées.
- Pour AU, BR, FR et KZ, la préparation cartographique retient l'entité Natural Earth dont `ADM0_A3` égale exactement l'ISO3 Banque mondiale. Le champ `ne_method` vaut alors `wb_iso3_tiebreak`.
- Les flux sans deux extrémités cartographiables restent dans le CSV mais ne sont pas dessinés.

Le fichier `config/geography_overrides.csv` permet de documenter une correction géographique. Il est volontairement vide dans la version livrée. Après une modification, utiliser `prepare_data.py --allow-changes` si la nouvelle sortie est intentionnelle, puis examiner les différences.

## Exploration

Le contrôle général des tables se fait avec `scripts/explore.py`. Le script lit les CSV dans un ordre déterministe et enregistre :

- le nombre de lignes, colonnes et cellules manquantes par table ;
- le détail des valeurs manquantes par colonne ;
- les statistiques des comptes développeurs ;
- le nombre d'économies reliées à la Banque mondiale par trimestre ;
- les données et le graphique trimestriel pour les États-Unis ;
- un résumé de la couverture et des codes géographiques non appariés.

Le pourcentage `missing_cell_pct` est calculé sur **toutes les cellules** de la table. L'ancien notebook additionnait les proportions de chaque colonne tout en appelant le résultat un pourcentage global ; cette étiquette a été corrigée.

`notebooks/eda_rapport.ipynb` montre ensuite les regroupements utilisés dans le rapport : parts régionales, concentration trimestrielle et annuelle, puis comparaison des comptes et de la collaboration reçue pour les principales économies.

## Contenu cartographique

Le GeoPackage est en WGS 84 (`EPSG:4326`) et le projet utilise **Equal Earth (`EPSG:8857`)**. Il contient notamment :

| Couche | Entités | Utilisation |
|---|---:|---|
| `ne_countries` | 258 | fond Natural Earth |
| `economies_polygons` | 227 | indicateurs annuels par économie |
| `economies_points` | 227 | cercles proportionnels |
| `economies_quarterly_points` | 5 294 | contrôleur temporel |
| `collab_flows_annual` | 25 285 | flux dirigés avec deux extrémités cartographiées |
| `concentration_by_year` | 6 | indicateurs annuels de concentration |
| `globe_outline` | 1 | masque autour du globe |

Le projet propose huit thèmes : comptes pour 1 000 habitants, croissance des comptes, variation de part mondiale, cercles proportionnels, top 100 des flux, flux entrants, partenaires sortants et comptes trimestriels. Activer un seul thème de polygones à la fois.

Figure 1 comprend deux panneaux : variation de la part mondiale des comptes entre T4 2020 et T4 2025, puis les 100 premiers flux de collaboration de 2025. Ceux-ci représentent **60,9 %** du poids mondial. Le premier flux est **Canada → États-Unis**, avec **4,5 %**. Les expressions de filtre, les couleurs et les dimensions sont détaillées dans `QGIS_MANUEL.md`.

## Sources et limites

Instantané : `2026-10-24T232431.842267Z-e6b49e89`.

- **GitHub Innovation Graph**, révision `078fb62ee4395d321bec9f4f06694cca68f6b6cb`, licence CC0 1.0. Les fichiers README, licence et datasheet sont dans le dossier brut GitHub.
- **Natural Earth**, admin-0 1:10m, révision `ca96624a56bd078437bca8184e78163e5039ad19`, version 5.2.0-pre, domaine public.
- **Banque mondiale**, indicateur `SP.POP.TOTL`, années 2020–2025, réponse datée du 2026-10-08. Voir les conditions d'utilisation incluses dans le manifeste.
- Fond OSM facultatif : © OpenStreetMap contributors, ODbL. Ne pas oublier ce crédit si les tuiles sont visibles.

Les comptes développeurs ne sont pas des personnes recensées et incluent les comptes inactifs. Un push n'est pas un commit. Le poids de collaboration combine pushes et pull requests. La localisation est inférée à partir des adresses IP, avec les limites habituelles des VPN et de la mobilité. Les observations non publiées ne doivent pas être interprétées comme des zéros.

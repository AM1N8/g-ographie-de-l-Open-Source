# Figure 1 — travail manuel dans QGIS

Cette notice reprend les réglages de la carte avec les fenêtres normales de QGIS. Elle n'utilise ni console Python, ni script, ni extension supplémentaire.

Le fichier `qgis_project/github_geography_2020_2025.qgz` est un point de départ modifiable. Pour présenter une version réellement retravaillée dans l'application, ouvrir le projet, reprendre les réglages utiles ci-dessous, enregistrer depuis QGIS puis exporter soi-même la mise en page. Ne pas se contenter de copier le PNG fourni.

## 1. Préparer le projet

1. Installer la police **Fira Sans**, puis ouvrir QGIS. La version utilisée pour ce travail est QGIS 4.2.3.
2. Ouvrir `qgis_project/github_geography_2020_2025.qgz`. Garder le QGZ et le GeoPackage dans le même dossier.
3. Vérifier dans **Projet → Propriétés → SCR** que la projection est **Equal Earth — EPSG:8857**.
4. Faire immédiatement **Projet → Enregistrer sous…** et choisir son fichier de travail, par exemple `figure_1_travail.qgz`, dans `qgis_project`.
5. Si le fond OpenStreetMap ne se charge pas, le désactiver. La Figure 1 utilise uniquement les couches locales du GeoPackage.

Les données cartographiques sont dans `github_geography_2020_2025.gpkg`. En WGS 84 (`EPSG:4326`), elles sont reprojetées à la volée dans le projet.

Si l'on préfère repartir d'un projet vide : **Couche → Ajouter une couche → Ajouter une couche vecteur**, sélectionner le GeoPackage, puis ajouter `ne_countries`, `globe_outline`, `economies_polygons` et `collab_flows_annual`. Les autres couches servent aux huit thèmes d'exploration, mais ne sont pas nécessaires à Figure 1.

## 2. Panneau A — variation de la part mondiale

Dans le panneau **Couches**, préparer quatre couches. On peut renommer les couches avec un double clic ; ce nom n'a aucun effet sur les données.

### Océan

- Couche : `globe_outline`.
- **Propriétés → Symbologie → Remplissage simple**.
- Couleur de remplissage : `#eef2f6`.
- Contour : gris `#969696`, largeur `0,15 mm`.

### Pays sans donnée publiée

- Couche : `ne_countries`.
- Remplissage : `#fbfbfa`.
- Contour : `#6e6e6e`, largeur `0,06 mm`.

### Variation de la part des comptes

- Couche : `economies_polygons`.
- Dans **Propriétés → Source → Filtre**, saisir :

  ```text
  "dev_share_chg_pp" IS NOT NULL
  ```

- Dans **Symbologie**, choisir **Gradué**, champ `dev_share_chg_pp`.
- Passer les classes en saisie manuelle et utiliser les cinq classes suivantes :

| Minimum | Maximum | Couleur | Étiquette |
|---:|---:|---|---|
| -100 | -1 | `#b3261e` | baisse de plus de 1 point |
| -1 | -0,1 | `#f19a95` | baisse de 0,1 à 1 point |
| -0,1 | 0,1 | `#dcdbd6` | quasi stable (± 0,1 point) |
| 0,1 | 1 | `#86b6ef` | hausse de 0,1 à 1 point |
| 1 | 100 | `#184f95` | hausse de plus de 1 point |

- Pour chaque symbole, conserver le contour `#6e6e6e` à `0,06 mm`.

### Frontières

- Ajouter une seconde fois `ne_countries`.
- Choisir **Aucun remplissage**.
- Contour : `#6e6e6e`, largeur `0,06 mm`.

Ordre de haut en bas pour ce panneau : **frontières**, **variation de la part**, **pays sans donnée**, **océan**.

## 3. Panneau B — 100 premiers flux de 2025

Réutiliser l'océan et les frontières. Pour le fond des pays, utiliser `ne_countries` avec un remplissage `#dcdbd6` et le même contour fin.

Pour `collab_flows_annual` :

1. Appliquer le filtre :

   ```text
   "year" = 2025 AND "rank_year" <= 100
   ```

2. Dans **Symbologie**, remplacer la ligne simple par une couche de symbole **Flèche**.
3. Choisir une flèche courbe, non répétée, avec une seule tête et le type simple.
4. Couleur principale : `#eb6834`, transparence alpha `175` sur 255. Contour blanc, alpha `200`, largeur `0,08 mm`.
5. Avec le bouton **Valeur définie par une expression**, utiliser pour la largeur de la flèche et sa largeur de départ :

   ```text
   scale_linear("weight", 0, 1900000, 0.12, 2.6)
   ```

6. Pour la longueur de la tête :

   ```text
   scale_linear("weight", 0, 1900000, 0.12, 2.6) * 0.9 + 1.0
   ```

7. Pour l'épaisseur de la tête :

   ```text
   scale_linear("weight", 0, 1900000, 0.12, 2.6) * 0.55 + 0.5
   ```

8. Dans **Ordre de rendu des entités**, trier par `weight`, **décroissant**. Les petits flux restent ainsi visibles au-dessus des grands.

Ordre de haut en bas : **flux**, **frontières**, **fond des pays**, **océan**.

## 4. Mise en page

Ouvrir **Projet → Gestionnaire de mises en page → Figure 1**, ou créer une mise en page portant ce nom avec **Projet → Nouvelle mise en page**.

### Page et cartes

- Format personnalisé : largeur `180 mm`, hauteur `190 mm`.
- Police générale : **Fira Sans**.
- Ajouter une carte avec **Ajouter un objet → Ajouter une carte**.
- Panneau A : position `X = 0`, `Y = 8 mm` ; taille `180 × 76 mm`.
- Panneau B : position `X = 0`, `Y = 97 mm` ; taille `180 × 76 mm`.
- SCR des deux cartes : `EPSG:8857` ; fond blanc, sans cadre.
- Le cadrage géographique de référence va de la longitude `-180` à `180` et de la latitude `-57` à `84`. On peut aussi reprendre les valeurs d'étendue visibles dans les propriétés des deux cartes de la mise en page fournie.
- Pour chaque carte, choisir les couches correspondant à son panneau, puis cocher **Verrouiller les couches** dans les propriétés de l'objet. Cela évite qu'un changement dans le canevas principal modifie accidentellement la figure.

### Textes et légende

Les positions sont indicatives au dixième de millimètre ; les ajuster légèrement si la version de QGIS change la métrique des polices.

- **A** en `(0 ; 0)`, gras, `12 pt`.
- Titre A en `(7 ; 0,9)`, gras, `8,5 pt` :

  > La présence se diffuse : variation de la part mondiale des comptes GitHub, T4 2020 → T4 2025

- Légende A liée à la carte A, autour de `(1 ; 51)`. Titre : **Part mondiale des comptes**. Faire apparaître les cinq classes et la mention **aucune valeur publiée**. Titre `7 pt`, texte `6,5 pt`.
- **B** en `(0 ; 89)`, gras, `12 pt`.
- Titre B en `(7 ; 89,9)`, gras, `8,5 pt` :

  > La collaboration reste polarisée : les 100 premiers flux internationaux de contribution, 2025

- Annotation en `(1,5 ; 156)`, environ `84 × 17 mm`, `6,3 pt` :

  > Flèche : du pays des contributeurs vers celui des propriétaires des dépôts.  
  > Épaisseur proportionnelle au poids (pushes + pull requests).  
  > Ces 100 flux (sur plusieurs milliers) = 60,9 % du poids mondial.  
  > Le plus gros : Canada → États-Unis (4,5 %).

  Placer derrière ce texte un rectangle blanc légèrement transparent, sans contour, puis remettre le texte au premier plan.

- Sources en bas, `(0 ; 179,5)`, `5,6 pt` :

  > Comptes au 4e trimestre ; agrégat « EU » exclu (somme exacte des 27 membres) ; une économie sans valeur n'est pas publiée par GitHub (seuil de 100 comptes), ce n'est pas un zéro. Localisation des comptes inférée par adresse IP.  
  > Sources : GitHub Innovation Graph (CC0), révision épinglée du projet ; Made with Natural Earth (admin-0 1:10m). Projection Equal Earth (EPSG:8857). Figure produite avec QGIS.

## 5. Enregistrer et exporter depuis l'application

1. Vérifier la figure à 100 % : lisibilité des petits pays, sens des flèches, légende et sources.
2. Enregistrer le projet avec **Ctrl+S** ou **Projet → Enregistrer**.
3. Dans la mise en page, utiliser **Mise en page → Exporter au format PDF…**. Conserver la sortie vectorielle et désactiver la simplification des géométries si une ligne horizontale parasite apparaît.
4. Utiliser ensuite **Mise en page → Exporter au format image…**, en `300 ppp`.
5. Choisir les destinations `qgis_project/figures/figure_1_carte.pdf` et `qgis_project/figures/figure_1_carte.png`, ou un autre dossier de sortie personnel.
6. Fermer puis rouvrir le QGZ dans QGIS pour vérifier que toutes les couches et la mise en page sont toujours valides.

Le projet ainsi enregistré reste un document QGIS ordinaire : couches, styles, étiquettes et mise en page peuvent tous être modifiés dans l'interface.

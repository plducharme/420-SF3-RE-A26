# Révision pour l'examen final (partie pratique)

Ces trois exercices couvrent la matière des semaines 1 à 12, sauf les bases de données. Chacun a la taille d'une question d'examen pratique et touche plusieurs notions à la fois. Faites-les **sans regarder les réponses**, en vous limitant à ce que vous aurez le droit de consulter à l'examen.

| Exercice | Durée suggérée | Notions principales |
|---|---|---|
| 1. Calculatrice des gaz parfaits | 45 min | Widgets, QGridLayout, QButtonGroup, menus, QSS, exceptions personnalisées, tests unitaires |
| 2. Carte du ciel | 45 min | Canevas (QPainter + QPixmap), événements de souris et de clavier, signal personnalisé, QColorDialog, QFileDialog |
| 3. Observatoire météo | 60 min | pandas, numpy, matplotlib intégré, QComboBox, exceptions, logging |

### Consignes générales
1. Créez un dossier par exercice dans votre projet PyCharm.
2. Séparez le **modèle** (les calculs, sans PySide6) de la **vue** (l'interface) dans deux fichiers différents lorsque l'énoncé le demande.
3. Nommez vos variables et vos widgets en français et commentez les blocs importants.
4. Les fichiers de données de l'exercice 3 sont dans le dossier `donnees`.

---

# Exercice 1 — Calculatrice des gaz parfaits

La loi des gaz parfaits relie la pression, le volume, la température et la quantité d'un gaz :
>PV = nRT, avec R = 8,314 kPa·L/(mol·K)

Avec ces unités, la pression est en kPa, le volume en L, la température en K et la quantité en mol.

## Partie A — Le modèle (`gaz_parfaits.py`, sans PySide6)
1) Créer une exception personnalisée `ValeurPhysiqueInvalide` qui hérite de `Exception`
2) Créer une fonction `convertir_en_kelvin(valeur: float, unite: str) -> float`
   1) `unite` peut valoir `"K"`, `"°C"` ou `"°F"`
   2) Lever une `ValueError` si l'unité est inconnue
   3) Lever une `ValeurPhysiqueInvalide` si le résultat est inférieur ou égal à 0 K
3) Créer une fonction `convertir_depuis_kelvin(kelvin: float, unite: str) -> float` qui fait l'opération inverse
4) Créer une classe `GazParfait`
   1) Attributs : `pression`, `volume`, `temperature`, `moles` (valeur par défaut `None`)
   2) Méthode `calculer(inconnue: str) -> float`, où `inconnue` est `"pression"`, `"volume"`, `"temperature"` ou `"moles"`
      1) Lever une `ValueError` si `inconnue` n'est pas une de ces quatre valeurs
      2) Lever une `ValeurPhysiqueInvalide` si une des trois **autres** grandeurs est `None` ou n'est pas strictement positive
      3) Calculer l'inconnue, l'assigner à l'attribut correspondant et la retourner

## Partie B — Les tests unitaires (`test_gaz_parfaits.py`)
Avec `unittest`, écrire au moins les tests suivants :
1) 25 °C donne 298,15 K
2) Une conversion °F → K → °F redonne la valeur de départ
3) -300 °C lève `ValeurPhysiqueInvalide`
4) 1 mol à 273,15 K et 101,325 kPa occupe environ 22,41 L (`assertAlmostEqual(..., places=2)`)
5) Un test pour chacune des trois autres inconnues
6) Une grandeur manquante ou négative lève `ValeurPhysiqueInvalide`

>with self.assertRaises(ValeurPhysiqueInvalide):  
>&nbsp;&nbsp;&nbsp;&nbsp;convertir_en_kelvin(-300, "°C")

## Partie C — L'interface (`calculatrice_gaz.py`)
1) Créer une fenêtre `CalculatriceGaz(QMainWindow)` intitulée « Calculatrice des gaz parfaits »
2) Ajouter une grille (`QGridLayout`) de 4 lignes et 3 colonnes :

   | Colonne 0 | Colonne 1 | Colonne 2 |
   |---|---|---|
   | `QRadioButton` « Pression » | `QLineEdit` | `QLabel` « kPa » |
   | `QRadioButton` « Volume » | `QLineEdit` | `QLabel` « L » |
   | `QRadioButton` « Température » | `QLineEdit` | `QComboBox` « K », « °C », « °F » |
   | `QRadioButton` « Quantité de gaz » | `QLineEdit` | `QLabel` « mol » |

   1) Les boutons radio sont dans un même `QButtonGroup`, chacun avec un identifiant (0 à 3)
   2) Le bouton coché indique **l'inconnue** : le champ de cette ligne est vidé et désactivé, les trois autres sont activés  
   **Le signal `idClicked` du `QButtonGroup` envoie l'identifiant du bouton cliqué**
   3) Le volume est l'inconnue par défaut
3) Ajouter un bouton « Calculer ». Appuyer sur Entrée dans un des champs doit aussi lancer le calcul (signal `returnPressed`)
4) Lors du calcul :
   1) Accepter la virgule comme séparateur décimal (`101,3` comme `101.3`)
   2) Si un champ ne contient pas un nombre (`ValueError`), afficher un message en rouge sous le résultat
   3) Si le modèle lève `ValeurPhysiqueInvalide`, afficher le message de l'exception dans un `QMessageBox.warning`
   4) Sinon, afficher le résultat dans un grand `QLabel` (ex. : `V = 22.414 L`) et dans le champ de l'inconnue
   5) Si l'inconnue est la température, l'afficher dans l'unité choisie dans la liste déroulante **et** en kelvins
5) Ajouter un historique des calculs (`QTextEdit` en lecture seule)
6) Ajouter une barre de menus
   1) Fichier → « Effacer l'historique » et « Quitter » (Ctrl+Q)
   2) Aide → « À propos » qui affiche la formule dans un `QMessageBox.about`
7) Ajouter une barre d'état qui indique « Calcul effectué » ou le type d'erreur
8) Styler l'application avec une feuille de style QSS
   1) Le résultat en gros caractères verts (utilisez `setObjectName` et le sélecteur `QLabel#resultat`)
   2) Les champs désactivés avec un fond gris (`QLineEdit:disabled`)

---

# Exercice 2 — Carte du ciel

On veut une application pour dessiner des constellations : chaque clic ajoute une étoile, reliée à la précédente par une ligne.

## Partie A — Le canevas
1) Créer une classe `CanevasCiel(QLabel)` de taille fixe 700 × 450 (`setFixedSize`)
   1) Elle contient un `QPixmap` de la même taille, une liste d'étoiles (des `QPointF`), une taille d'étoile (8 par défaut) et une couleur de lignes
2) Créer une méthode `redessiner()` qui :
   1) remplit le pixmap avec un bleu nuit (`#0b1026`)
   2) relie chaque étoile à la précédente avec un crayon pointillé (`Qt.PenStyle.DashLine`)
   3) dessine chaque étoile comme un disque blanc sans contour, centré sur son point
   4) affiche le pixmap dans le `QLabel`  
   **N'oubliez pas `peintre.end()` avant `setPixmap()`**
3) Redéfinir `mousePressEvent` :
   1) clic gauche : ajouter une étoile à la position de la souris (`event.position()`)
   2) clic droit : retirer l'étoile la plus proche **si** elle est à moins de 15 pixels du clic (`math.hypot`)
4) Ajouter les méthodes `annuler_derniere()`, `effacer()`, `changer_taille(taille: int)` et `changer_couleur(couleur: QColor)`, qui redessinent toutes le canevas

## Partie B — Un signal personnalisé
1) Dans `CanevasCiel`, déclarer un signal `nb_etoiles_change = Signal(int)`
2) L'émettre à la fin de `redessiner()` avec le nombre d'étoiles
3) Dans la fenêtre principale, le connecter à une méthode qui met à jour un `QLabel` « Étoiles : N »

## Partie C — La fenêtre principale
1) Créer `CarteDuCiel(QMainWindow)` contenant le canevas et, en dessous, une rangée de contrôles :
   1) un `QSlider` horizontal de 2 à 20 pour la taille des étoiles
   2) un bouton « Couleur des lignes… » qui ouvre un `QColorDialog`  
   >couleur = QColorDialog.getColor(couleur_actuelle, self, "Couleur des lignes")  
   >if couleur.isValid():  # faux si l'utilisateur a annulé
   3) un bouton « Effacer »
   4) le compteur d'étoiles
2) Redéfinir `keyPressEvent` dans la fenêtre : Ctrl+Z retire la dernière étoile. Les autres touches doivent être passées à `super().keyPressEvent(event)`
3) Menu Fichier :
   1) « Nouveau » (Ctrl+N) efface le ciel
   2) « Enregistrer l'image… » (Ctrl+S) enregistre le pixmap en PNG avec `QFileDialog.getSaveFileName`. Afficher un `QMessageBox` si `save()` retourne `False`
   3) « Quitter » (Ctrl+Q)

## Extras
1) Ajouter 150 petites étoiles de fond (`drawPoint`) à des positions aléatoires générées **une seule fois** avec `numpy.random.default_rng().integers(...)`
2) Enregistrer et ouvrir une constellation en JSON (`{"etoiles": [[x, y], ...]}`). Gérer avec `try`/`except` un fichier illisible ou mal formé

---

# Exercice 3 — Observatoire météo

Le dossier `donnees` contient les observations quotidiennes (fictives) de trois stations pour l'année 2025 :

| Fichier | Contenu |
|---|---|
| `observations_2025.csv` | 1095 observations valides : `date`, `station`, `temperature` (°C), `precipitations` (mm), `humidite` (%) |
| `observations_erreurs.csv` | 60 lignes, dont quelques-unes contiennent des valeurs invalides (`N/D`, `abc`, une date inexistante, une valeur vide) |
| `observations_incompletes.csv` | Il manque la colonne `humidite` |

## Partie A — Le modèle (`observations.py`, sans PySide6)
1) Créer une exception personnalisée `FichierObservationsInvalide`
2) Créer une fonction `charger_observations(chemin: str)` qui retourne un tuple `(DataFrame, nombre_de_lignes_rejetees)`
   1) Si le fichier ne peut pas être lu (`OSError`, `pd.errors.ParserError`, `pd.errors.EmptyDataError`), lever `FichierObservationsInvalide`
   2) Si une colonne requise manque, lever `FichierObservationsInvalide` avec la liste des colonnes manquantes
   3) Convertir les dates et les nombres en remplaçant les valeurs invalides par des valeurs manquantes :
   >df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")  
   >df["temperature"] = pd.to_numeric(df["temperature"], errors="coerce")
   4) Retirer les lignes incomplètes (`dropna`) et compter combien ont été retirées
3) Créer `filtrer_station(df, station)` qui retourne les observations d'une station, triées par date
4) Créer `resume_mensuel(df_station, colonne)` qui retourne une `Series` indexée par mois (1 à 12) : la **somme** pour les précipitations, la **moyenne** pour les autres colonnes  
   **Indice : `df.groupby(df["date"].dt.month)[colonne].agg("mean")`**
5) Créer `statistiques(serie)` qui retourne un dictionnaire avec le minimum, le maximum, la moyenne et l'écart-type, calculés avec **numpy**
6) Tester ces fonctions avec `unittest`. Par exemple, `observations_erreurs.csv` doit donner 4 lignes rejetées

## Partie B — L'interface (`observatoire.py`)
1) Créer `Observatoire(QMainWindow)` avec :
   1) une rangée de contrôles : `QComboBox` des stations, `QComboBox` des variables (Température, Précipitations, Humidité relative) et deux `QRadioButton` « Quotidien » et « Mensuel »
   2) une rangée de statistiques : minimum, maximum, moyenne et écart-type, avec leur unité
   3) un graphique matplotlib intégré, avec sa barre d'outils  
   >from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT  
   >from matplotlib.figure import Figure  
   >self.figure = Figure()  
   >self.canevas_mpl = FigureCanvasQTAgg(self.figure)
2) Les contrôles sont désactivés tant qu'aucun fichier n'est chargé
3) Menu Fichier → « Ouvrir un CSV… » (Ctrl+O)
   1) Si `FichierObservationsInvalide` est levée, afficher son message dans un `QMessageBox.warning`
   2) Si des lignes ont été rejetées, en informer l'utilisateur avec un `QMessageBox.information`
   3) Remplir la liste des stations avec `df["station"].unique()`
   4) Afficher le nom du fichier et le nombre d'observations dans la barre d'état
4) Chaque changement de station, de variable ou de mode met à jour les statistiques et le graphique :
   1) mode Quotidien : courbe (`plot`) de la variable en fonction de la date
   2) mode Mensuel : diagramme à barres (`bar`) du résumé mensuel, avec les noms des mois abrégés (jan, fév, …)
   3) titre, étiquettes d'axes avec unités, grille légère  
   **Appelez `self.figure.clear()` avant de redessiner, puis `self.canevas_mpl.draw()`**

## Extras
1) Menu Fichier → « Exporter le résumé mensuel… » (Ctrl+E) : enregistrer avec `to_csv` un tableau d'une ligne par mois pour la station choisie (température moyenne, précipitations totales, humidité moyenne)
2) Journaliser avec `logging` les fichiers ouverts et les erreurs de chargement dans `observatoire.log`

# DinnerPlan

**DinnerPlan** est une application de bureau développée en Python avec Tkinter pour organiser des événements et préparer les repas associés. Elle permet de créer des invitations, de sélectionner les invités et de composer un menu adapté à chaque événement.

Le projet comprend une interface graphique conçue à partir d'un mockup, une séparation entre l'interface et la logique de l'application, ainsi qu'une fenêtre dédiée à la consultation de sites de recettes.

## Aperçu

![Écran d'accueil de DinnerPlan](captures/01-accueil.png)

## Fonctionnalités

- **Création d'événements** à domicile ou au restaurant.
- **Formulaire d'invitation** avec nom, date, heure, adresse, nombre d'invités et message.
- **Validation des informations** : champs obligatoires, date et format de l'heure.
- **Sélection des invités** avec sélection individuelle ou globale.
- **Consultation des invitations** créées pendant la session.
- **Préparation du menu** avec trois catégories : plats, boissons et accompagnements (*snacks*).
- **Recherche dans le catalogue de recettes** intégré.
- **Ajout et suppression d'éléments personnalisés** dans le menu.
- **Consultation de sites de recettes** (Marmiton et 750g) dans une fenêtre séparée.
- **Partage du menu** par copie dans le presse-papiers et **export du récapitulatif** dans un fichier texte.
- **Formulaire de connexion** avec vérification des champs et du format de l'adresse e-mail.

> **À savoir :** cette version est un prototype fonctionnel. Les invitations et les sélections sont conservées en mémoire pendant l'exécution ; elles ne sont pas enregistrées dans une base de données. Le formulaire de connexion vérifie les informations saisies, mais ne met pas en place une authentification avec compte ou serveur. La sélection des invités ne déclenche pas l'envoi réel d'e-mails.

## Technologies utilisées

- **Python 3**
- **Tkinter / ttk** pour l'interface graphique
- **pywebview** pour afficher les sites de recettes dans une fenêtre dédiée
- **Modules standards Python** : `datetime`, `calendar`, `re`, `subprocess`, `tkinter`, etc.

## Architecture du projet

Le code est placé dans le dossier `src/` et réparti en quatre modules :

| Fichier | Responsabilité |
|---|---|
| `main.py` | Point d'entrée : crée la fenêtre Tkinter et démarre l'application. |
| `controller.py` | Logique métier, données, validation des invitations et gestion des sélections. |
| `ihm.py` | Interface graphique, pages, composants visuels et interactions utilisateur. |
| `browser_window.py` | Ouverture d'une fenêtre web dédiée à la consultation des sites de recettes. |

Les documents de conception et les visuels sont séparés du code :

```text
DinnerPlan/
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── main.py
│   ├── controller.py
│   ├── ihm.py
│   └── browser_window.py
├── docs/
│   └── mockup/
│       └── Mockup_Drawio.pdf
└── captures/
    ├── Captures_ecran.pdf
    ├── 01-accueil.png
    ├── 02-creation-evenement-domicile.png
    ├── ...
    └── 10-connexion.png
```

## Installation et lancement

### Prérequis

- Python 3 installé.
- Tkinter disponible avec l'installation de Python.
- `pip` pour installer la dépendance externe.

### 1. Récupérer le projet

```bash
git clone URL_DU_DEPOT
cd DinnerPlan
```

### 2. Installer la dépendance

```bash
pip install -r requirements.txt
```

### 3. Lancer l'application

Depuis la racine du projet :

```bash
python src/main.py
```

## Mockup et captures d'écran

Le mockup initial est disponible dans [`docs/mockup/`](docs/mockup/Mockup_Drawio.pdf). Il présente la conception des principaux écrans avant leur réalisation.

Les captures de l'application sont disponibles dans [`captures/`](captures/). Elles sont fournies individuellement au format PNG pour être consultées facilement sur GitHub, ainsi que regroupées dans un document PDF.

### Quelques écrans

| Accueil | Création d'événement |
|---|---|
| ![Accueil](captures/01-accueil.png) | ![Création d'événement](captures/02-creation-evenement-domicile.png) |

| Sélection des invités | Préparation du repas |
|---|---|
| ![Sélection des invités](captures/04-selection-invites.png) | ![Préparation du repas](captures/08-preparation-repas.png) |

| Sélection des recettes | Connexion |
|---|---|
| ![Recettes](captures/09-selection-recettes.png) | ![Connexion](captures/10-connexion.png) |

## Pistes d'évolution

- Persister les invitations et les menus entre deux lancements.
- Mettre en place une véritable gestion des comptes et de l'authentification.
- Ajouter l'envoi réel des invitations par e-mail.
- Enrichir le catalogue de recettes et les informations nutritionnelles.

## Auteur

Projet personnel de développement réalisé dans le cadre d'un parcours en informatique.

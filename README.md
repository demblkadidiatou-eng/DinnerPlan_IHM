# DinnerPlan

DinnerPlan est une application de bureau Python qui aide à préparer une invitation et à composer le menu d'un événement. Elle propose une interface Tkinter, des vérifications sur les informations saisies et un accès aux sites de recettes .

## Fonctionnalités

- Créer un événement à domicile ou au restaurant.
- Renseigner le nom, la date, l'heure, l'adresse, le nombre d'invités et un message.
- Vérifier les champs obligatoires, le format de la date et de l'heure, et le nombre d'invités.
- Consulter un récapitulatif de l'invitation et sélectionner les invités d'une liste de démonstration.
- Choisir des recettes, des boissons et des snacks depuis des catalogues intégrés.
- Rechercher une recette, ajouter ses propres éléments et retirer des éléments du menu.
- Ouvrir Marmiton ou 750g dans une fenêtre web dédiée, puis retrouver DinnerPlan en fermant cette fenêtre.
- Copier le récapitulatif du menu dans le presse-papiers ou l'enregistrer dans un fichier texte.
- Utiliser l'écran de connexion de démonstration, qui vérifie les champs sans contacter de service externe.

## Prérequis

- Python 3 installé avec Tkinter.
- Une connexion Internet pour consulter les sites de recettes.
- La dépendance `pywebview` pour ouvrir les liens web.

## Installation et lancement

Depuis le dossier du projet, ouvrez un terminal et exécutez :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Le fichier `main.py` est le point d'entrée de l'application. Sous Windows, l'affichage des sites web par `pywebview` peut également nécessiter le runtime Microsoft Edge WebView2.

## Utilisation

1. Lancez l'application avec `python main.py`.
2. Depuis l'accueil, choisissez **Create an event at home** ou **Create an event at a restaurant**.
3. Complétez les informations de l'événement, puis cliquez sur **Send my invitation**.
4. Vérifiez le récapitulatif et choisissez les invités. La liste de démonstration est présélectionnée ; vous pouvez ajuster les cases avant de confirmer.
5. Depuis la liste des invitations, ouvrez l'événement pour préparer son menu.
6. Choisissez **Food**, **Drinks** ou **Snacks**. Pour ajouter un élément, sélectionnez-le dans la liste ou saisissez un nom personnalisé, puis utilisez **+**. Cliquez sur **Ok** pour enregistrer la sélection.
7. Dans la rubrique Food, utilisez **Marmiton** ou **750g** pour consulter des idées. Fermez la fenêtre web pour revenir à DinnerPlan, puis ajoutez le nom de la recette.
8. Depuis la préparation du menu, l'icône de partage copie le récapitulatif ; l'icône d'impression permet de l'enregistrer sous forme de fichier texte.

## Organisation du projet

| Fichier | Rôle |
| --- | --- |
| `main.py` | Point d'entrée : crée la fenêtre Tkinter, instancie l'application et démarre la boucle graphique. |
| `ihm.py` | Interface graphique, composants visuels et navigation entre les écrans. |
| `controller.py` | Données de démonstration, validations et logique métier. |
| `browser_window.py` | Lance la fenêtre web utilisée pour les sites de recettes. |
| `requirements.txt` | Dépendances Python nécessaires. |

## À savoir

Cette version est une démonstration locale : les invitations, les choix d'invités et les menus restent en mémoire et ne sont pas conservés après la fermeture de l'application. Le bouton d'envoi affiche une confirmation, mais aucun courriel ou message n'est transmis. L'écran de connexion ne vérifie pas de compte auprès d'un serveur.

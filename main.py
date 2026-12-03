"""Point d'entrée et logique métier de l'application DinnerPlan
"""

# Le module re permet d'utiliser les expressions régulières pour vérifier
# le format d'une chaîne de caractères, ici l'heure saisie par l'utilisateur.
import re
import tkinter as tk
from datetime import date, datetime

# Classe responsable de l'affichage graphique et des interactions utilisateur.
from ihm import DinnerPlanUI


class DinnerPlanApp:
    """Contient les données et les règles de fonctionnement de l'application."""

    def __init__(self, root):
        # Fenêtre principale créée dans main().
        self.root = root
        # Aucun utilisateur connecté au démarrage.
        self.user = None
        # Liste des invitations créées pendant l'exécution.
        self.invitations = []
        # Données disponibles pour la démonstration de l'application.
        self.available_guests = ["johndoe", "kadi", "sam", "alex", "mari"]
        # Catalogue des recettes. Chaque clé est le nom affiché et chaque valeur
        # contient les ingrédients et les instructions.
        self.recipes = {
            "Pancakes": "Ingredients: flour, milk, eggs...\nPreparation: whisk the ingredients and cook in a pan.",
            "Salad": "Ingredients: lettuce, tomatoes, cucumber...\nPreparation: cut the vegetables and mix them in a bowl.",
            "Omelette": "Ingredients: eggs, salt, pepper...\nPreparation: beat the eggs and cook in a pan.",
        }
        # Catalogue des boissons.
        self.drinks = {
            "Coca-Cola": "Serve very cold, with ice.",
            "Water": "Still or sparkling, with a slice of lemon.",
            "Mojito": "Mint, lime, sugar, white rum and sparkling water.",
        }
        # Catalogue des snacks.
        self.snacks = {
            "Chips": "Salted or paprika, in a large bowl.",
            "Nuts": "Mixed nuts, lightly salted.",
            "Vegetables": "Carrot and cucumber sticks with a dip.",
        }
        # Crée l'interface graphique et lui donne accès à ce contrôleur.
        self.ui = DinnerPlanUI(root, self)

    # -- invitations ----------------------------------------------------------
    def create_invitation(self, event_type, values):
        """Vérifie les champs et enregistre une invitation."""
        # Les champs obligatoires sont regroupés pour afficher tous les noms
        # des informations manquantes dans un seul message d'erreur.
        required = {
            "Name": values["name"],
            "Date": values["date"],
            "Time": values["time"],
            "Address": values["address"],
        }
        # Comparer directement les valeurs permet de détecter les chaînes vides.
        missing = [label for label, value in required.items() if not value]
        if missing:
            self.ui.show_error("Invitation", "Merci de renseigner : " + ", ".join(missing) + ".")
            return

        try:
            # Convertit la chaîne JJ/MM/AAAA en objet date pour pouvoir la comparer.
            day = datetime.strptime(values["date"], "%d/%m/%Y").date()
        except ValueError:
            self.ui.show_error("Invitation", "La date doit être au format JJ/MM/AAAA.")
            return
        if day < date.today():
            self.ui.show_error("Invitation", "La date ne peut pas être dans le passé.")
            return

        # fullmatch() vérifie que toute la chaîne respecte le format indiqué.
        # \d{1,2} représente une à deux chiffres pour les heures.
        # [hH:] représente le séparateur « h », « H » ou « : ».
        # \d{2} représente exactement deux chiffres pour les minutes.
        # Les captures (\d...) permettent de récupérer les heures avec group(1)
        # et les minutes avec group(2).
        match = re.fullmatch(r"\s*(\d{1,2})\s*[hH:]\s*(\d{2})\s*", values["time"])
        # Vérifie aussi les limites réelles d'une heure et d'une minute.
        if not match or int(match.group(1)) > 23 or int(match.group(2)) > 59:
            self.ui.show_error("Invitation", "L'heure doit être au format 00h00 (ex. 19h30).")
            return

        guests = values["guests"]
        # Les invites sont optionnels, mais s'ils sont saisis ils doivent être
        # des nombres entiers sans signe négatif.
        if guests and (not guests.isdigit() or int(guests) < 0):
            self.ui.show_error("Invitation", "Le nombre d'invités doit être un entier positif.")
            return

        invitation = dict(values)
        # Normalise l'heure avant de l'enregistrer.
        invitation["time"] = f"{int(match.group(1)):02d}h{match.group(2)}"
        invitation["type"] = event_type
        # La sélection sera complétée sur les pages suivantes.
        invitation["guests_selected"] = []
        invitation["meal"] = {"recipes": [], "drinks": [], "snacks": []}
        # Ajoute l'invitation en mémoire, puis demande à l'IHM de confirmer.
        self.invitations.append(invitation)
        self.ui.show_invitation_confirmation(invitation)

    def send_to_guests(self, invitation, names):
        # Remplace la liste des invités précédemment sélectionnés.
        invitation["guests_selected"] = names
        self.ui.show_sent_confirmation(names)

    # -- compte ---------------------------------------------------------------
    def login(self, username, email, password):
        # strip() supprime les espaces inutiles au début et à la fin.
        # Refuser les champs vides apres suppression des espaces autour des valeurs.
        if not username.strip() or not email.strip() or not password.strip():
            self.ui.show_error("Login", "Merci de remplir tous les champs.")
            return
        # Controle simple du format de l'adresse electronique.
        # On vérifie la présence d'un @ et d'un point dans le domaine.
        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            self.ui.show_error("Login", "Adresse e-mail invalide.")
            return
        # Une connexion valide memorise l'utilisateur pour personnaliser l'accueil.
        self.user = {"name": username.strip(), "email": email.strip()}
        self.ui.show_login_success(self.user["name"], self.user["email"])

    # -- repas ----------------------------------------------------------------
    def search_recipes(self, query):
        """Renvoie les recettes dont le nom ou la description contient la requête."""
        # Rend la recherche insensible à la casse et ignore les espaces extérieurs.
        query = query.strip().lower()
        # Parcourt le dictionnaire et conserve uniquement les correspondances.
        return [name for name, text in self.recipes.items()
                if query in name.lower() or query in text.lower()]

    def save_meal_selection(self, invitation, kind, values):
        # kind peut valoir recipes, drinks ou snacks.
        invitation["meal"][kind] = values
        self.ui.show_meal_saved(invitation, len(values))

    def build_meal_summary(self, invitation):
        """Texte récapitulatif du menu, utilisé pour le partage et l'impression."""
        # Le titre et les informations générales sont placés en premier.
        lines = [
            f"DinnerPlan - {invitation['name']}",
            f"{invitation['date']} à {invitation['time']}",
            f"Adresse : {invitation['address']}",
            "",
        ]
        # Association entre les noms internes et les titres lisibles.
        titles = {"recipes": "Food", "drinks": "Drinks", "snacks": "Snacks"}
        for kind, title in titles.items():
            items = invitation["meal"][kind]
            lines.append(f"{title} :")
            # Ajoute chaque élément ou indique explicitement que rien n'est prévu.
            lines.extend(f"  - {item}" for item in items) if items else lines.append("  (rien de prévu)")
            lines.append("")
        # Supprime les lignes inutiles à la fin puis termine par un saut de ligne.
        return "\n".join(lines).strip() + "\n"


def main():
    # Tk() crée la fenêtre principale utilisée par toute l'application.
    root = tk.Tk()
    # L'application reçoit la fenêtre et construit son interface.
    DinnerPlanApp(root)
    # mainloop() attend les actions de l'utilisateur jusqu'à la fermeture.
    root.mainloop()


if __name__ == "__main__":
    main()

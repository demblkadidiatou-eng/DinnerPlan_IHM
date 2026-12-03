"""Logique métier et données de l'application DinnerPlan."""

import re
from datetime import date, datetime

from ihm import DinnerPlanUI


class DinnerPlanApp:
    """Contient les données et les règles de fonctionnement de l'application."""

    def __init__(self, root):
        self.root = root
        self.user = None
        self.invitations = []
        self.available_guests = ["johndoe", "kadi", "sam", "alex", "mari"]
        self.recipes = {
            "Pancakes": "Ingredients: flour, milk, eggs...\nPreparation: whisk the ingredients and cook in a pan.",
            "Salad": "Ingredients: lettuce, tomatoes, cucumber...\nPreparation: cut the vegetables and mix them in a bowl.",
            "Omelette": "Ingredients: eggs, salt, pepper...\nPreparation: beat the eggs and cook in a pan.",
        }
        self.drinks = {
            "Coca-Cola": "Serve very cold, with ice.",
            "Water": "Still or sparkling, with a slice of lemon.",
            "Mojito": "Mint, lime, sugar, white rum and sparkling water.",
        }
        self.snacks = {
            "Chips": "Salted or paprika, in a large bowl.",
            "Nuts": "Mixed nuts, lightly salted.",
            "Vegetables": "Carrot and cucumber sticks with a dip.",
        }
        self.ui = DinnerPlanUI(root, self)

    def create_invitation(self, event_type, values):
        """Vérifie les champs et enregistre une invitation."""
        required = {
            "Name": values["name"],
            "Date": values["date"],
            "Time": values["time"],
            "Address": values["address"],
        }
        missing = [label for label, value in required.items() if not value]
        if missing:
            self.ui.show_error("Invitation", "Merci de renseigner : " + ", ".join(missing) + ".")
            return

        try:
            day = datetime.strptime(values["date"], "%d/%m/%Y").date()
        except ValueError:
            self.ui.show_error("Invitation", "La date doit être au format JJ/MM/AAAA.")
            return
        if day < date.today():
            self.ui.show_error("Invitation", "La date ne peut pas être dans le passé.")
            return

        match = re.fullmatch(r"\s*(\d{1,2})\s*[hH:]\s*(\d{2})\s*", values["time"])
        if not match or int(match.group(1)) > 23 or int(match.group(2)) > 59:
            self.ui.show_error("Invitation", "L'heure doit être au format 00h00 (ex. 19h30).")
            return

        guests = values["guests"]
        if guests and (not guests.isdigit() or int(guests) < 0):
            self.ui.show_error("Invitation", "Le nombre d'invités doit être un entier positif.")
            return

        invitation = dict(values)
        invitation["time"] = f"{int(match.group(1)):02d}h{match.group(2)}"
        invitation["type"] = event_type
        invitation["guests_selected"] = []
        invitation["meal"] = {"recipes": [], "drinks": [], "snacks": []}
        self.invitations.append(invitation)
        self.ui.show_invitation_confirmation(invitation)

    def send_to_guests(self, invitation, names):
        invitation["guests_selected"] = names
        self.ui.show_sent_confirmation(names)

    def login(self, username, email, password):
        if not username.strip() or not email.strip() or not password.strip():
            self.ui.show_error("Login", "Merci de remplir tous les champs.")
            return
        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            self.ui.show_error("Login", "Adresse e-mail invalide.")
            return
        self.user = {"name": username.strip(), "email": email.strip()}
        self.ui.show_login_success(self.user["name"], self.user["email"])

    def search_recipes(self, query):
        """Renvoie les recettes dont le nom ou la description contient la requête."""
        query = query.strip().lower()
        return [name for name, text in self.recipes.items()
                if query in name.lower() or query in text.lower()]

    def save_meal_selection(self, invitation, kind, values):
        invitation["meal"][kind] = values
        self.ui.show_meal_saved(invitation, len(values))

    def build_meal_summary(self, invitation):
        """Texte récapitulatif du menu, utilisé pour le partage et l'impression."""
        lines = [
            f"DinnerPlan - {invitation['name']}",
            f"{invitation['date']} à {invitation['time']}",
            f"Adresse : {invitation['address']}",
            "",
        ]
        titles = {"recipes": "Food", "drinks": "Drinks", "snacks": "Snacks"}
        for kind, title in titles.items():
            items = invitation["meal"][kind]
            lines.append(f"{title} :")
            lines.extend(f"  - {item}" for item in items) if items else lines.append("  (rien de prévu)")
            lines.append("")
        return "\n".join(lines).strip() + "\n"

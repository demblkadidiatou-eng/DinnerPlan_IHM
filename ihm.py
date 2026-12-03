"""Interface graphique de DinnerPlan (Tkinter)."""

# Gestion des mois et des matrices de semaines du calendrier.
import calendar
# Bibliothèque Tkinter utilisée pour construire les fenêtres et les widgets.
import tkinter as tk
import os
import subprocess
import sys
from datetime import date
# Widgets Tkinter supplémentaires : fichiers, alertes et listes déroulantes.
from tkinter import filedialog, messagebox, ttk

# Police utilisée dans toute l'application.
FONT = "Arial"


class Theme:
    """Palette de couleurs et associations visuelles utilisées par l'interface."""

    # Couleurs générales de l'application.
    BG = "#FFFFFF"
    TEXT = "#1F1F1F"
    MUTED = "#6B6B6B"
    PLACEHOLDER = "#9A9A9A"
    BORDER = "#C9C9C9"
    BORDER_FOCUS = "#4A6FA5"
    SEPARATOR = "#EEEEEE"
    BLACK = "#111111"
    BLACK_HOVER = "#3A3A3A"
    WHITE = "#FFFFFF"
    NAVY = "#23375B"
    CHECK = "#1E88E5"

    # (remplissage, survol, contour)
    LAVENDER = ("#E1D5E7", "#D2C0DB", "#9673A6")   # événement à domicile
    PEACH = ("#FFE6CC", "#FFD6AD", "#D79B00")      # événement au restaurant
    BLUE = ("#DAE8FC", "#C4D9F6", "#6C8EBF")       # invitations
    FOODS = ("#CCCCFF", "#B8B8F5", "#6E6EB5")
    DRINKS = ("#CCFFFF", "#B3F2F2", "#4FA9A9")
    SNACKS = LAVENDER
    GREY = ("#F5F5F5", "#E8E8E8", "#9A9A9A")
    GREEN = ("#D5E8D4", "#C3DDC1", "#82B366")      # panneau recette / boissons
    DARK = (BLACK, BLACK_HOVER, BLACK)



# Widgets personnalisés

def rounded_points(x1, y1, x2, y2, r):
    """Points d'un rectangle arrondi (à utiliser avec smooth=True).

    Tkinter n'a pas directement de rectangle arrondi complet. Cette fonction
    fournit donc une liste de points pour dessiner sa forme avec un polygone.
    """
    return [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
            x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
            x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
            x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]


class RoundedButton(tk.Canvas):
    """Bouton à coins arrondis, avec contour, ombre légère et survol."""

    def __init__(self, master, text, command, palette=Theme.BLUE, fg=Theme.TEXT,
                 width=300, height=48, radius=16, font=(FONT, 12, "bold"),
                 subtext=None, bg=None):
        # Utilise la couleur de fond du parent si aucune couleur n'est donnée.
        bg = bg or master.cget("bg")
        super().__init__(master, width=width, height=height + 3, bg=bg,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.command = command
        # Palette = (couleur normale, couleur au survol, couleur du contour).
        self._fill, self._hover, outline = palette
        # Ombre décorative dessinée sous le bouton.
        self.create_polygon(rounded_points(2, 3, width - 1, height + 2, radius),
                            smooth=True, fill="#E2E2E2", outline="")
        # Corps principal du bouton auquel les couleurs sont appliquées.
        self._body = self.create_polygon(rounded_points(1, 1, width - 2, height, radius),
                                         smooth=True, fill=self._fill,
                                         outline=outline, width=1.5)
        if subtext:
            self.create_text(width / 2, height * 0.36, text=text, fill=fg, font=font,
                             width=width - 24)
            self.create_text(width / 2, height * 0.72, text=subtext, fill=fg,
                             font=(FONT, 9), width=width - 24)
        else:
            self.create_text(width / 2, height / 2 + 1, text=text, fill=fg, font=font,
                             width=width - 24, justify="center")
        # Change l'apparence au survol et déplace légèrement le bouton au clic.
        self.bind("<Enter>", lambda _e: self.itemconfigure(self._body, fill=self._hover))
        self.bind("<Leave>", lambda _e: self.itemconfigure(self._body, fill=self._fill))
        self.bind("<ButtonPress-1>", self._press)

    def _press(self, _event):
        # Effet visuel temporaire : déplace tous les éléments vers le bas.
        self.move("all", 0, 1)
        # Libère le bouton après 100 ms, puis exécute sa commande.
        self.after(100, self._release)

    def _release(self):
        self.move("all", 0, -1)
        self.command()


class IconButton(tk.Canvas):
    """Icônes dessinées : retour, aide, partage, impression, recherche."""

    def __init__(self, master, kind, command, size=34, bg=None):
        # Sauvegarde les propriétés nécessaires pour redessiner l'icône.
        self._bg = bg or master.cget("bg")
        super().__init__(master, width=size, height=size, bg=self._bg,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.kind, self.size, self.command = kind, size, command
        self._draw(False)
        self.bind("<Enter>", lambda _e: self._draw(True))
        self.bind("<Leave>", lambda _e: self._draw(False))
        self.bind("<ButtonRelease-1>", lambda _e: self.command())

    def _draw(self, hover):
        # Efface l'ancien dessin avant de dessiner l'état normal ou survolé.
        self.delete("all")
        s = self.size
        color = Theme.NAVY if hover else Theme.BLACK
        if self.kind == "back":
            self.create_oval(3, 3, s - 3, s - 3, outline=Theme.BLACK, width=2,
                             fill="#EEEEEE" if hover else self._bg)
            self.create_line(s * .58, s * .30, s * .40, s * .50, s * .58, s * .70,
                             fill=Theme.BLACK, width=2.5, capstyle="round", joinstyle="round")
        elif self.kind == "help":
            self.create_oval(1, 1, s - 1, s - 1, fill="#C4C4C4" if hover else "#D9D9D9", outline="#9A9A9A")
            self.create_text(s / 2, s / 2, text="?", font=(FONT, 9, "bold"), fill=Theme.BLACK)
        elif self.kind == "share":
            pts = [(s * .25, s * .5), (s * .75, s * .22), (s * .75, s * .78)]
            self.create_line(*pts[0], *pts[1], fill=color, width=1.6)
            self.create_line(*pts[0], *pts[2], fill=color, width=1.6)
            for x, y in pts:
                self.create_oval(x - 4, y - 4, x + 4, y + 4, outline=color, width=1.8,
                                 fill=Theme.WHITE)
        elif self.kind == "print":
            self.create_rectangle(s * .30, s * .15, s * .70, s * .40, outline=color, width=1.8)
            self.create_rectangle(s * .15, s * .40, s * .85, s * .70, outline=color, width=1.8)
            self.create_rectangle(s * .30, s * .58, s * .70, s * .88, outline=color, width=1.8,
                                  fill=Theme.WHITE)
        elif self.kind == "search":
            self.create_oval(s * .2, s * .2, s * .6, s * .6, outline=color, width=2)
            self.create_line(s * .56, s * .56, s * .8, s * .8, fill=color, width=2.5,
                             capstyle="round")


class Field(tk.Frame):
    """Champ de saisie encadré, avec texte indicatif et contour au focus."""

    def __init__(self, master, placeholder="", width=22, show="", justify="left"):
        # Un cadre gris entoure un champ blanc pour créer un contour visible.
        super().__init__(master, bg=Theme.BORDER, padx=1, pady=1)
        # _ph indique si le texte visible est actuellement un indicatif.
        self.placeholder, self.secret, self._ph = placeholder, show, False
        inner = tk.Frame(self, bg=Theme.WHITE)
        inner.pack(fill="both", expand=True)
        self.entry = tk.Entry(inner, width=width, bd=0, relief="flat", highlightthickness=0,
                              bg=Theme.WHITE, fg=Theme.TEXT, insertbackground=Theme.TEXT,
                              font=(FONT, 11), justify=justify)
        self.entry.pack(fill="x", padx=9, pady=6)
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self._show_placeholder()

    def _show_placeholder(self):
        # Affiche l'indicatif seulement si aucun texte réel n'a été saisi.
        if not self.entry.get() and self.placeholder:
            self.entry.insert(0, self.placeholder)
            self.entry.configure(fg=Theme.PLACEHOLDER, show="")
            self._ph = True

    def _focus_in(self, _e=None):
        # Au clic dans le champ, supprime l'indicatif et affiche le vrai curseur.
        self.configure(bg=Theme.BORDER_FOCUS)
        if self._ph:
            self.entry.delete(0, "end")
            self.entry.configure(fg=Theme.TEXT, show=self.secret)
            self._ph = False

    def _focus_out(self, _e=None):
        # Retrouve le contour normal et réaffiche l'indicatif si nécessaire.
        self.configure(bg=Theme.BORDER)
        self._show_placeholder()

    def value(self):
        # Ne renvoie pas le texte indicatif comme une valeur utilisateur.
        return "" if self._ph else self.entry.get().strip()

    def set(self, text):
        # Remplace entièrement le contenu du champ.
        self._ph = False
        self.entry.delete(0, "end")
        self.entry.configure(fg=Theme.TEXT, show=self.secret)
        self.entry.insert(0, text)
        if not text:
            self._show_placeholder()

    def on_return(self, callback):
        # La touche Entrée déclenche la même action qu'un bouton.
        self.entry.bind("<Return>", lambda _e: callback())


class Stepper(tk.Frame):
    """Sélecteur du nombre d'invités : − 0 +."""

    def __init__(self, master, minimum=0, maximum=999):
        super().__init__(master, bg=Theme.BORDER, padx=1, pady=1)
        # n est la valeur courante; min et max limitent les modifications.
        self.n, self.min, self.max = minimum, minimum, maximum
        inner = tk.Frame(self, bg=Theme.WHITE)
        inner.pack()
        self.minus = self._button(inner, "−", -1)
        self.label = tk.Label(inner, text=str(self.n), width=5, bg=Theme.WHITE,
                              fg=Theme.TEXT, font=(FONT, 11))
        self.label.pack(side="left", pady=4)
        self.plus = self._button(inner, "+", 1)

    def _button(self, parent, text, delta):
        btn = tk.Label(parent, text=text, width=3, bg="#F1F1F1", fg=Theme.TEXT,
                       font=(FONT, 12, "bold"), cursor="hand2")
        btn.pack(side="left", fill="y")
        btn.bind("<Button-1>", lambda _e: self._change(delta))
        btn.bind("<Enter>", lambda _e: btn.configure(bg="#E0E0E0"))
        btn.bind("<Leave>", lambda _e: btn.configure(bg="#F1F1F1"))
        return btn

    def _change(self, delta):
        # max/min empêchent la valeur de sortir des limites autorisées.
        self.n = max(self.min, min(self.max, self.n + delta))
        self.label.configure(text=str(self.n))

    def value(self):
        return str(self.n)


class CalendarPopup(tk.Toplevel):
    """Petit calendrier pour choisir la date."""
    MONTHS = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]

    def __init__(self, anchor, current, on_pick):
        super().__init__(anchor)
        # Configure cette fenêtre comme une petite fenêtre modale du calendrier.
        self.title("Choose a date")
        self.configure(bg=Theme.WHITE, padx=10, pady=10)
        self.resizable(False, False)
        self.transient(anchor.winfo_toplevel())
        self.geometry(f"+{anchor.winfo_rootx()}+{anchor.winfo_rooty() + anchor.winfo_height() + 4}")
        self.current, self.on_pick = current, on_pick
        self.year, self.month = current.year, current.month
        self._build()
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass

    def _shift(self, delta):
        # Passage au mois précédent ou suivant, avec gestion du changement d'année.
        self.month += delta
        if self.month < 1:
            self.month, self.year = 12, self.year - 1
        elif self.month > 12:
            self.month, self.year = 1, self.year + 1
        self._build()

    def _build(self):
        # Reconstruit entièrement le calendrier lors d'un changement de mois.
        for w in self.winfo_children():
            w.destroy()
        head = tk.Frame(self, bg=Theme.WHITE)
        head.grid(row=0, column=0, columnspan=7, pady=(0, 6), sticky="ew")
        for text, delta, side in (("‹", -1, "left"), ("›", 1, "right")):
            tk.Button(head, text=text, command=lambda d=delta: self._shift(d), bd=0,
                      bg=Theme.WHITE, font=(FONT, 14, "bold"), cursor="hand2",
                      activebackground="#EEEEEE").pack(side=side)
        tk.Label(head, text=f"{self.MONTHS[self.month - 1]} {self.year}", bg=Theme.WHITE,
                 font=(FONT, 11, "bold")).pack(side="top")
        for col, name in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            tk.Label(self, text=name, bg=Theme.WHITE, fg=Theme.MUTED,
                     font=(FONT, 9)).grid(row=1, column=col, pady=2)
        today = date.today()
        # calendar.monthcalendar() fournit une matrice de semaines et de jours.
        for r, week in enumerate(calendar.monthcalendar(self.year, self.month), start=2):
            for c, day in enumerate(week):
                if not day:
                    continue
                d = date(self.year, self.month, day)
                bg, fg, state = Theme.WHITE, Theme.TEXT, "normal"
                # Met en évidence le jour actuel.
                if d == today:
                    bg = Theme.LAVENDER[0]
                # Met en évidence la date déjà sélectionnée.
                if d == self.current:
                    bg, fg = Theme.NAVY, Theme.WHITE
                if d < today:
                    fg, state = "#BBBBBB", "disabled"
                tk.Button(self, text=str(day), width=3, bd=0, bg=bg, fg=fg, state=state,
                          activebackground=Theme.LAVENDER[1], cursor="hand2",
                          disabledforeground="#BBBBBB",
                          command=lambda dd=d: self._pick(dd)).grid(row=r, column=c, padx=1, pady=1)

    def _pick(self, chosen):
        self.on_pick(chosen)
        self.destroy()


class DateField(tk.Frame):
    """Champ « Today » avec icône calendrier, comme dans le mockup."""

    def __init__(self, master):
        super().__init__(master, bg=Theme.BORDER, padx=1, pady=1)
        self.date = date.today()
        inner = tk.Frame(self, bg=Theme.WHITE, cursor="hand2")
        inner.pack(fill="x")
        self.label = tk.Label(inner, bg=Theme.WHITE, fg=Theme.TEXT, font=(FONT, 11),
                              anchor="w", cursor="hand2", width=14)
        self.label.pack(side="left", padx=9, pady=6)
        icon = tk.Canvas(inner, width=28, height=28, bg=Theme.WHITE,
                         highlightthickness=0, cursor="hand2")
        icon.pack(side="right", padx=6)
        icon.create_rectangle(4, 8, 24, 24, outline=Theme.NAVY, width=2)
        icon.create_rectangle(4, 8, 24, 13, fill=Theme.NAVY, outline=Theme.NAVY)
        icon.create_line(9, 4, 9, 10, fill=Theme.NAVY, width=2)
        icon.create_line(19, 4, 19, 10, fill=Theme.NAVY, width=2)
        icon.create_rectangle(12, 16, 16, 20, fill=Theme.NAVY, outline=Theme.NAVY)
        for widget in (inner, self.label, icon):
            widget.bind("<Button-1>", self._open)
        self._refresh()

    def _open(self, _e=None):
        CalendarPopup(self, self.date, self._set)

    def _set(self, chosen):
        self.date = chosen
        self._refresh()

    def _refresh(self):
        self.label.configure(text="Today" if self.date == date.today()
                             else self.date.strftime("%d/%m/%Y"))

    def value(self):
        return self.date.strftime("%d/%m/%Y")


class ScrollFrame(tk.Frame):
    """Zone défilante (molette de la souris), barre visible seulement si besoin."""
    _instances = []
    _wheel_ready = False

    def __init__(self, master, bg=Theme.BG):
        super().__init__(master, bg=bg)
        # Le Canvas permet de placer un contenu dans une zone défilante.
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        # Le Frame intérieur contient réellement tous les widgets affichés.
        self.bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._on_inner)
        self.canvas.bind("<Configure>", self._on_canvas)
        ScrollFrame._instances.append(self)
        if not ScrollFrame._wheel_ready:
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.bind_all(seq, ScrollFrame._on_wheel, add="+")
            ScrollFrame._wheel_ready = True

    def _needs_scroll(self):
        # Le défilement n'est nécessaire que si le contenu dépasse la hauteur visible.
        return self.inner.winfo_reqheight() > self.canvas.winfo_height()

    def _toggle_bar(self):
        # Affiche la barre uniquement lorsqu'elle est utile.
        if self._needs_scroll():
            self.bar.pack(side="right", fill="y")
        else:
            self.bar.pack_forget()

    def _on_inner(self, _e):
        # Met à jour la zone parcourable après chaque changement de taille.
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self._toggle_bar()

    def _on_canvas(self, event):
        # Le Frame intérieur prend toujours la largeur disponible.
        self.canvas.itemconfigure(self._win, width=event.width)
        self._toggle_bar()

    @staticmethod
    def _on_wheel(event):
        target = str(event.widget)
        for sf in list(ScrollFrame._instances):
            try:
                if not sf.winfo_exists():
                    ScrollFrame._instances.remove(sf)
                    continue
                path = str(sf)
                if (target == path or target.startswith(path + ".")) and sf._needs_scroll():
                    if getattr(event, "num", 0) == 4:
                        step = -1
                    elif getattr(event, "num", 0) == 5:
                        step = 1
                    else:
                        step = -1 if event.delta > 0 else 1
                    sf.canvas.yview_scroll(step, "units")
            except tk.TclError:
                if sf in ScrollFrame._instances:
                    ScrollFrame._instances.remove(sf)



# Application

class DinnerPlanUI:
    # Dimensions adaptees a un telephone mobile.
    WIDTH, HEIGHT = 400, 620

    def __init__(self, root, controller):
        # Référence vers la fenêtre Tkinter et vers la logique métier.
        self.root = root
        self.controller = controller
        self.body = None
        self._recipe_browser = None
        # Configuration principale de la fenêtre.
        root.title("DinnerPlan")
        x = max(0, (root.winfo_screenwidth() - self.WIDTH) // 2)
        y = max(0, (root.winfo_screenheight() - self.HEIGHT) // 2 - 20)
        root.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")
        root.resizable(False, False)
        self._setup_style()
        self.show_home()

    #  briques communes 
    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Dinner.TCombobox", fieldbackground=Theme.WHITE, background="#F1F1F1",
                        bordercolor=Theme.BORDER, lightcolor=Theme.WHITE, darkcolor=Theme.WHITE,
                        arrowcolor=Theme.TEXT, padding=6, relief="flat")
        style.map("Dinner.TCombobox", bordercolor=[("focus", Theme.BORDER_FOCUS)],
                  fieldbackground=[("readonly", Theme.WHITE)],
                  selectbackground=[("readonly", Theme.WHITE)],
                  selectforeground=[("readonly", Theme.TEXT)])
        self.root.option_add("*TCombobox*Listbox.font", (FONT, 11))

    def clear(self):
        # Supprime tous les widgets de la page précédente.
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.configure(bg=Theme.BG)

    def page(self, title, back=None):
        
        self.clear()
        # Les frames suivants sont reconstruits sur une nouvelle page.
        header = tk.Frame(self.root, bg=Theme.BG)
        header.pack(fill="x", padx=18, pady=(18, 6))
        if back:
            IconButton(header, "back", back).pack(side="left")
        tk.Label(header, text=title, font=(FONT, 17, "bold"), bg=Theme.BG,
                 fg=Theme.TEXT).pack(side="left", padx=12)
        actions = tk.Frame(header, bg=Theme.BG)
        actions.pack(side="right")
        tk.Frame(self.root, bg=Theme.SEPARATOR, height=1).pack(fill="x", padx=18, pady=(8, 12))
        self.body = tk.Frame(self.root, bg=Theme.BG)
        self.body.pack(fill="both", expand=True, padx=22)
        return actions

    def help_button(self, text):
        btn = IconButton(self.root, "help", lambda: messagebox.showinfo("Aide", text),
                         size=26, bg=Theme.BG)
        btn.place(relx=1.0, rely=1.0, x=-14, y=-14, anchor="se")

    def open_recipe_site(self, url):
        """Ouvre un site de recettes et restaure DinnerPlan à la fermeture."""
        browser_script = os.path.join(os.path.dirname(__file__), "browser_window.py")
        try:
            self._recipe_browser = subprocess.Popen([sys.executable, browser_script, url])
        except OSError as error:
            messagebox.showerror("Site de recettes", f"Impossible d'ouvrir le site.\n{error}")
            return

        self.root.withdraw()
        self.root.after(250, self._check_recipe_browser)

    def _check_recipe_browser(self):
        if self._recipe_browser is None:
            return

        return_code = self._recipe_browser.poll()
        if return_code is None:
            self.root.after(250, self._check_recipe_browser)
            return

        self._recipe_browser = None
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        if return_code:
            messagebox.showerror(
                "Site de recettes",
                "La fenêtre web n'a pas pu s'ouvrir. Vérifie que les dépendances "
                "sont installées avec « pip install -r requirements.txt »."
            )

    @staticmethod
    def make_card(parent, accent):
        """Cadre blanc avec fin contour et bandeau de couleur en haut."""
        outer = tk.Frame(parent, bg="#D9D9D9", padx=1, pady=1)
        inner = tk.Frame(outer, bg=Theme.WHITE)
        inner.pack(fill="both", expand=True)
        tk.Frame(inner, bg=accent, height=6).pack(fill="x")
        content = tk.Frame(inner, bg=Theme.WHITE)
        content.pack(fill="both", expand=True, padx=16, pady=14)
        return outer, content

    #  page 1 : accuil 
    def show_home(self):
        """Affiche la page d'accueil et les principales actions."""
        self.clear()
        top = tk.Frame(self.root, bg=Theme.BG)
        top.pack(fill="x", padx=18, pady=(16, 0))
        user = self.controller.user
        label = user["name"][:12] if user else "Login"
        RoundedButton(top, label, self.show_login, Theme.GREY, width=110, height=36,
                      radius=18, font=(FONT, 10, "bold")).pack(side="right")
        tk.Label(self.root, text="Welcome", font=(FONT, 24), bg=Theme.BG,
                 fg=Theme.TEXT).pack(pady=(34, 0))
        tk.Label(self.root, text="to", font=(FONT, 24), bg=Theme.BG,
                 fg=Theme.TEXT).pack()
        tk.Label(self.root, text="DinnerPlan", font=(FONT, 38, "bold"), bg=Theme.BG,
                 fg=Theme.NAVY).pack()
        if user:
            tk.Label(self.root, text=f"Hello, {user['name']}", font=(FONT, 10),
                     bg=Theme.BG, fg=Theme.MUTED).pack(pady=(6, 0))
        menu = tk.Frame(self.root, bg=Theme.BG)
        menu.pack(expand=True)
        # Chaque tuple décrit le texte, l'action et la couleur d'un bouton.
        for text, command, palette in (
                ("Create an event at home", self.show_home_event, Theme.LAVENDER),
                ("Create an event at a restaurant", self.show_restaurant_event, Theme.PEACH),
                ("View my current invitation", self.show_invitations, Theme.BLUE)):
            RoundedButton(menu, text, command, palette, width=320, height=58).pack(pady=9)
        self.help_button("Welcome to DinnerPlan. Create an event or view your invitations.")

    #  pages 2 et 3 : formulaire d'événement 
    def show_home_event(self):
        self._event_form("home")

    def show_restaurant_event(self):
        self._event_form("restaurant")

    def _event_form(self, event_type):
        """Construit le formulaire commun aux événements à domicile et au restaurant."""
        is_home = event_type == "home"
        palette = Theme.LAVENDER if is_home else Theme.PEACH
        self.page("Event at a home" if is_home else "Event at a restaurant", back=self.show_home)
        outer, form = self.make_card(self.body, palette[2])
        outer.pack(fill="x")
        form.columnconfigure(1, weight=1)

        # Chaque nom correspond à un widget qui pourra être lu après validation.
        self.form = {
            "name": Field(form, "Name"),
            "date": DateField(form),
            "time": Field(form, "00h00", width=8),
            "address": Field(form, "Address" if is_home else "Address of restaurant"),
            "guests": Stepper(form),
        }
        rows = [("Name:", "name", "ew"), ("Date:", "date", "ew"), ("Time:", "time", "w"),
                ("Address:", "address", "ew"), ("Number of guest:", "guests", "w")]
        for row, (label, key, sticky) in enumerate(rows):
            tk.Label(form, text=label, bg=Theme.WHITE, fg=Theme.TEXT, font=(FONT, 10),
                     anchor="w").grid(row=row, column=0, sticky="w", pady=7, padx=(0, 10))
            self.form[key].grid(row=row, column=1, sticky=sticky, pady=7)

        tk.Label(form, text="Message:", bg=Theme.WHITE, font=(FONT, 10),
                 anchor="w").grid(row=5, column=0, columnspan=2, sticky="w", pady=(10, 3))
        box = tk.Frame(form, bg=Theme.BORDER, padx=1, pady=1)
        box.grid(row=6, column=0, columnspan=2, sticky="ew")
        self.message_text = tk.Text(box, height=5, wrap="word", bd=0, relief="flat",
                                    highlightthickness=0, padx=9, pady=7, font=(FONT, 11),
                                    bg=Theme.WHITE, fg=Theme.TEXT)
        self.message_text.pack(fill="both", expand=True)
        self.message_text.bind("<FocusIn>", lambda _e: box.configure(bg=Theme.BORDER_FOCUS))
        self.message_text.bind("<FocusOut>", lambda _e: box.configure(bg=Theme.BORDER))

        RoundedButton(self.body, "Send my invitation",
                      lambda: self.controller.create_invitation(event_type, self._get_event_values()),
                      palette, width=300, height=52, font=(FONT, 13, "bold")).pack(pady=20)
        self.help_button("Complete the event details, then send your invitation.")

    def _get_event_values(self):
        """Rassemble toutes les valeurs saisies dans un dictionnaire."""
        return {
            "name": self.form["name"].value(),
            "date": self.form["date"].value(),
            "time": self.form["time"].value(),
            "address": self.form["address"].value(),
            "guests": self.form["guests"].value(),
            "message": self.message_text.get("1.0", "end").strip(),
        }

    def show_invitation_confirmation(self, invitation):
        """Affiche un récapitulatif puis permet de choisir les invités."""
        is_home = invitation["type"] == "home"
        palette = Theme.LAVENDER if is_home else Theme.PEACH
        self.page("Your invitation", back=self.show_home)
        outer, content = self.make_card(self.body, palette[2])
        outer.pack(fill="x")
        for label, key in [("Name", "name"), ("Date", "date"), ("Time", "time"),
                           ("Address", "address"), ("Number of guests", "guests"),
                           ("Message", "message")]:
            row = tk.Frame(content, bg=Theme.WHITE)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label, fg=Theme.MUTED, font=(FONT, 9), bg=Theme.WHITE,
                     width=15, anchor="w").pack(side="left", anchor="n")
            tk.Label(row, text=invitation.get(key) or "—", font=(FONT, 11, "bold"),
                     bg=Theme.WHITE, anchor="w", justify="left",
                     wraplength=190).pack(side="left", fill="x")
        RoundedButton(self.body, "Choose guests", lambda: self.show_guest_selection(invitation),
                      palette, width=300, height=50).pack(pady=(20, 6))
        RoundedButton(self.body, "Back to home", self.show_home, Theme.GREY,
                      width=300, height=44, font=(FONT, 11, "bold")).pack(pady=4)

    #  page 7 : choix des invités 
    def show_guest_selection(self, invitation):
        """Permet de cocher les invités qui recevront l'invitation."""
        self.page("send invitation to:", back=lambda: self.show_invitation_confirmation(invitation))
        guests = list(self.controller.available_guests)
        # Réutilise une sélection précédente si elle existe.
        previous = invitation.get("guests_selected") or guests
        selected = {g: g in previous for g in guests}
        widgets = {}

        RoundedButton(self.body, "Ok", lambda: self.controller.send_to_guests(
            invitation, [g for g in guests if selected[g]]), Theme.DARK, fg=Theme.WHITE,
            width=170, height=42, radius=21, font=(FONT, 13, "bold")).pack(side="bottom", pady=(8, 28))

        bar = tk.Frame(self.body, bg=Theme.BG)
        bar.pack(fill="x", pady=(0, 6))
        count = tk.Label(bar, bg=Theme.BG, fg=Theme.MUTED, font=(FONT, 9))
        count.pack(side="left")
        toggle_all = tk.Label(bar, text="Select all / none", bg=Theme.BG, fg=Theme.CHECK,
                              font=(FONT, 9, "underline"), cursor="hand2")
        toggle_all.pack(side="right")

        def redraw(name):
            # Met à jour le cercle, la couleur de ligne et le nombre sélectionné.
            circle, box, label = widgets[name]
            on = selected[name]
            circle.delete("all")
            circle.create_oval(2, 2, 26, 26, width=2,
                               outline=Theme.CHECK if on else "#B5B5B5", fill=Theme.WHITE)
            if on:
                circle.create_line(8, 14, 12, 19, 20, 9, fill=Theme.CHECK, width=3,
                                   capstyle="round", joinstyle="round")
            tint = "#EAF3FF" if on else Theme.WHITE
            box.configure(bg=Theme.CHECK if on else Theme.BORDER)
            label.configure(bg=tint)
            count.configure(text=f"{sum(selected.values())} / {len(guests)} selected")

        def toggle(name):
            # Inverse uniquement la sélection de cet invité.
            selected[name] = not selected[name]
            redraw(name)

        def toggle_everyone(_e=None):
            # Si tous sont sélectionnés, on les désélectionne tous.
            value = not all(selected.values())
            for name in guests:
                selected[name] = value
                redraw(name)

        toggle_all.bind("<Button-1>", toggle_everyone)

        sf = ScrollFrame(self.body)
        sf.pack(fill="both", expand=True)
        for name in guests:
            # Chaque ligne contient un cercle de coche et le nom de l'invité.
            row = tk.Frame(sf.inner, bg=Theme.BG)
            row.pack(fill="x", pady=4)
            circle = tk.Canvas(row, width=28, height=28, bg=Theme.BG, highlightthickness=0,
                               cursor="hand2")
            circle.pack(side="left", padx=(0, 10))
            box = tk.Frame(row, bg=Theme.BORDER, padx=1, pady=1, cursor="hand2")
            box.pack(side="left", fill="x", expand=True)
            label = tk.Label(box, text=name, anchor="w", font=(FONT, 11), fg=Theme.TEXT,
                             padx=10, pady=7, cursor="hand2")
            label.pack(fill="x")
            widgets[name] = (circle, box, label)
            for w in (circle, box, label):
                w.bind("<Button-1>", lambda _e, n=name: toggle(n))
            redraw(name)
        self.help_button("Tick the guests who should receive your invitation.")

    def show_sent_confirmation(self, names):
        """Envoie un résumé dans une fenêtre d'information."""
        message = "Your invitation has been sent to your guests."
        if names:
            message += "\n\nGuests: " + ", ".join(names)
        messagebox.showinfo("DinnerPlan", message)
        self.show_home()

    # -- page 4 : liste des invitations 
    def show_invitations(self):
        """Affiche la liste des invitations déjà enregistrées."""
        self.page("My next invitation", back=self.show_home)
        invitations = self.controller.invitations
        if not invitations:
            outer, content = self.make_card(self.body, Theme.BLUE[2])
            outer.pack(fill="x")
            tk.Label(content, text="You don't have any invitation yet.\nCreate an event from the home page.",
                     bg=Theme.WHITE, fg=Theme.MUTED, font=(FONT, 11), justify="center").pack(pady=14)
        else:
            sf = ScrollFrame(self.body)
            sf.pack(fill="both", expand=True)
            for index, inv in enumerate(invitations):
                kind = "At home" if inv["type"] == "home" else "Restaurant"
                RoundedButton(sf.inner, inv.get("name") or f"Invitation {index + 1}",
                              lambda item=inv: self.show_prepare_meal(item), Theme.BLUE,
                              width=330, height=62, subtext=f"{kind}  •  {inv['date']}  •  {inv['time']}"
                              ).pack(pady=7)
        self.help_button("Choose an invitation to prepare its meal.")

    #  page 5 : préparer le repas 
    def show_prepare_meal(self, invitation):
        """Affiche les options pour préparer le menu d'une invitation."""
        actions = self.page("Prepare your meal", back=self.show_invitations)
        IconButton(actions, "share", lambda: self.share_meal(invitation)).pack(side="left")
        IconButton(actions, "print", lambda: self.print_meal(invitation)).pack(side="left")

        tk.Label(self.body, text=invitation.get("name", ""), font=(FONT, 10), fg=Theme.MUTED,
                 bg=Theme.BG).pack(anchor="w", pady=(0, 8))
        search_row = tk.Frame(self.body, bg=Theme.BG)
        search_row.pack(fill="x", pady=(0, 16))
        search = Field(search_row, "Search recipes")
        search.pack(side="left", fill="x", expand=True)
        run = lambda: self.search_recipes(invitation, search.value())
        search.on_return(run)
        IconButton(search_row, "search", run, size=34).pack(side="left", padx=(6, 0))

        meal = invitation["meal"]
        for text, command, palette, kind in (
                ("Food", self.show_food, Theme.FOODS, "recipes"),
                ("Drinks", self.show_drinks, Theme.DRINKS, "drinks"),
                ("Snacks", self.show_snacks, Theme.SNACKS, "snacks")):
            n = len(meal[kind])
            RoundedButton(self.body, text, lambda c=command: c(invitation), palette,
                          width=320, height=68, font=(FONT, 15, "bold"),
                          subtext=f"{n} selected" if n else None).pack(pady=9)
        self.help_button("Choose food, drinks or snacks for your event.")

    def search_recipes(self, invitation, query):
        """Affiche les recettes trouvées ou ouvre la liste complète."""
        if not query:
            self.show_food(invitation)
            return
        matches = self.controller.search_recipes(query)
        if matches:
            self.show_food(invitation, matches)
        else:
            messagebox.showinfo("DinnerPlan", f"Aucune recette trouvée pour « {query} ».")

    def share_meal(self, invitation):
        """Copie le menu complet dans le presse-papiers du système."""
        self.root.clipboard_clear()
        self.root.clipboard_append(self.controller.build_meal_summary(invitation))
        self.root.update()
        messagebox.showinfo("DinnerPlan", "Le menu a été copié dans le presse-papiers.")

    def print_meal(self, invitation):
        """Demande un emplacement, puis écrit le menu dans un fichier texte."""
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="menu.txt",
                                            filetypes=[("Texte", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self.controller.build_meal_summary(invitation))
            messagebox.showinfo("DinnerPlan", "Le menu a été enregistré.")

    # -- pages 8 et 9 : recettes, boissons, snacks ------------------------------
    def show_food(self, invitation, only=None):
        self._selection_screen(invitation, "Your Recipe", "recipes", self.controller.recipes,
                               "select menu", "add your own recipe", Theme.FOODS, only)

    def show_drinks(self, invitation):
        self._selection_screen(invitation, "Your drinks", "drinks", self.controller.drinks,
                               "select drinks", "add your own drinks", Theme.DRINKS)

    def show_snacks(self, invitation):
        self._selection_screen(invitation, "Your snacks", "snacks", self.controller.snacks,
                               "select snacks", "add your own snacks", Theme.SNACKS)

    def _selection_screen(self, invitation, title, kind, catalog, select_label, add_label,
                          palette, only=None):
        """Construit une page de sélection pour les recettes, boissons ou snacks."""
        self.page(title, back=lambda: self.show_prepare_meal(invitation))
        # chosen contient les éléments définitivement sélectionnés.
        chosen = list(invitation["meal"][kind])
        # descriptions garde les informations normales et les éléments ajoutés manuellement.
        descriptions = dict(catalog)
        for name in chosen:
            descriptions.setdefault(name, "Added by you.")
        items = list(only) if only else list(catalog)
        green_bg, _, green_border = Theme.GREEN

        combo = ttk.Combobox(self.body, values=items, state="readonly",
                             style="Dinner.TCombobox", font=(FONT, 11))
        combo.set(select_label)
        combo.pack(fill="x", pady=(0, 8), ipady=3)

        add_row = tk.Frame(self.body, bg=Theme.BG)
        add_row.pack(fill="x", pady=(0, 10))
        own = Field(add_row, add_label)
        own.pack(side="left", fill="x", expand=True)

        # Éléments du bas empilés avant la zone extensible.
        RoundedButton(self.body, "Ok", lambda: self.controller.save_meal_selection(
            invitation, kind, list(chosen)), Theme.DARK, fg=Theme.WHITE, width=170,
            height=42, radius=21, font=(FONT, 13, "bold")).pack(side="bottom", pady=(8, 28))

        if kind == "recipes":
            online = tk.Frame(self.body, bg=Theme.BG)
            online.pack(side="bottom", fill="x", pady=(8, 0))
            tk.Label(online, text="Explore recipes online:", bg=Theme.BG, fg=Theme.TEXT,
                     font=(FONT, 9)).pack(anchor="w", pady=(0, 4))
            sites = tk.Frame(online, bg=Theme.BG)
            sites.pack(fill="x")
            for text, url in (("Marmiton", "https://www.marmiton.org/"),
                              ("750g", "https://www.750g.com/")):
                RoundedButton(sites, text, lambda u=url: self.open_recipe_site(u), Theme.FOODS,
                              width=170, height=36, radius=12,
                              font=(FONT, 10, "bold")).pack(side="left", padx=(0, 8))
            tk.Label(online, text="Ferme la fenêtre du site pour revenir ici, puis ajoute le nom de la recette.",
                     bg=Theme.BG, fg=Theme.MUTED, wraplength=340, justify="left",
                     font=(FONT, 8)).pack(anchor="w", pady=(4, 0))

        panel = tk.Frame(self.body, bg=green_border, padx=1, pady=1)
        panel.pack(fill="both", expand=True)
        sf = ScrollFrame(panel, bg=green_bg)
        sf.pack(fill="both", expand=True)

        def refresh():
            # Reconstruit la liste afin d'afficher immédiatement les ajouts/suppressions.
            for w in sf.inner.winfo_children():
                w.destroy()
            if not chosen:
                tk.Label(sf.inner, text="Nothing selected yet.\nPick an item above or add your own.",
                         bg=green_bg, fg="#5A7A4E", font=(FONT, 10), justify="center").pack(pady=40, padx=30)
                return
            for name in chosen:
                row = tk.Frame(sf.inner, bg=green_bg)
                row.pack(fill="x", padx=12, pady=(10, 0))
                cross = tk.Label(row, text="✕", bg=green_bg, fg="#5A7A4E", cursor="hand2",
                                 font=(FONT, 11, "bold"))
                cross.pack(side="right", anchor="n")
                cross.bind("<Button-1>", lambda _e, n=name: remove(n))
                text = tk.Frame(row, bg=green_bg)
                text.pack(side="left", fill="x", expand=True)
                tk.Label(text, text=name, font=(FONT, 11, "bold"), bg=green_bg,
                         fg=Theme.TEXT, anchor="w").pack(fill="x")
                tk.Label(text, text=descriptions.get(name, ""), font=(FONT, 9), bg=green_bg,
                         fg="#3F5A36", anchor="w", justify="left", wraplength=270).pack(fill="x")
                tk.Frame(sf.inner, bg="#B7D4B5", height=1).pack(fill="x", padx=12, pady=(10, 0))

        def remove(name):
            # Supprime le nom de la liste puis redessine l'affichage.
            if name in chosen:
                chosen.remove(name)
            refresh()

        def add(name):
            # Évite les doublons lors d'un ajout.
            if name and name not in chosen:
                chosen.append(name)
                refresh()

        def pick(_e=None):
            # Après une sélection dans la liste, réinitialise le texte du champ.
            add(combo.get())
            combo.set(select_label)
            combo.selection_clear()

        def add_own():
            # Lit le champ personnalisé, puis l'ajoute comme élément de l'utilisateur.
            name = own.value()
            if name:
                descriptions.setdefault(name, "Added by you.")
                add(name)
                own.set("")
                self.root.focus_set()

        combo.bind("<<ComboboxSelected>>", pick)
        own.on_return(add_own)
        RoundedButton(add_row, "+", add_own, palette, width=46, height=38, radius=12,
                      font=(FONT, 16, "bold")).pack(side="left", padx=(8, 0))
        refresh()
        self.help_button(f"Select an item or add your own, then press Ok to save your {kind}.")

    def show_meal_saved(self, invitation, count):
        """Affiche le nombre d'éléments enregistrés avant de revenir au menu."""
        messagebox.showinfo("DinnerPlan", f"{count} élément(s) enregistré(s).")
        self.show_prepare_meal(invitation)

    # -- page 6 : login ----------------------------------------------------------
    def show_login(self):
        """Affiche les champs de connexion."""
        self.page("Login", back=self.show_home)
        fields = {}

        # Chaque champ a un texte indicatif; il devient vide tant que l'utilisateur
        # n'a pas commence a saisir une vraie valeur.
        for label, key, placeholder, secret in [
                ("User Name:", "user", "johndoe", ""),
                ("Mail:", "mail", "johndoe@gmail.com", ""),
                ("Password:", "password", "********", "*")]:
            tk.Label(self.body, text=label, bg=Theme.BG, fg=Theme.MUTED, font=(FONT, 10),
                     anchor="w").pack(fill="x", pady=(14, 4))
            field = Field(self.body, placeholder, show=secret)
            field.pack(fill="x")
            fields[key] = field

        def submit():
            self.controller.login(fields["user"].value(), fields["mail"].value(),
                                  fields["password"].value())

        for field in fields.values():
            field.on_return(submit)
        RoundedButton(self.body, "Ok", submit, Theme.DARK, fg=Theme.WHITE, width=170,
                      height=44, radius=22, font=(FONT, 14, "bold")).pack(pady=36)
        self.help_button("Enter your username, email address and password.")

    def show_login_success(self, username, email):
        messagebox.showinfo("Login", f"Connexion réussie.\nUser: {username}\nMail: {email}")
        self.show_home()

    def show_error(self, title, message):
        messagebox.showwarning(title, message)

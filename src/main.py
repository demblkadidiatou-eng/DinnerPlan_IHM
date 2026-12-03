"""Point d'entrée de l'application DinnerPlan."""

import tkinter as tk

from controller import DinnerPlanApp


def main():
    root = tk.Tk()
    DinnerPlanApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

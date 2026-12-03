"""Fenêtre web autonome utilisée pour consulter les sites de recettes."""

import sys

import webview


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Une adresse de site web est requise.")

    webview.create_window("DinnerPlan - Site de recettes", sys.argv[1])
    webview.start()


if __name__ == "__main__":
    main()

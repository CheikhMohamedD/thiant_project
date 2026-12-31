"""Parle à l'API de Thiant. L'adresse et la clé viennent de .env, voir .env.example.

    .venv/bin/python outils/thiant.py    dit si Thiant répond et si une clé est réglée
"""
import json
import os
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from correspondance import RACINE

SUR_PLACE = {"localhost", "127.0.0.1", "::1"}


class SansRenvoi(urllib.request.HTTPRedirectHandler):
    """Un renvoi vers un autre site emporterait la clé : il devient une erreur."""

    def redirect_request(self, *_):
        return None


def reglages(fichier=RACINE / ".env"):
    lignes = fichier.read_text().splitlines() if fichier.exists() else []
    valeurs = dict(l.split("=", 1) for l in lignes if "=" in l and not l.startswith("#")) | os.environ
    return valeurs.get("THIANT_API_URL", "").strip().rstrip("/"), valeurs.get("THIANT_API_KEY", "").strip()


def appeler(chemin, corps=None, reglage=None):
    """Appelle une route et rend sa réponse. La clé part seulement en HTTPS, ou sur cet ordinateur."""
    adresse, cle = reglage or reglages()
    if not adresse:
        sys.exit("THIANT_API_URL est vide : copier .env.example en .env")
    site = urlsplit(adresse)
    if cle and site.scheme != "https" and site.hostname not in SUR_PLACE:
        sys.exit("La clé ne part pas : l'adresse de Thiant doit commencer par https://")
    entetes = {"Accept": "application/json"}
    if cle:
        entetes["Authorization"] = f"Bearer {cle}"
    if corps is not None:
        entetes["Content-Type"] = "application/json"
    requete = urllib.request.Request(adresse + chemin, headers=entetes, data=None if corps is None else json.dumps(corps).encode())
    try:
        with urllib.request.build_opener(SansRenvoi).open(requete, timeout=10) as reponse:
            return json.load(reponse)
    except urllib.error.HTTPError as erreur:
        erreur.close()
        sys.exit(f"Thiant refuse {chemin} : réponse {erreur.code}")
    except urllib.error.URLError as erreur:
        sys.exit(f"Thiant ne répond pas à {adresse} : {erreur.reason}")


if __name__ == "__main__":
    adresse, cle = reglages()
    print(f"{adresse} répond : {appeler('/sante')['etat']}")
    print("Clé d'API : " + ("réglée" if cle else "absente"))

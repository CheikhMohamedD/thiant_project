"""Les règles qui protègent le texte et la clé. Données fictives."""
import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))

import api  # noqa: E402
import depot  # noqa: E402
import thiant  # noqa: E402

ENTETE = "beuyit,hemistiche,calligraphie_page,calligraphie_ligne,imprime_page,imprime_ligne,imprime_cote\n"


class Dossier(unittest.TestCase):
    def setUp(self):
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.racine = Path(temporaire.name)
        self.essai = self.racine / "donnees" / "essai"
        self.essai.mkdir(parents=True)
        (self.essai / "correspondance.csv").write_text(ENTETE + "1,1,2,8,1,10,droite\n")
        (self.essai / "imprime.txt").write_text("essai|1|1|[texte]\n")

    def fiche(self, statut, **plus):
        temoin = {"nature": "essai", "pages": 1, "sha256": "0", "fichier": "sources/essai.pdf"}
        (self.essai / "khassida.json").write_text(json.dumps({
            "id": "essai", "titre": "[Titre]", "titre_statut": "A_VALIDER", "titre_arabe": None,
            "textes": {"imprime": statut}, "temoins": {"imprime": temoin}} | plus))


class Api(Dossier):
    def test_un_texte_non_valide_ne_sort_pas(self):
        for statut in ("ABSENT", "BROUILLON", "A_VALIDER"):
            self.fiche(statut)
            self.assertNotIn("[texte]", json.dumps(api.khassida(self.essai)))

    def test_un_texte_valide_sort_avec_qui_et_quand(self):
        self.fiche("VALIDE", validations={"imprime": {"par": "[Nom]", "date": "2027-01-01"}})
        reponse = api.khassida(self.essai)
        self.assertEqual(reponse["beuyits"][0]["hemistiches"][0]["textes"], {"imprime": "[texte]"})
        self.assertEqual(reponse["validations"]["imprime"]["par"], "[Nom]")

    def test_valide_sans_nom_est_refuse(self):
        for validations in ({}, {"imprime": {"par": "", "date": "2027-01-01"}}, {"imprime": {"par": "[Nom]"}}):
            self.fiche("VALIDE", validations=validations)
            with self.assertRaises(SystemExit):
                api.khassida(self.essai)


class Depot(Dossier):
    def test_refuse_ce_qui_ne_doit_pas_etre_public(self):
        self.fiche("BROUILLON")
        (self.racine / "note.md").write_text("ecrire a quelqu.un" + "@" + "exemple.org")
        (self.racine / "reglage.txt").write_text("THIANT_API_" + "KEY=abcdef123456")
        (self.essai / "essais").mkdir()
        (self.essai / "essais" / "lecture-001.json").write_text("{}")
        fichiers = ["donnees/essai/imprime.txt", "sources/essai.pdf", "docs/images/page.webp", "note.md", "reglage.txt",
                    "docs/police.ttf", "donnees/essai/essais/lecture-001.json"]
        self.assertEqual(len(depot.problemes(fichiers, self.racine)), len(fichiers))

    def test_accepte_un_texte_valide(self):
        self.fiche("VALIDE")
        self.assertEqual(depot.problemes(["donnees/essai/imprime.txt"], self.racine), [])


class Cle(unittest.TestCase):
    def setUp(self):
        self.recus = recus = []

        class Faux(BaseHTTPRequestHandler):
            def do_GET(self):
                recus.append((self.path, self.headers.get("Authorization")))
                self.send_response(302 if self.path == "/renvoi" else 200)
                if self.path == "/renvoi":
                    self.send_header("Location", "/ailleurs")
                self.end_headers()
                self.wfile.write(b'{"etat": "ok"}')

            def log_message(self, *_):
                pass

        serveur = HTTPServer(("127.0.0.1", 0), Faux)
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        self.adresse = f"http://127.0.0.1:{serveur.server_port}"

    def test_la_cle_part_dans_l_entete(self):
        self.assertEqual(thiant.appeler("/sante", reglage=(self.adresse, "essai")), {"etat": "ok"})
        self.assertEqual(self.recus, [("/sante", "Bearer essai")])

    def test_sans_cle_rien_ne_part(self):
        thiant.appeler("/sante", reglage=(self.adresse, ""))
        self.assertEqual(self.recus, [("/sante", None)])

    def test_un_renvoi_n_emporte_pas_la_cle(self):
        with self.assertRaises(SystemExit):
            thiant.appeler("/renvoi", reglage=(self.adresse, "essai"))
        self.assertEqual([chemin for chemin, _ in self.recus], ["/renvoi"])

    def test_pas_de_cle_en_http_vers_l_exterieur(self):
        with self.assertRaises(SystemExit) as arret:
            thiant.appeler("/sante", reglage=("http://thiant.example", "essai"))
        self.assertNotIn("essai", str(arret.exception))


if __name__ == "__main__":
    unittest.main()

"""De l'encre à la police : couleurs, coupures, formes, écriture au clavier. Dessins et mots fictifs."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))

from decouper import Ligne, encre_oubliee  # noqa: E402
from encre import NOIR, ROUGE, etiqueter, separer  # noqa: E402
from formes import a_decouper, couverture, formes  # noqa: E402
from police import Police  # noqa: E402
from translitterer import A_LIRE, translitterer  # noqa: E402

ENCRE, SANG = (45, 45, 45), (200, 60, 90)


def page(largeur=600, hauteur=400):
    image = Image.new("RGB", (largeur, hauteur), (215, 206, 200))
    return image, ImageDraw.Draw(image)


class Encre(unittest.TestCase):
    def test_les_deux_couleurs_se_separent(self):
        image, trait = page()
        trait.rectangle((100, 100, 160, 300), fill=ENCRE)
        trait.rectangle((300, 100, 420, 140), fill=SANG)
        masques = separer(image)
        self.assertTrue(masques[NOIR][200, 130] and not masques[ROUGE][200, 130])
        self.assertTrue(masques[ROUGE][120, 360] and not masques[NOIR][120, 360])
        self.assertFalse(masques[NOIR][20, 20] or masques[ROUGE][20, 20])

    def test_un_morceau_en_u_reste_entier(self):
        masque = np.zeros((40, 60), bool)
        masque[5:30, 5:10] = masque[5:30, 30:35] = masque[25:30, 5:35] = True
        masque[5:10, 50:55] = True
        self.assertEqual(len(np.unique(etiqueter(masque))) - 1, 2)


def mot_fictif():
    """Deux lettres liées par un trait, un point dessous, un signe rouge dessus."""
    image, trait = page()
    trait.rectangle((150, 120, 190, 300), fill=ENCRE)  # la fin, à gauche
    trait.rectangle((150, 260, 400, 300), fill=ENCRE)  # le trait qui lie
    trait.rectangle((370, 200, 400, 300), fill=ENCRE)  # le début, à droite
    trait.ellipse((350, 320, 390, 360), fill=ENCRE)
    trait.rectangle((330, 100, 420, 125), fill=SANG)
    demi = {"page": 1, "bande": [0, 100], "ligne_de_base": 300, "coupes": {"c": [270, 250, 310]}}
    return Ligne(image, demi, 4)


class Decoupe(unittest.TestCase):
    def test_la_coupure_separe_et_se_recouvre(self):
        ligne = mot_fictif()
        (_, debut), (_, fin) = ligne.morceau(385, 250, ["c"]), ligne.morceau(170, 200, ["c"])
        self.assertTrue(debut[250, 385] and not debut[200, 170])
        self.assertTrue(fin[200, 170] and not fin[250, 385])
        self.assertTrue((debut & fin)[280, 270])  # pas de fente entre voisines
        self.assertEqual(ligne.jonction("c")[0], 270)

    def test_l_encre_oubliee_est_signalee(self):
        ligne = mot_fictif()
        ligne.morceau(385, 250, ["c"]), ligne.morceau(170, 200, ["c"])
        self.assertEqual(sorted(c for _, c, *_ in encre_oubliee([ligne])), [NOIR, ROUGE])
        ligne.morceau(370, 340), ligne.morceau(375, 112)
        self.assertEqual(encre_oubliee([ligne]), [])

    def test_une_coupure_penchee_et_une_fente_separent(self):
        image, trait = page()
        trait.rectangle((100, 200, 400, 240), fill=ENCRE)
        trait.ellipse((330, 236, 380, 290), fill=ENCRE)  # un point qui touche son trait
        demi = {"page": 1, "bande": [0, 100], "ligne_de_base": [240, 250], "coupes": {"c": [240, 190, 250, 270]}, "fentes": [[320, 241, 390, 243]]}
        ligne = Ligne(image, demi, 4)
        (_, droite), (_, gauche) = ligne.morceau(380, 220, ["c"]), ligne.morceau(120, 220, ["c"])
        self.assertFalse(droite[220, 120] or gauche[220, 380] or droite[270, 355])
        self.assertTrue(ligne.morceau(355, 270)[1][270, 355])
        self.assertTrue(250 < ligne.jonction("c")[0] < 262)  # au milieu du trait, entre le haut et le bas de la coupure
        self.assertEqual((ligne.base(0), ligne.base(600)), (240, 250))

    def test_un_point_hors_de_l_encre_arrete(self):
        with self.assertRaises(SystemExit):
            mot_fictif().morceau(20, 20)


class Formes(unittest.TestCase):
    def test_la_place_donne_la_forme(self):
        self.assertEqual(formes("بَاب"), [("ب", "debut"), ("ا", "fin"), ("ب", "seul")])
        self.assertEqual(formes("بـاب"), formes("باب"))
        self.assertEqual([f for _, f in formes("ببب")], ["debut", "milieu", "fin"])
        self.assertEqual([f for _, f in formes("بء")], ["seul", "seul"])

    def test_la_couverture_compte_lettres_et_mots(self):
        vers = {(1, 1): "باب", (2, 1): "بب باب"}
        c = couverture(vers, {("ب", "debut"), ("ا", "fin")})
        self.assertEqual((c["lettres"], c["lettres_ecrites"], c["mots"], c["mots_ecrits"]), (8, 5, 3, 0))
        self.assertEqual(a_decouper(vers, [])[-1][1], 1)


class Translitteration(unittest.TestCase):
    # Des mots de dictionnaire, pas des vers.
    def test_les_regles(self):
        for arabe, latin in {"الْبَابُ": "al-bābu", "الشَّمْسُ": "aš-šamsu", "فِي الْبَابِ": "fī l-bābi", "وَالْبَابِ": "wa-l-bābi",
                             "وَالِدٌ": "wālidun", "كِتَابًا": "kitāban", "يَوْمٌ": "yawmun"}.items():
            self.assertEqual(translitterer(arabe), latin)
        self.assertEqual(translitterer("الشَّمْسُ", A_LIRE), "ach-chamsou")


@unittest.skipUnless(shutil.which("potrace") and shutil.which("hb-shape"), "il faut potrace et harfbuzz")
class Clavier(unittest.TestCase):
    def test_le_mot_tape_attache_ses_lettres(self):
        ligne, commun = mot_fictif(), {"base": 300, "hemistiche": 1}
        nu, point = ligne.morceau(385, 250, ["c"])[1], ligne.morceau(370, 340)[1]
        jonction, fatha = ligne.jonction("c"), {"signe": "fatha", "masque": ligne.morceau(375, 112)[1]}
        fin = ligne.morceau(170, 200, ["c"])[1]
        police = Police([commun | {"lettre": "ب", "forme": "debut", "masque": nu | point, "nu": nu, "droite": None, "gauche": jonction, "signes": [fatha]},
                         commun | {"lettre": "ا", "forme": "fin", "masque": fin, "nu": fin, "droite": jonction, "gauche": None, "signes": []}])
        with tempfile.TemporaryDirectory() as temporaire:
            chemin = Path(temporaire) / "essai.ttf"
            police.ecrire(chemin, "Essai", {"rouge": (0.8, 0.2, 0.3, 1), "noir": (0.1, 0.1, 0.1, 1)})

            def taper(texte):
                sortie = subprocess.run(["hb-shape", "-O", "json", chemin, texte], check=True, capture_output=True, text=True).stdout
                return {g["g"]: g for g in json.loads(sortie)}
            mot = taper("بَا")
            self.assertEqual(set(mot), {"uni0628.init", "fatha", "uni0627.fina"})
            self.assertEqual(mot["uni0628.init"]["dy"], mot["uni0627.fina"]["dy"])
            self.assertIn("uni0646.init", taper("نا"))  # composé : la lettre du ba, son point au-dessus
            self.assertIn("uni0628", taper("ب"))        # forme jamais vue : la case vide, pas une autre forme
            self.assertIn(".notdef", taper("س"))

    def test_un_signe_change_de_dessin_sous_certaines_lettres(self):
        def lettre(nom, haut, signe, penche):
            image, trait = page()
            trait.rectangle((200, haut, 260, 300), fill=ENCRE)
            trait.polygon([(200, 340), (260, 340 - penche), (260, 360 - penche), (200, 360)], fill=SANG)
            ligne = Ligne(image, {"page": 1, "bande": [0, 100], "ligne_de_base": 300, "coupes": {}}, 4)
            corps = ligne.morceau(230, 290)[1]
            return {"lettre": nom, "forme": "seul", "base": 300, "masque": corps, "nu": corps, "droite": None, "gauche": None,
                    "signes": [{"signe": signe, "masque": ligne.morceau(230, 350 - penche // 2)[1]}]}
        police = Police([lettre("ا", 120, "kasra", 0), lettre("و", 200, "kasra-penchee", 20)])
        with tempfile.TemporaryDirectory() as temporaire:
            chemin = Path(temporaire) / "essai.ttf"
            police.ecrire(chemin, "Essai", {"rouge": (0.8, 0.2, 0.3, 1), "noir": (0.1, 0.1, 0.1, 1)})
            for texte, attendu in {"اِ": "kasra", "وِ": "kasrapenchee"}.items():
                sortie = subprocess.run(["hb-shape", "-O", "json", chemin, texte], check=True, capture_output=True, text=True).stdout
                self.assertIn(attendu, {g["g"] for g in json.loads(sortie)})


if __name__ == "__main__":
    unittest.main()

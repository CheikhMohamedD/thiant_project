"""Lire une page : le cadre remis à plat, les signes assemblés, le mètre. Données fictives."""
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))

from prosodie import METRES, rime, scander  # noqa: E402
from redresser import HAUTEUR, LARGEUR, redresser  # noqa: E402
from texte_unicode import demi_vers, lignes  # noqa: E402

PIED = "مُسْتَفْعِلُنْ"  # le mot qui sert à nommer ce pied, pas un vers


class MiseAPlat(unittest.TestCase):
    def test_une_page_courbe_redevient_droite(self):
        page = Image.new("RGB", (900, 1400), "#ddd")
        trait = ImageDraw.Draw(page)
        courbe = lambda x: 20 * np.sin(np.pi * (x - 100) / 700)
        for y in (100, 700, 1300):  # haut, un repère au milieu, bas
            trait.line([(x, y + courbe(x)) for x in range(100, 801)], fill="#111", width=4)
        for x in (100, 800):
            trait.line([(x, 100), (x, 1300)], fill="#111", width=4)
        plat, ecart = redresser(page, [[100, 100], [800, 100], [800, 1300], [100, 1300]])
        self.assertEqual(plat.size, (LARGEUR, HAUTEUR))
        self.assertLess(ecart, 2)
        gris = np.asarray(plat.convert("L"))[600:960]
        repere = [int(gris[:, x].argmin()) for x in range(60, LARGEUR - 60, 40)]
        self.assertLess(max(repere) - min(repere), 6)

    def test_sans_cadre_l_outil_s_arrete(self):
        with self.assertRaises(SystemExit):
            redresser(Image.effect_noise((900, 1400), 60).convert("RGB"), [[100, 100], [800, 100], [800, 1300], [100, 1300]])


class Signes(unittest.TestCase):
    # (signe, x, largeur, étirement) : la lecture va de droite à gauche
    def test_les_ecarts_separent_mots_et_moities(self):
        signes = [("ب", 100, 5, 1), ("\u064e", 100, 0, 1), ("ت", 95, 5, 1), ("ث", 81.7, 5, 1), ("ج", 46, 5, 1)]
        self.assertEqual(demi_vers(signes, "essai"), ["بَت ث", "ج"])

    def test_un_ecart_inconnu_arrete(self):
        with self.assertRaises(SystemExit):
            demi_vers([("ب", 100, 5, 1), ("ت", 91, 5, 1)], "essai")

    def test_l_allongement_n_est_pas_transcrit(self):
        self.assertEqual(demi_vers([("ب", 100, 5, 1), ("\u0640", 95, 5, 1), ("ت", 90, 5, 1), ("ج", 55, 5, 1)], "essai")[0], "بت")

    def test_une_voyelle_reste_avec_sa_lettre(self):
        rangees = lignes([("ب", 100, 500, 5, 1), ("\u064e", 100, 512, 0, 1), ("ت", 100, 400, 5, 1)])
        self.assertEqual([len(signes) for _, signes in rangees], [2, 1])


class Prosodie(unittest.TestCase):
    def test_le_rajaz_est_reconnu(self):
        vers = " ".join([PIED] * 3)
        self.assertEqual(scander(vers), "--u-" * 3)
        self.assertTrue(METRES["rajaz"].fullmatch(scander(vers)))

    def test_une_voyelle_ou_un_mot_en_moins_se_voit(self):
        for vers in (" ".join([PIED] * 2), " ".join([PIED, PIED.replace("\u0650", ""), PIED])):
            self.assertFalse(METRES["rajaz"].fullmatch(scander(vers)))

    def test_la_rime_compte_la_voyelle(self):
        self.assertEqual(rime("بَابِ"), rime("بَابِي"))
        self.assertNotEqual(rime("بَابِ"), rime("بَابُ"))


if __name__ == "__main__":
    unittest.main()

"""Automatické testy projektu Prípad dvoch populácií.

Spustenie v PyCharme: pravý klik na testy.py -> Run 'testy'
Alebo z terminálu: python testy.py

Testy nemenia súbory ani výsledky simulátora.
"""

import random
import unittest
from collections import Counter
from itertools import combinations

from simulacia import (
    vytvor_generaciu_nula,
    simuluj_scenar,
    skontroluj_historiu,
)
from analyza import (
    vypocitaj_statistiky,
    vyber_vzorku,
    sleduj_predkov,
    najdi_mrca,
    analyzuj_genealogiu,
)

SCENARE = (
    "izolacia", "obcasna", "premiesanie",
    "rozsirenie_b1", "rozsirenie_b2",
)
SEEDY = {
    "izolacia": 42101,
    "obcasna": 42201,
    "premiesanie": 42301,
    "rozsirenie_b1": 42401,
    "rozsirenie_b2": 42501,
}
POVOLENE_GENERACIE = {
    "izolacia": set(),
    "rozsirenie_b1": {3, 4, 5},
    "rozsirenie_b2": {5},
}


def zoznam_jedincov(populacie):
    return populacie["A"] + populacie["B"]


def migracne_hrany(historia):
    """Vráti migračné hrany ako (generácia, ID rodiča, ID potomka)."""
    vysledok = []
    for generacia, populacie in sorted(historia.items()):
        if generacia == 0:
            continue
        for jedinec in zoznam_jedincov(populacie):
            povod_rodica = jedinec.rodic.split("-")[0]
            if povod_rodica != jedinec.populacia:
                vysledok.append((generacia, jedinec.rodic, jedinec.identifikator))
    return vysledok


def podpis_historie(historia):
    """Všetky údaje vrátane rodičov; slúži na test seedov."""
    return tuple(
        (
            g, p, j.identifikator, j.alela, j.zakladatel, j.rodic
        )
        for g, populacie in sorted(historia.items())
        for p in ("A", "B")
        for j in populacie[p]
    )


class TestPopulacnejGenetiky(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Výpočty iba v pamäti, žiadny zápis do Excelu ani grafov.
        cls.historie = {
            scenar: simuluj_scenar(scenar, pocet_generacii=10, seed=SEEDY[scenar])
            for scenar in SCENARE
        }

    def test_01_generacia_nula(self):
        """Správny začiatok: 8 červených A a 8 modrých B."""
        p = vytvor_generaciu_nula()
        self.assertEqual(len(p["A"]), 8)
        self.assertEqual(len(p["B"]), 8)
        for nazov, alela in (("A", "cervena"), ("B", "modra")):
            for cislo, j in enumerate(p[nazov], 1):
                self.assertEqual(j.identifikator, f"{nazov}-0-{cislo}")
                self.assertEqual(j.alela, alela)
                self.assertEqual(j.zakladatel, f"{nazov}{cislo}")
                self.assertIsNone(j.rodic)

    def test_02_pocty_a_identifikatory(self):
        """11 generácií, v každej 8+8 a jedinečné ID."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                self.assertEqual(sorted(historia), list(range(11)))
                ids = []
                for g, populacie in historia.items():
                    for p in ("A", "B"):
                        self.assertEqual(len(populacie[p]), 8)
                        for i, j in enumerate(populacie[p], 1):
                            self.assertEqual(j.identifikator, f"{p}-{g}-{i}")
                            self.assertEqual(j.populacia, p)
                            self.assertEqual(j.generacia, g)
                            ids.append(j.identifikator)
                self.assertEqual(len(ids), 176)
                self.assertEqual(len(set(ids)), 176)

    def test_03_rodicia_a_dedenie(self):
        """Každý potomok má práve jedného existujúceho rodiča z g-1."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                self.assertTrue(skontroluj_historiu(historia))
                for g in range(1, 11):
                    rodicia = {
                        j.identifikator: j
                        for j in zoznam_jedincov(historia[g - 1])
                    }
                    for j in zoznam_jedincov(historia[g]):
                        self.assertIn(j.rodic, rodicia)
                        rodic = rodicia[j.rodic]
                        self.assertEqual(j.alela, rodic.alela)
                        self.assertEqual(j.zakladatel, rodic.zakladatel)

    def test_04_pravidla_migracie(self):
        """Izolácia bez migrácie; B1 len g3–5; B2 len g5."""
        for scenar, povolene in POVOLENE_GENERACIE.items():
            with self.subTest(scenar=scenar):
                for g, _, _ in migracne_hrany(self.historie[scenar]):
                    self.assertIn(g, povolene)
        # Test pravidiel priamo na rozhodovacej funkcii, nie iba náhodných behov.
        from scenare import vyber_rodicovsku_populaciu
        for scenar, aktivne in (("rozsirenie_b1", {3, 4, 5}),
                                ("rozsirenie_b2", {5})):
            for g in range(1, 11):
                if g not in aktivne:
                    for p in ("A", "B"):
                        for seed in range(30):
                            povod = vyber_rodicovsku_populaciu(
                                p, scenar, random.Random(seed), generacia=g
                            )
                            self.assertEqual(povod, p)

    def test_05_frekvencie_a_rozdiel(self):
        """Frekvencie aj D(t) sú matematicky správne."""
        for scenar, historia in self.historie.items():
            for g, populacie in historia.items():
                with self.subTest(scenar=scenar, generacia=g):
                    s = vypocitaj_statistiky(populacie)
                    pa = sum(j.alela == "cervena" for j in populacie["A"]) / 8
                    pb = sum(j.alela == "cervena" for j in populacie["B"]) / 8
                    self.assertAlmostEqual(s["A"]["frekvencia_cervenej"], pa)
                    self.assertAlmostEqual(s["B"]["frekvencia_cervenej"], pb)
                    self.assertAlmostEqual(s["rozdiel_frekvencii"], abs(pa - pb))
                    self.assertTrue(0 <= pa <= 1)
                    self.assertTrue(0 <= pb <= 1)
                    self.assertTrue(0 <= s["rozdiel_frekvencii"] <= 1)

    def test_06_zakladatelske_linie(self):
        """Počty zodpovedajú množinám; celkový počet nemôže narásť."""
        for scenar, historia in self.historie.items():
            predosly_pocet = 16
            for g, populacie in historia.items():
                with self.subTest(scenar=scenar, generacia=g):
                    s = vypocitaj_statistiky(populacie)
                    a = {j.zakladatel for j in populacie["A"]}
                    b = {j.zakladatel for j in populacie["B"]}
                    self.assertEqual(s["A"]["pocet_zakladatelov"], len(a))
                    self.assertEqual(s["B"]["pocet_zakladatelov"], len(b))
                    self.assertEqual(s["zakladatelia_spolu"], len(a | b))
                    self.assertLessEqual(len(a | b), predosly_pocet)
                    predosly_pocet = len(a | b)

    def test_07_seed_reprodukovatelnost(self):
        """Ten istý scenár a seed vytvoria úplne rovnakú históriu."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                druha = simuluj_scenar(scenar, 10, SEEDY[scenar])
                self.assertEqual(podpis_historie(historia), podpis_historie(druha))

    def test_08_genealogicka_vzorka(self):
        """Štyria rôzni jedinci (dvaja z A, dvaja z B) v generácii 10."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                genealogia = analyzuj_genealogiu(historia, seed=SEEDY[scenar] + 100000)
                vzorka = genealogia["vzorka"]
                self.assertEqual(set(vzorka), {"a1", "a2", "b1", "b2"})
                self.assertEqual(len({j.identifikator for j in vzorka.values()}), 4)
                for oznacenie, j in vzorka.items():
                    self.assertEqual(j.generacia, 10)
                    self.assertEqual(j.populacia, oznacenie[0].upper())

    def test_09_genealogicke_linie(self):
        """Každá línia má generácie 0–10 a správne prepojenia."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                genealogia = analyzuj_genealogiu(historia, seed=SEEDY[scenar] + 100000)
                for oznacenie, linia in genealogia["linie"].items():
                    self.assertEqual(set(linia), set(range(11)))
                    self.assertEqual(linia[10].identifikator,
                                     genealogia["vzorka"][oznacenie].identifikator)
                    for g in range(1, 11):
                        self.assertEqual(linia[g].rodic, linia[g - 1].identifikator)

    def test_10_mrca_dvojic(self):
        """MRCA šiestich dvojíc je naozaj najmladší spoločný predok."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                gen = analyzuj_genealogiu(historia, seed=SEEDY[scenar] + 100000)
                self.assertEqual(len(gen["mrca_dvojice"]), 6)
                for (a, b), vysledok in gen["mrca_dvojice"].items():
                    linia_a = gen["linie"][a]
                    linia_b = gen["linie"][b]
                    spolocne = [g for g in range(11)
                                if linia_a[g].identifikator == linia_b[g].identifikator]
                    if not spolocne:
                        self.assertIsNone(vysledok)
                    else:
                        najblizsia_gen = max(spolocne)
                        self.assertIsNotNone(vysledok)
                        self.assertEqual(vysledok["id"], linia_a[najblizsia_gen].identifikator)
                        self.assertEqual(vysledok["generacia"], najblizsia_gen)
                        self.assertEqual(vysledok["cas"], 10 - najblizsia_gen)

    def test_11_mrca_stvorice(self):
        """MRCA štvorice existuje iba pri spoločnom ID vo všetkých 4 líniách."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                gen = analyzuj_genealogiu(historia, seed=SEEDY[scenar] + 100000)
                linie = list(gen["linie"].values())
                spolocne = [g for g in range(11)
                            if len({linia[g].identifikator for linia in linie}) == 1]
                vysledok = gen["mrca_stvorica"]
                if not spolocne:
                    self.assertIsNone(vysledok)
                else:
                    g = max(spolocne)
                    self.assertIsNotNone(vysledok)
                    self.assertEqual(vysledok["generacia"], g)
                    self.assertEqual(vysledok["id"], linie[0][g].identifikator)
                    self.assertEqual(vysledok["cas"], 10 - g)

    def test_12_migracie_v_genealogii(self):
        """Migrácie v štyroch líniách počítame po jedinečných hranách."""
        for scenar, historia in self.historie.items():
            with self.subTest(scenar=scenar):
                gen = analyzuj_genealogiu(historia, seed=SEEDY[scenar] + 100000)
                udalosti = set()
                for linia in gen["linie"].values():
                    for g in range(1, 11):
                        rodic = linia[g - 1]
                        potomok = linia[g]
                        if rodic.populacia != potomok.populacia:
                            udalosti.add((rodic.identifikator, potomok.identifikator))
                self.assertEqual(gen["pocet_migracii"], len(udalosti))

    def test_13_kontrolne_vysledky_povodnych_scenarov(self):
        """Kontrola známych výsledkov: rozšírenie nezmenilo základné scenáre."""
        referencie = {
            "izolacia": (1.0, 0.0, 1.0, 2),
            "obcasna": (0.875, 0.25, 0.625, 2),
            "premiesanie": (1.0, 1.0, 0.0, 3),
        }
        for scenar, (pa, pb, d, zak) in referencie.items():
            with self.subTest(scenar=scenar):
                s = vypocitaj_statistiky(self.historie[scenar][10])
                self.assertEqual(s["A"]["frekvencia_cervenej"], pa)
                self.assertEqual(s["B"]["frekvencia_cervenej"], pb)
                self.assertEqual(s["rozdiel_frekvencii"], d)
                self.assertEqual(s["zakladatelia_spolu"], zak)

    def test_14_kontrolne_vysledky_rozsirenia_b(self):
        """Kontrola konzolou potvrdených B1/B2 výsledkov, opakovanie 1."""
        referencie = {
            "rozsirenie_b1": (1.0, 0.0, 1.0, 2, 7),
            "rozsirenie_b2": (0.75, 0.625, 0.125, 4, 7),
        }
        for scenar, (pa, pb, d, zak, migracie) in referencie.items():
            with self.subTest(scenar=scenar):
                s = vypocitaj_statistiky(self.historie[scenar][10])
                self.assertEqual(s["A"]["frekvencia_cervenej"], pa)
                self.assertEqual(s["B"]["frekvencia_cervenej"], pb)
                self.assertEqual(s["rozdiel_frekvencii"], d)
                self.assertEqual(s["zakladatelia_spolu"], zak)
                self.assertEqual(len(migracne_hrany(self.historie[scenar])), migracie)


if __name__ == "__main__":
    unittest.main(verbosity=2)

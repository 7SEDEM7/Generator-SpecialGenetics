
import random
from itertools import combinations


# ============================================================
# 1. VÝPOČET POPULAČNÝCH ŠTATISTÍK
# ============================================================

def vypocitaj_statistiky(populacie):
    """
    Vypočíta:
    - počet a frekvenciu červenej alely v A a B,
    - počet zakladateľských línií v A a B,
    - celkový počet rôznych zakladateľov,
    - rozdiel frekvencií D(t).
    """

    vysledky = {}
    vsetci_zakladatelia = set()

    for nazov in ("A", "B"):

        jedince = populacie[nazov]

        pocet_cervenych = sum(
            1 for jedinec in jedince
            if jedinec.alela == "cervena"
        )

        frekvencia = pocet_cervenych / len(jedince)

        zakladatelia = {
            jedinec.zakladatel
            for jedinec in jedince
        }

        vsetci_zakladatelia.update(zakladatelia)

        vysledky[nazov] = {
            "pocet_cervenych": pocet_cervenych,
            "frekvencia_cervenej": frekvencia,
            "pocet_zakladatelov": len(zakladatelia)
        }

    vysledky["zakladatelia_spolu"] = len(vsetci_zakladatelia)

    vysledky["rozdiel_frekvencii"] = abs(
        vysledky["A"]["frekvencia_cervenej"]
        - vysledky["B"]["frekvencia_cervenej"]
    )

    return vysledky


# ============================================================
# 2. VÝBER ŠTYROCH JEDINCOV
# ============================================================

def vyber_vzorku(historia, rng):
    """
    Z poslednej generácie vyberie:
    - dvoch rôznych jedincov z A,
    - dvoch rôznych jedincov z B.
    """

    posledna_generacia = max(historia)
    populacie = historia[posledna_generacia]

    vyber_a = rng.sample(populacie["A"], 2)
    vyber_b = rng.sample(populacie["B"], 2)

    return {
        "a1": vyber_a[0],
        "a2": vyber_a[1],
        "b1": vyber_b[0],
        "b2": vyber_b[1]
    }


# ============================================================
# 3. SPÄTNÉ SLEDOVANIE PREDKOV
# ============================================================

def sleduj_predkov(historia, jedinec):
    """
    Sleduje rodičov jedinca až po generáciu 0.

    Výstup:
    {generacia: jedinec}
    """

    index = {}

    for generacia, populacie in historia.items():
        index[generacia] = {
            osoba.identifikator: osoba
            for skupina in populacie.values()
            for osoba in skupina
        }

    linia = {}
    aktualny = jedinec

    while True:

        linia[aktualny.generacia] = aktualny

        if aktualny.generacia == 0:
            break

        generacia_rodica = aktualny.generacia - 1
        identifikator_rodica = aktualny.rodic

        if identifikator_rodica not in index[generacia_rodica]:
            raise ValueError(
                f"Rodič {identifikator_rodica} neexistuje."
            )

        aktualny = index[generacia_rodica][
            identifikator_rodica
        ]

    return linia


# ============================================================
# 4. VÝPOČET MRCA
# ============================================================

def najdi_mrca(linie):
    """
    Nájde najbližšieho spoločného predka
    dvoch alebo viacerých línií.

    Vráti:
    - identifikátor MRCA,
    - generáciu,
    - populáciu,
    - čas k MRCA.

    Ak sa línie nespoja, vráti None.
    """

    spolocne_generacie = set(linie[0])

    for linia in linie[1:]:
        spolocne_generacie &= set(linia)

    for generacia in sorted(
        spolocne_generacie,
        reverse=True
    ):

        jedinci = [
            linia[generacia]
            for linia in linie
        ]

        identifikatory = {
            jedinec.identifikator
            for jedinec in jedinci
        }

        if len(identifikatory) == 1:

            predok = jedinci[0]
            generacia_vzorky = max(linie[0])

            return {
                "id": predok.identifikator,
                "generacia": generacia,
                "populacia": predok.populacia,
                "cas": generacia_vzorky - generacia
            }

    return None


# ============================================================
# 5. POČÍTANIE MIGRÁCIÍ V GENEALÓGII
# ============================================================

def spocitaj_migracie(linie):
    """
    Spočíta jedinečné migračné udalosti
    na genealogických vetvách.

    Spoločné vetvy sa počítajú iba raz.
    """

    migracne_hrany = set()

    for linia in linie:

        for generacia in sorted(
            linia,
            reverse=True
        ):

            if generacia == 0:
                continue

            potomok = linia[generacia]
            rodic = linia[generacia - 1]

            if potomok.populacia != rodic.populacia:
                migracne_hrany.add(
                    (
                        potomok.identifikator,
                        rodic.identifikator
                    )
                )

    return len(migracne_hrany)


# ============================================================
# 6. KOMPLETNÁ GENEALOGICKÁ ANALÝZA
# ============================================================

def analyzuj_genealogiu(historia, seed=1000):
    """
    Vyberie štyroch jedincov z poslednej generácie.

    Vypočíta:
    - genealogické línie,
    - MRCA šiestich dvojíc,
    - MRCA celej štvorice,
    - počet migračných udalostí.
    """

    rng = random.Random(seed)

    vzorka = vyber_vzorku(historia, rng)

    linie = {
        oznacenie: sleduj_predkov(historia, jedinec)
        for oznacenie, jedinec in vzorka.items()
    }

    vysledky_dvojic = {}

    for prvy, druhy in combinations(
        ("a1", "a2", "b1", "b2"), 2
    ):

        vysledky_dvojic[(prvy, druhy)] = najdi_mrca(
            [linie[prvy], linie[druhy]]
        )

    mrca_stvorice = najdi_mrca(
        list(linie.values())
    )

    pocet_migracii = spocitaj_migracie(
        list(linie.values())
    )

    return {
        "seed_vzorky": seed,
        "vzorka": vzorka,
        "linie": linie,
        "mrca_dvojice": vysledky_dvojic,
        "mrca_stvorica": mrca_stvorice,
        "pocet_migracii": pocet_migracii
    }

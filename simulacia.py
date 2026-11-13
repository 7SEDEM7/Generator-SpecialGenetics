import random
from dataclasses import dataclass
from typing import Optional

from scenare import vyber_rodicovsku_populaciu


# ============================================================
# 1. DEFINÍCIA JEDINCA
# ============================================================

@dataclass(frozen=True)
class Jedinec:
    """
    Reprezentuje jedného haploidného jedinca.

    Každý jedinec má:
    - unikátny identifikátor v rámci simulácie,
    - populáciu A alebo B,
    - číslo generácie,
    - poradové číslo,
    - alelu (červenú alebo modrú),
    - označenie pôvodného zakladateľa,
    - identifikátor rodiča.
    """

    identifikator: str
    populacia: str
    generacia: int
    poradove_cislo: int
    alela: str
    zakladatel: str
    rodic: Optional[str] = None


# ============================================================
# 2. VYTVORENIE GENERÁCIE 0
# ============================================================

def vytvor_generaciu_nula():
    """
    Vytvorí dve počiatočné populácie.

    Populácia A:
    - 8 jedincov
    - červená alela
    - zakladatelia A1 až A8

    Populácia B:
    - 8 jedincov
    - modrá alela
    - zakladatelia B1 až B8
    """

    populacie = {"A": [], "B": []}

    for populacia, alela in [
        ("A", "cervena"),
        ("B", "modra")
    ]:

        for cislo in range(1, 9):
            jedinec = Jedinec(
                identifikator=f"{populacia}-0-{cislo}",
                populacia=populacia,
                generacia=0,
                poradove_cislo=cislo,
                alela=alela,
                zakladatel=f"{populacia}{cislo}",
                rodic=None
            )

            populacie[populacia].append(jedinec)

    return populacie


# ============================================================
# 3. VYTVORENIE ĎALŠEJ GENERÁCIE
# ============================================================

def vytvor_dalsiu_generaciu(
        populacie,
        generacia,
        rng=None,
        scenar="izolacia"
):
    """
    Vytvorí novú generáciu podľa vybraného scenára.

    Postup:
    1. Určí rodičovskú populáciu.
    2. Náhodne vyberie rodiča s vrátením.
    3. Vytvorí potomka.
    4. Skopíruje alelu a zakladateľské označenie.
    5. Uloží identifikátor rodiča.

    V každej populácii vznikne 8 potomkov.
    """

    if rng is None:
        rng = random.Random()

    nove_populacie = {"A": [], "B": []}

    for populacia_potomka in ("A", "B"):

        for cislo in range(1, 9):
            # 1. Výber rodičovskej populácie
            # Zohľadňuje scenár aj práve vytváranú generáciu
            populacia_rodica = vyber_rodicovsku_populaciu(
                populacia_potomka=populacia_potomka,
                scenar=scenar,
                rng=rng,
                generacia=generacia
            )

            # 2. Náhodný výber rodiča s vrátením
            rodic = rng.choice(
                populacie[populacia_rodica]
            )

            # 3. Vytvorenie potomka
            potomok = Jedinec(
                identifikator=(
                    f"{populacia_potomka}-{generacia}-{cislo}"
                ),
                populacia=populacia_potomka,
                generacia=generacia,
                poradove_cislo=cislo,
                alela=rodic.alela,
                zakladatel=rodic.zakladatel,
                rodic=rodic.identifikator
            )

            # 4. Pridanie potomka do novej populácie
            nove_populacie[populacia_potomka].append(
                potomok
            )

    return nove_populacie


# ============================================================
# 4. SIMULÁCIA CELÉHO SCENÁRA
# ============================================================

def simuluj_scenar(
        scenar,
        pocet_generacii=10,
        seed=42
):
    """
    Spustí simuláciu vybraného scenára.

    Podporované scenáre:
    - izolacia
    - obcasna
    - premiesanie

    Každá simulácia začína generáciou 0.

    História obsahuje všetky generácie od 0
    až po zadaný počet generácií.
    """

    if pocet_generacii < 0:
        raise ValueError(
            "Počet generácií nesmie byť záporný."
        )

    rng = random.Random(seed)

    # Vytvorenie počiatočných populácií
    populacie = vytvor_generaciu_nula()

    # Uchovanie generácie 0
    historia = {0: populacie}

    # Vytvorenie generácií 1 až 10
    for generacia in range(
            1, pocet_generacii + 1
    ):
        populacie = vytvor_dalsiu_generaciu(
            populacie=populacie,
            generacia=generacia,
            rng=rng,
            scenar=scenar
        )

        historia[generacia] = populacie

    return historia


# ============================================================
# 5. PÔVODNÁ FUNKCIA PRE IZOLÁCIU
# ============================================================

def simuluj_izolaciu(
        pocet_generacii=10,
        seed=42
):
    """
    Pomocná funkcia pre scenár izolácie (m = 0).
    """

    return simuluj_scenar(
        scenar="izolacia",
        pocet_generacii=pocet_generacii,
        seed=seed
    )


# ============================================================
# 6. KONTROLA SPRÁVNOSTI SIMULÁCIE
# ============================================================

def skontroluj_historiu(historia):
    """
    Kontroluje:
    - počet jedincov,
    - správnosť identifikátorov,
    - existenciu rodiča,
    - generáciu rodiča,
    - dedenie alely,
    - dedenie zakladateľského označenia.
    """

    for generacia, populacie in historia.items():

        # V základných scenároch je N = 8
        assert len(populacie["A"]) == 8
        assert len(populacie["B"]) == 8

        for nazov in ("A", "B"):

            for cislo, jedinec in enumerate(
                    populacie[nazov],
                    start=1
            ):

                # Kontrola identifikátora
                assert jedinec.identifikator == (
                    f"{nazov}-{generacia}-{cislo}"
                )

                assert jedinec.populacia == nazov
                assert jedinec.generacia == generacia
                assert jedinec.poradove_cislo == cislo

                # Zakladatelia nemajú rodičov
                if generacia == 0:
                    assert jedinec.rodic is None
                    assert jedinec.zakladatel == (
                        f"{nazov}{cislo}"
                    )
                    continue

                # Vyhľadanie rodiča v predchádzajúcej generácii
                predchadzajuca = historia[generacia - 1]

                rodicia = {
                    r.identifikator: r
                    for skupina in predchadzajuca.values()
                    for r in skupina
                }

                # Kontrola existencie rodiča
                assert jedinec.rodic in rodicia

                rodic = rodicia[jedinec.rodic]

                # Kontrola generácie rodiča
                assert rodic.generacia == generacia - 1

                # Kontrola dedenia
                assert jedinec.alela == rodic.alela
                assert (
                        jedinec.zakladatel == rodic.zakladatel
                )

    return True


"""
Pravidlá migrácie pre základné scenáre a rozšírenie B.
"""


def vyber_rodicovsku_populaciu(
    populacia_potomka, scenar, rng, generacia=None
):
    """
    Určí rodičovskú populáciu jedného potomka.

    generacia = generácia, ktorá sa práve vytvára.
    """

    if populacia_potomka not in ("A", "B"):
        raise ValueError("Neznáma populácia.")

    druha_populacia = (
        "B" if populacia_potomka == "A" else "A"
    )

    # Pôvodný scenár 1: izolácia
    if scenar == "izolacia":
        return populacia_potomka

    # Pôvodný scenár 2: migrácia m = 1/6
    elif scenar == "obcasna":
        if rng.randint(1, 6) == 6:
            return druha_populacia
        return populacia_potomka

    # Pôvodný scenár 3: úplné premiešanie
    elif scenar == "premiesanie":
        return "A" if rng.randint(0, 1) == 0 else "B"

    # Rozšírenie B1:
    # m = 1/6 pri tvorbe generácií 3, 4, 5
    elif scenar == "rozsirenie_b1":

        if generacia is None:
            raise ValueError("Chýba číslo generácie.")

        if generacia in (3, 4, 5):
            if rng.randint(1, 6) == 6:
                return druha_populacia

        return populacia_potomka

    # Rozšírenie B2:
    # m = 1/2 iba pri tvorbe generácie 5
    elif scenar == "rozsirenie_b2":

        if generacia is None:
            raise ValueError("Chýba číslo generácie.")

        if generacia == 5:
            return "A" if rng.randint(0, 1) == 0 else "B"

        return populacia_potomka

    else:
        raise ValueError(f"Neznámy scenár: {scenar}")

"""
Prípad dvoch populácií – grafy.

Pre každú simuláciu vytvorí:
1. Vývoj frekvencií alel
2. Vývoj zakladateľských línií
3. Genealógiu vybranej štvorice
4. Úplnú genealógiu všetkých jedincov

V genealogických stromoch:
- generácia 0 je hore,
- posledná generácia je dole,
- migrácie sú červené prerušované čiary.
"""

from pathlib import Path
from collections import defaultdict
from statistics import mean

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from analyza import vypocitaj_statistiky

# ============================================================
# 1. NASTAVENIA A FARBY
# ============================================================


NAZVY_SCENAROV = {
    "izolacia": "Izolácia (m = 0)",
    "obcasna": "Občasná migrácia (m = 1/6)",
    "premiesanie": "Úplné premiešanie (m = 1/2)",

    # ROZŠÍRENIE B – NAČASOVANIE MIGRÁCIE
    "rozsirenie_b1": (
        "Rozšírenie B1 – m = 1/6, generácie 3–5"
    ),

    "rozsirenie_b2": (
        "Rozšírenie B2 – m = 1/2, generácia 5"
    )
}

MODRA = "#3478B8"
ZELENA = "#269179"
CERVENA = "#D65B5B"
TMAVA = "#233349"
SEDA = "#A5B1BD"
ZLATA = "#D8A43B"


def priecinok_grafov():
    cesta = (
            Path(__file__).resolve().parent
            / "vysledky"
            / "grafy"
    )
    cesta.mkdir(parents=True, exist_ok=True)
    return cesta


def vzhlad_grafu(ax, nadpis, podnadpis):
    ax.set_title(
        nadpis,
        loc="left",
        fontsize=16,
        fontweight="bold",
        color=TMAVA,
        pad=30
    )

    ax.text(
        0, 1.015,
        podnadpis,
        transform=ax.transAxes,
        fontsize=10,
        color="#627487",
        va="bottom"
    )

    ax.set_facecolor("white")

    for okraj in ("top", "right", "left"):
        ax.spines[okraj].set_visible(False)

    ax.spines["bottom"].set_color("#CFD8E2")
    ax.tick_params(length=0, colors="#526579", pad=8)

    ax.grid(
        axis="y",
        color="#E4EAF0",
        linewidth=0.8
    )

    ax.set_axisbelow(True)


def uloz_graf(fig, cesta):
    fig.savefig(
        cesta,
        dpi=220,
        bbox_inches="tight",
        facecolor="white"
    )
    plt.close(fig)
    return cesta


# ============================================================
# 2. PRÍPRAVA ŠTATISTICKÝCH ÚDAJOV
# ============================================================

def priprav_udaje(historia):
    udaje = {
        "generacie": [],
        "pa": [],
        "pb": [],
        "rozdiely": [],
        "zakladatelia_a": [],
        "zakladatelia_b": [],
        "zakladatelia_spolu": []
    }

    for generacia, populacie in sorted(historia.items()):
        s = vypocitaj_statistiky(populacie)

        udaje["generacie"].append(generacia)
        udaje["pa"].append(
            s["A"]["frekvencia_cervenej"]
        )
        udaje["pb"].append(
            s["B"]["frekvencia_cervenej"]
        )
        udaje["rozdiely"].append(
            s["rozdiel_frekvencii"]
        )
        udaje["zakladatelia_a"].append(
            s["A"]["pocet_zakladatelov"]
        )
        udaje["zakladatelia_b"].append(
            s["B"]["pocet_zakladatelov"]
        )
        udaje["zakladatelia_spolu"].append(
            s["zakladatelia_spolu"]
        )

    return udaje


# ============================================================
# 3. GRAF FREKVENCIÍ ALEL
# ============================================================

def graf_frekvencii(historia, scenar, opakovanie, priecinok):
    u = priprav_udaje(historia)
    fig, ax = plt.subplots(figsize=(11, 6.4))

    vzhlad_grafu(
        ax,
        "Vývoj frekvencií alel",
        f"{NAZVY_SCENAROV.get(scenar, scenar)} "
        f"| opakovanie {opakovanie}"
    )

    krivky = [
        ("pa", CERVENA, "o", "pA(t) – populácia A", "-"),
        ("pb", MODRA, "s", "pB(t) – populácia B", "-"),
        ("rozdiely", TMAVA, "^", "D(t) – rozdiel", "--")
    ]

    for kluc, farba, znacka, nazov, styl in krivky:
        ax.plot(
            u["generacie"],
            u[kluc],
            color=farba,
            marker=znacka,
            linestyle=styl,
            linewidth=2.4,
            markersize=6,
            label=nazov
        )

    ax.set_xticks(u["generacie"])
    ax.set_ylim(-0.05, 1.08)
    ax.set_xlabel("Generácia")
    ax.set_ylabel("Frekvencia / genetický rozdiel")

    ax.legend(frameon=False)
    fig.tight_layout(pad=2.3)

    cesta = priecinok / (
        f"{scenar}_opakovanie_{opakovanie}_frekvencie.png"
    )

    return uloz_graf(fig, cesta)


# ============================================================
# 4. GRAF ZAKLADATEĽSKÝCH LÍNIÍ
# ============================================================

def graf_zakladatelov(historia, scenar, opakovanie, priecinok):
    u = priprav_udaje(historia)
    fig, ax = plt.subplots(figsize=(11, 6.4))

    vzhlad_grafu(
        ax,
        "Pretrvávanie zakladateľských línií",
        f"{NAZVY_SCENAROV.get(scenar, scenar)} "
        f"| opakovanie {opakovanie}"
    )

    krivky = [
        ("zakladatelia_a", MODRA, "o", "Populácia A"),
        ("zakladatelia_b", ZELENA, "s", "Populácia B"),
        (
            "zakladatelia_spolu",
            TMAVA,
            "^",
            "Celý systém – jedinečné línie"
        )
    ]

    for kluc, farba, znacka, nazov in krivky:
        ax.plot(
            u["generacie"],
            u[kluc],
            color=farba,
            marker=znacka,
            linewidth=2.4,
            markersize=6,
            label=nazov
        )

    ax.set_xticks(u["generacie"])
    ax.set_yticks(range(0, 17, 2))
    ax.set_ylim(0, 17)

    ax.set_xlabel("Generácia")
    ax.set_ylabel("Počet zakladateľských línií")

    ax.legend(frameon=False)
    fig.tight_layout(pad=2.3)

    cesta = priecinok / (
        f"{scenar}_opakovanie_{opakovanie}_zakladatelia.png"
    )

    return uloz_graf(fig, cesta)


# ============================================================
# 5. LEGENDA PRE GENEALOGICKÉ STROMY
# ============================================================

def legenda_genealogie(uplna=False):
    legenda = [
        Line2D(
            [0], [0],
            marker="o",
            linestyle="none",
            color=MODRA,
            markersize=8,
            label="Populácia A"
        ),
        Line2D(
            [0], [0],
            marker="s",
            linestyle="none",
            color=ZELENA,
            markersize=8,
            label="Populácia B"
        ),
        Line2D(
            [0], [0],
            color=SEDA,
            linewidth=2,
            label="Rodičovské spojenie"
        ),
        Line2D(
            [0], [0],
            color=CERVENA,
            linestyle="--",
            linewidth=2,
            label="Migrácia"
        )
    ]

    if uplna:
        legenda.append(
            Line2D(
                [0], [0],
                marker="x",
                linestyle="none",
                color=TMAVA,
                markersize=8,
                label="Jedinec bez potomkov"
            )
        )

        legenda.append(
            Line2D(
                [0], [0],
                marker="o",
                linestyle="none",
                markerfacecolor="none",
                markeredgecolor=ZLATA,
                markeredgewidth=2,
                markersize=11,
                label="Zakladateľ s prežívajúcou líniou"
            )
        )

    return legenda


# ============================================================
# 6. GENEALÓGIA VYBRANEJ ŠTVORICE
# ============================================================

def graf_genealogie(genealogia, scenar, opakovanie, priecinok):
    """
    Spätná genealógia a1, a2, b1, b2.

    Spoločné vetvy sa vykreslia iba raz.
    Generácia 0 je hore.
    """

    vzorka = genealogia["vzorka"]
    linie = genealogia["linie"]

    koncove_x = {
        "a1": 1.5,
        "a2": 3.7,
        "b1": 6.3,
        "b2": 8.5
    }

    uzly = {}
    hrany = set()

    predkovia_pre = defaultdict(set)
    potomkovia = defaultdict(set)

    for oznacenie, linia in linie.items():

        for generacia, jedinec in linia.items():

            ident = jedinec.identifikator
            uzly[ident] = jedinec
            predkovia_pre[ident].add(oznacenie)

            if generacia > 0:
                rodic_id = linia[
                    generacia - 1
                    ].identifikator

                hrany.add((rodic_id, ident))
                potomkovia[rodic_id].add(ident)

    # Pozície predkov podľa potomkov
    pozicie = {}

    for ident, skupina in predkovia_pre.items():
        pozicie[ident] = mean(
            koncove_x[oznacenie]
            for oznacenie in skupina
        )

    # Oddelenie prekrývajúcich sa uzlov
    for generacia in sorted(
            {j.generacia for j in uzly.values()}
    ):

        ids = sorted(
            (
                ident for ident, j in uzly.items()
                if j.generacia == generacia
            ),
            key=lambda ident: (pozicie[ident], ident)
        )

        for i in range(1, len(ids)):
            if pozicie[ids[i]] - pozicie[ids[i - 1]] < 0.22:
                pozicie[ids[i]] = pozicie[ids[i - 1]] + 0.22

    fig, ax = plt.subplots(figsize=(12, 9))

    vzhlad_grafu(
        ax,
        "Genealógia vybranej štvorice",
        f"{NAZVY_SCENAROV.get(scenar, scenar)} "
        f"| opakovanie {opakovanie}"
    )

    # Rodičovské väzby a migrácie
    for rodic_id, potomok_id in sorted(hrany):
        rodic = uzly[rodic_id]
        potomok = uzly[potomok_id]

        migracia = rodic.populacia != potomok.populacia

        ax.plot(
            [pozicie[rodic_id], pozicie[potomok_id]],
            [rodic.generacia, potomok.generacia],
            color=CERVENA if migracia else SEDA,
            linestyle="--" if migracia else "-",
            linewidth=2.3 if migracia else 1.8,
            zorder=1
        )

    # Jedinci a miesta koalescencie
    for ident, jedinec in uzly.items():

        koalescencia = len(potomkovia[ident]) >= 2

        farba = MODRA if jedinec.populacia == "A" else ZELENA
        znacka = "o" if jedinec.populacia == "A" else "s"

        ax.scatter(
            pozicie[ident],
            jedinec.generacia,
            s=125 if koalescencia else 53,
            marker=znacka,
            color=farba,
            edgecolors="white",
            linewidths=1,
            zorder=3
        )

        if koalescencia:
            ax.annotate(
                ident,
                (pozicie[ident], jedinec.generacia),
                xytext=(8, 5),
                textcoords="offset points",
                fontsize=8,
                fontweight="bold",
                color=TMAVA
            )

        if jedinec.generacia == 0:
            ax.annotate(
                jedinec.zakladatel,
                (pozicie[ident], 0),
                xytext=(0, 12),
                textcoords="offset points",
                ha="center",
                fontsize=9,
                color=TMAVA
            )

    for oznacenie, jedinec in vzorka.items():
        ax.annotate(
            f"{oznacenie} | {jedinec.identifikator}",
            (
                pozicie[jedinec.identifikator],
                jedinec.generacia
            ),
            xytext=(0, -17),
            textcoords="offset points",
            ha="center",
            fontsize=9,
            fontweight="bold",
            color=TMAVA
        )

    posledna = max(j.generacia for j in uzly.values())

    ax.set_xlim(0.4, 9.7)
    ax.set_ylim(posledna + 0.8, -0.85)

    ax.set_yticks(range(0, posledna + 1))
    ax.set_xticks([])

    ax.set_ylabel(
        "Generácia (predkovia hore, potomkovia dole)"
    )

    mrca = genealogia["mrca_stvorica"]

    if mrca is None:
        popis = "MRCA štvorice: nenájdený"
    else:
        popis = (
            f"MRCA štvorice: {mrca['id']} "
            f"| čas: {mrca['cas']} generácií"
        )

    ax.text(
        0.01,
        -0.085,
        (
            f"{popis} | "
            f"Migrácie: {genealogia['pocet_migracii']}"
        ),
        transform=ax.transAxes,
        fontsize=10,
        color=TMAVA
    )

    ax.legend(
        handles=legenda_genealogie(),
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=2,
        frameon=False,
        fontsize=9
    )

    fig.subplots_adjust(
        top=0.87,
        bottom=0.24,
        left=0.10,
        right=0.96
    )

    cesta = priecinok / (
        f"{scenar}_opakovanie_{opakovanie}_genealogia.png"
    )

    return uloz_graf(fig, cesta)


# ============================================================
# 7. ÚPLNÁ POPULAČNÁ GENEALÓGIA – VYLEPŠENÁ
# ============================================================

def graf_uplnej_genealogie(
        historia, scenar, opakovanie, priecinok
):
    """
    Zobrazuje všetkých jedincov simulácie.

    - Generácia 0 hore.
    - Posledná generácia dole.
    - Populácia A vľavo, B vpravo.
    - Rozmiestnenie podľa rodičov a potomkov.
    - Migrácie červenou prerušovanou čiarou.
    - Krížiky označujú jedincov bez potomkov.
    - Zlatý obrys označuje zakladateľov,
      ktorých línie prežili do poslednej generácie.
    """

    generacie = sorted(historia)
    posledna = max(generacie)

    uzly = {}
    skupiny = {}
    pozicie = {}

    deti = defaultdict(list)
    hrany = []

    # --------------------------------------------------------
    # 7.1 VŠETCI JEDINCI
    # --------------------------------------------------------

    for generacia in generacie:

        for populacia in ("A", "B"):

            ids = []

            for jedinec in historia[generacia][populacia]:

                ident = jedinec.identifikator

                if ident in uzly:
                    raise ValueError(
                        f"Duplicitné ID jedinca: {ident}"
                    )

                uzly[ident] = jedinec
                ids.append(ident)

            skupiny[(generacia, populacia)] = ids

    # --------------------------------------------------------
    # 7.2 RODIČOVSKÉ VZŤAHY A MIGRÁCIE
    # --------------------------------------------------------

    pocet_migracii = 0

    for jedinec in uzly.values():

        if jedinec.generacia == generacie[0]:
            continue

        rodic_id = jedinec.rodic

        if rodic_id not in uzly:
            raise ValueError(
                f"Chýba rodič jedinca "
                f"{jedinec.identifikator}: {rodic_id}"
            )

        rodic = uzly[rodic_id]

        if rodic.generacia != jedinec.generacia - 1:
            raise ValueError(
                f"Rodič {rodic_id} nie je "
                f"z predchádzajúcej generácie."
            )

        migracia = rodic.populacia != jedinec.populacia

        if migracia:
            pocet_migracii += 1

        deti[rodic_id].append(jedinec.identifikator)

        hrany.append((
            rodic_id,
            jedinec.identifikator,
            migracia
        ))

    # --------------------------------------------------------
    # 7.3 VODOROVNÉ POZÍCIE JEDINCOV
    # --------------------------------------------------------

    def nastav_pozicie(generacia, populacia):

        ids = skupiny[(generacia, populacia)]

        stred = 4.5 if populacia == "A" else 16.5
        pocet = len(ids)

        if pocet == 0:
            return

        rozostup = min(
            0.90,
            7.0 / max(1, pocet - 1)
        )

        for poradie, ident in enumerate(ids):
            x = (
                    stred
                    + (poradie - (pocet - 1) / 2) * rozostup
            )

            pozicie[ident] = (x, generacia)

    for generacia in generacie:
        for populacia in ("A", "B"):
            nastav_pozicie(generacia, populacia)

    # --------------------------------------------------------
    # 7.4 INTELIGENTNEJŠIE ROZMIESTNENIE
    # --------------------------------------------------------

    # Viaceré priechody zhora nadol a zdola nahor.
    # Usporiadanie využíva polohu rodičov a potomkov.
    # Cieľom je obmedziť zbytočné kríženie vetiev.

    for _ in range(6):

        # Zhora nadol – zoradenie podľa rodičov
        for generacia in generacie[1:]:

            for populacia in ("A", "B"):
                ids = skupiny[(generacia, populacia)]

                ids.sort(
                    key=lambda ident: (
                        pozicie[uzly[ident].rodic][0],
                        pozicie[ident][0],
                        ident
                    )
                )

                nastav_pozicie(generacia, populacia)

        # Zdola nahor – zoradenie podľa potomkov
        for generacia in reversed(generacie[:-1]):

            for populacia in ("A", "B"):
                ids = skupiny[(generacia, populacia)]

                ids.sort(
                    key=lambda ident: (
                        mean(
                            pozicie[dieta][0]
                            for dieta in deti[ident]
                        )
                        if deti[ident]
                        else pozicie[ident][0],
                        pozicie[ident][0],
                        ident
                    )
                )

                nastav_pozicie(generacia, populacia)

    # --------------------------------------------------------
    # 7.5 PREŽÍVAJÚCE ZAKLADATEĽSKÉ LÍNIE
    # --------------------------------------------------------

    prezivajuce_linie = {
        jedinec.zakladatel
        for populacia in ("A", "B")
        for jedinec in historia[posledna][populacia]
    }

    # --------------------------------------------------------
    # 7.6 VYTVORENIE GRAFU
    # --------------------------------------------------------

    fig, ax = plt.subplots(figsize=(18, 11))

    vzhlad_grafu(
        ax,
        "Úplná populačná genealógia",
        f"{NAZVY_SCENAROV.get(scenar, scenar)} "
        f"| opakovanie {opakovanie}"
    )

    # Farebné oblasti populácií
    ax.axvspan(
        0.3, 8.7,
        color=MODRA,
        alpha=0.045,
        zorder=0
    )

    ax.axvspan(
        12.3, 20.7,
        color=ZELENA,
        alpha=0.045,
        zorder=0
    )

    ax.axvline(
        10.5,
        color="#DDE5EC",
        linewidth=1
    )

    # --------------------------------------------------------
    # 7.7 RODIČOVSKÉ SPOJENIA
    # --------------------------------------------------------

    # Najskôr sivé spojenia, potom migrácie.
    for rodic_id, potomok_id, migracia in sorted(
            hrany,
            key=lambda hrana: hrana[2]
    ):
        xr, yr = pozicie[rodic_id]
        xp, yp = pozicie[potomok_id]

        ax.plot(
            [xr, xp],
            [yr, yp],
            color=CERVENA if migracia else "#B5C1CD",
            linestyle="--" if migracia else "-",
            linewidth=1.5 if migracia else 0.85,
            alpha=0.83 if migracia else 0.55,
            zorder=2 if migracia else 1
        )

    # --------------------------------------------------------
    # 7.8 JEDINCI A UKONČENÉ VETVY
    # --------------------------------------------------------

    ukoncene_vetvy = 0

    for ident, jedinec in uzly.items():

        x, y = pozicie[ident]

        farba = (
            MODRA if jedinec.populacia == "A"
            else ZELENA
        )

        znacka = (
            "o" if jedinec.populacia == "A"
            else "s"
        )

        prezivajuci_zakladatel = (
                jedinec.generacia == generacie[0]
                and jedinec.zakladatel in prezivajuce_linie
        )

        # Zlatý obrys pre prežívajúcu líniu
        if prezivajuci_zakladatel:
            ax.scatter(
                x, y,
                s=185,
                marker="o",
                facecolors="none",
                edgecolors=ZLATA,
                linewidths=2.3,
                zorder=4
            )

        # Jedinec
        ax.scatter(
            x, y,
            s=57,
            marker=znacka,
            color=farba,
            edgecolors="white",
            linewidths=0.7,
            zorder=5
        )

        # Jedinec nemá potomkov v ďalšej generácii
        if (
                jedinec.generacia < posledna
                and not deti[ident]
        ):
            ukoncene_vetvy += 1

            ax.scatter(
                x, y,
                s=80,
                marker="x",
                color=TMAVA,
                linewidths=1.5,
                zorder=6
            )

        # Zakladateľské označenie
        if jedinec.generacia == generacie[0]:
            ax.annotate(
                jedinec.zakladatel,
                (x, y),
                xytext=(0, 13),
                textcoords="offset points",
                fontsize=7.5,
                ha="center",
                color=TMAVA
            )

    # --------------------------------------------------------
    # 7.9 POPISY A OSI
    # --------------------------------------------------------

    ax.text(
        4.5, -0.75,
        "POPULÁCIA A",
        color=MODRA,
        ha="center",
        fontsize=12,
        fontweight="bold"
    )

    ax.text(
        16.5, -0.75,
        "POPULÁCIA B",
        color=ZELENA,
        ha="center",
        fontsize=12,
        fontweight="bold"
    )

    ax.set_xlim(0, 21)

    # Zakladatelia hore, potomkovia dole
    ax.set_ylim(posledna + 0.65, -1.15)

    ax.set_xticks([])
    ax.set_yticks(generacie)

    ax.set_ylabel(
        "Generácia (zakladatelia hore, potomkovia dole)"
    )

    # --------------------------------------------------------
    # 7.10 SÚHRN A LEGENDA
    # --------------------------------------------------------

    ax.text(
        0.5,
        -0.065,
        (
            f"Jedinci: {len(uzly)} | "
            f"Rodičovské väzby: {len(hrany)} | "
            f"Migrácie: {pocet_migracii} | "
            f"Bez potomkov: {ukoncene_vetvy} | "
            f"Prežívajúce zakladateľské línie: "
            f"{len(prezivajuce_linie)}"
        ),
        transform=ax.transAxes,
        ha="center",
        fontsize=9.5,
        color=TMAVA
    )

    ax.legend(
        handles=legenda_genealogie(uplna=True),
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=3,
        frameon=False,
        fontsize=9
    )

    fig.subplots_adjust(
        left=0.075,
        right=0.97,
        top=0.88,
        bottom=0.24
    )

    # --------------------------------------------------------
    # 7.11 ULOŽENIE
    # --------------------------------------------------------

    cesta = priecinok / (
        f"{scenar}_opakovanie_{opakovanie}"
        f"_uplna_genealogia.png"
    )

    return uloz_graf(fig, cesta)


# ============================================================
# 8. AUTOMATICKÉ VYTVORENIE VŠETKÝCH OBRÁZKOV
# ============================================================

def vytvor_vsetky_grafy(vsetky_vysledky):
    priecinok = priecinok_grafov()
    ulozene = []

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():
        historia = zaznam["historia"]

        ulozene.append(
            graf_frekvencii(
                historia,
                scenar,
                opakovanie,
                priecinok
            )
        )

        ulozene.append(
            graf_zakladatelov(
                historia,
                scenar,
                opakovanie,
                priecinok
            )
        )

    return ulozene


def vytvor_vsetky_genealogie(vsetky_vysledky):
    priecinok = priecinok_grafov()
    ulozene = []

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():
        ulozene.append(
            graf_genealogie(
                zaznam["genealogia"],
                scenar,
                opakovanie,
                priecinok
            )
        )

    return ulozene


def vytvor_vsetky_uplne_genealogie(vsetky_vysledky):
    priecinok = priecinok_grafov()
    ulozene = []

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():
        ulozene.append(
            graf_uplnej_genealogie(
                zaznam["historia"],
                scenar,
                opakovanie,
                priecinok
            )
        )

    return ulozene


# ============================================================
# 9. POROVNANIE ROZŠÍRENIA B
# ============================================================

def je_migracia_v_grafe(jedinec):
    """Určí, či ide o migračnú udalosť."""
    if jedinec.rodic is None:
        return False

    populacia_rodica = jedinec.rodic.split("-")[0]
    return populacia_rodica != jedinec.populacia


def priprav_udaje_rozsirenia_b(vsetky_vysledky):
    """
    Pripraví údaje pre varianty B1 a B2.

    Pre každý scenár a opakovanie uloží:
    - generácie
    - D(t)
    - počet zakladateľov spolu
    - počet migrácií v každej generácii
    """

    data = {
        "rozsirenie_b1": {},
        "rozsirenie_b2": {}
    }

    for (scenar, opakovanie), zaznam in sorted(vsetky_vysledky.items()):

        if scenar not in data:
            continue

        historia = zaznam["historia"]

        generacie = []
        rozdiely = []
        zakladatelia_spolu = []
        migracie = []

        for generacia, populacie in sorted(historia.items()):

            s = vypocitaj_statistiky(populacie)

            generacie.append(generacia)
            rozdiely.append(s["rozdiel_frekvencii"])
            zakladatelia_spolu.append(s["zakladatelia_spolu"])

            if generacia == 0:
                migracie.append(0)
            else:
                pocet_migracii = sum(
                    1
                    for populacia in ("A", "B")
                    for jedinec in populacie[populacia]
                    if je_migracia_v_grafe(jedinec)
                )
                migracie.append(pocet_migracii)

        data[scenar][opakovanie] = {
            "generacie": generacie,
            "rozdiely": rozdiely,
            "zakladatelia_spolu": zakladatelia_spolu,
            "migracie": migracie
        }

    return data


def vytvor_porovnavaci_graf_rozsirenia_b(vsetky_vysledky):
    """
    Vytvorí jeden spoločný obrázok pre rozšírenie B.

    Obsahuje 3 panely:
    1. D(t)
    2. zakladateľské línie
    3. migrácie podľa generácie
    """

    data = priprav_udaje_rozsirenia_b(vsetky_vysledky)

    # Ak rozšírenie B ešte neexistuje, nič negenerujeme
    if (
            not data["rozsirenie_b1"]
            and not data["rozsirenie_b2"]
    ):
        return None

    priecinok = priecinok_grafov()

    fig, axes = plt.subplots(
        3, 1,
        figsize=(13, 15),
        sharex=True
    )

    fig.suptitle(
        "Porovnanie rozšírenia B – načasovanie migrácie",
        fontsize=18,
        fontweight="bold",
        color=TMAVA,
        y=0.98
    )

    scenare_info = {
        "rozsirenie_b1": {
            "farba": MODRA,
            "nazov": "B1 – m = 1/6 v generáciách 3–5"
        },
        "rozsirenie_b2": {
            "farba": ZELENA,
            "nazov": "B2 – m = 1/2 iba v generácii 5"
        }
    }

    # --------------------------------------------------------
    # PANEL 1 – D(t)
    # --------------------------------------------------------

    vzhlad_grafu(
        axes[0],
        "Genetický rozdiel medzi populáciami",
        "Vývoj D(t) v oboch variantoch rozšírenia B"
    )

    # --------------------------------------------------------
    # PANEL 2 – ZAKLADATELIA
    # --------------------------------------------------------

    vzhlad_grafu(
        axes[1],
        "Pretrvávanie zakladateľských línií",
        "Počet jedinečných zakladateľov v celom systéme"
    )

    # --------------------------------------------------------
    # PANEL 3 – MIGRÁCIE
    # --------------------------------------------------------

    vzhlad_grafu(
        axes[2],
        "Migračné udalosti podľa generácie",
        "Kontrola rozdielu medzi rozloženou a jednorazovou migráciou"
    )

    # Pomocné štýly opakovaní
    styly_opakovani = {
        1: "--",
        2: ":"
    }

    markery_opakovani = {
        1: "o",
        2: "s"
    }

    # Vykreslenie opakovaní + priemerov
    for scenar in ("rozsirenie_b1", "rozsirenie_b2"):

        zaznamy = data[scenar]

        if not zaznamy:
            continue

        farba = scenare_info[scenar]["farba"]
        nazov = scenare_info[scenar]["nazov"]

        opakovania = sorted(zaznamy)
        generacie = zaznamy[opakovania[0]]["generacie"]

        # Jednotlivé opakovania
        for opakovanie in opakovania:
            z = zaznamy[opakovanie]

            axes[0].plot(
                z["generacie"],
                z["rozdiely"],
                color=farba,
                linestyle=styly_opakovani.get(opakovanie, "--"),
                marker=markery_opakovani.get(opakovanie, "o"),
                linewidth=1.8,
                markersize=4.5,
                alpha=0.55,
                label=f"{nazov} | opakovanie {opakovanie}"
            )

            axes[1].plot(
                z["generacie"],
                z["zakladatelia_spolu"],
                color=farba,
                linestyle=styly_opakovani.get(opakovanie, "--"),
                marker=markery_opakovani.get(opakovanie, "o"),
                linewidth=1.8,
                markersize=4.5,
                alpha=0.55
            )

            axes[2].plot(
                z["generacie"],
                z["migracie"],
                color=farba,
                linestyle=styly_opakovani.get(opakovanie, "--"),
                marker=markery_opakovani.get(opakovanie, "o"),
                linewidth=1.8,
                markersize=4.5,
                alpha=0.55
            )

        # Priemery cez opakovania
        priemer_rozdielov = [
            mean(
                zaznamy[op]["rozdiely"][i]
                for op in opakovania
            )
            for i in range(len(generacie))
        ]

        priemer_zakladatelov = [
            mean(
                zaznamy[op]["zakladatelia_spolu"][i]
                for op in opakovania
            )
            for i in range(len(generacie))
        ]

        priemer_migracii = [
            mean(
                zaznamy[op]["migracie"][i]
                for op in opakovania
            )
            for i in range(len(generacie))
        ]

        axes[0].plot(
            generacie,
            priemer_rozdielov,
            color=farba,
            linewidth=3.2,
            marker="o",
            markersize=6,
            label=f"{nazov} – priemer"
        )

        axes[1].plot(
            generacie,
            priemer_zakladatelov,
            color=farba,
            linewidth=3.2,
            marker="o",
            markersize=6,
            label=f"{nazov} – priemer"
        )

        axes[2].plot(
            generacie,
            priemer_migracii,
            color=farba,
            linewidth=3.2,
            marker="o",
            markersize=6,
            label=f"{nazov} – priemer"
        )

    # Zvislé zvýraznenie migračných okien
    for ax in axes:
        # B1: generácie 3–5
        ax.axvspan(2.5, 5.5, color=MODRA, alpha=0.05)
        # B2: generácia 5
        ax.axvspan(4.5, 5.5, color=ZELENA, alpha=0.05)

    # Osi
    axes[0].set_ylabel("D(t)")
    axes[0].set_ylim(-0.05, 1.08)

    axes[1].set_ylabel("Zakladatelia spolu")
    axes[1].set_ylim(0, 17)
    axes[1].set_yticks(range(0, 17, 2))

    axes[2].set_ylabel("Počet migrácií")
    axes[2].set_xlabel("Generácia")
    axes[2].set_ylim(bottom=-0.2)

    axes[2].set_xticks(range(0, 11))

    # Jedna spoločná legenda
    handles, labels = axes[0].get_legend_handles_labels()

    # --------------------------------------------------------
    # LEGENDA A SPODNÁ ČASŤ GRAFU
    # --------------------------------------------------------

    fig.text(
        0.5,
        0.12,
        (
            "Modré zvýraznenie: migrácia B1 v generáciách 3–5. "
            "Zelené zvýraznenie: migrácia B2 v generácii 5."
        ),
        ha="center",
        fontsize=9,
        color=TMAVA
    )

    fig.legend(
        handles,
        labels,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.035),
        ncol=2,
        frameon=False,
        fontsize=8.5
    )

    fig.subplots_adjust(
        top=0.92,
        bottom=0.23,
        left=0.10,
        right=0.97,
        hspace=0.42
    )

    cesta = priecinok / "porovnanie_rozsirenia_b.png"

    return uloz_graf(fig, cesta)

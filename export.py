
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from analyza import vypocitaj_statistiky


# ============================================================
# 1. POMOCNÉ FUNKCIE
# ============================================================

def vsetci_jedinci(populacie):
    """Vráti všetkých jedincov z populácií A a B."""
    return populacie["A"] + populacie["B"]


def je_migracia(jedinec):
    """Overí, či rodič pochádza z druhej populácie."""
    if jedinec.rodic is None:
        return False

    populacia_rodica = jedinec.rodic.split("-")[0]
    return populacia_rodica != jedinec.populacia


def uprav_harok(harok):
    """
    Naformátuje hárok.
    Každý hárok sa formátuje iba raz.
    """

    harok.freeze_panes = "A2"

    for bunka in harok[1]:
        bunka.fill = PatternFill(
            fill_type="solid",
            fgColor="17365D"
        )
        bunka.font = Font(
            bold=True,
            color="FFFFFF"
        )
        bunka.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # Šírky stĺpcov
    for stlpec in harok.columns:
        pismeno = get_column_letter(stlpec[0].column)

        sirka = max(
            len(str(bunka.value))
            if bunka.value is not None else 0
            for bunka in stlpec
        )

        harok.column_dimensions[pismeno].width = min(
            max(sirka + 3, 12),
            45
        )

    # Excel tabuľka sa pridáva iba raz
    if harok.max_row > 1 and not harok.tables:
        tabulka = Table(
            displayName="Tabulka_" + harok.title,
            ref=harok.dimensions
        )

        tabulka.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )

        harok.add_table(tabulka)


# ============================================================
# 2. HÁROK S NÁVODOM
# ============================================================

def vytvor_navod(wb):
    """Vytvorí vysvetlenie modelu a výsledkov."""

    ws = wb.create_sheet("NAVOD_A_METODIKA", 0)

    ws.append(["OBLASŤ", "POJEM", "VYSVETLENIE"])

    vysvetlivky = [
        ("PROJEKT", "Názov",
         "Prípad dvoch populácií – špeciálna genetika 3"),

        ("PROJEKT", "Cieľ",
         "Skúmanie migrácie, genetického driftu, "
         "frekvencií alel a genealogických línií."),

        ("MODEL", "Populácie",
         "Dve populácie označené A a B."),

        ("MODEL", "Veľkosť populácie",
         "8 haploidných jedincov v každej populácii."),

        ("MODEL", "Generácie",
         "Počiatočná generácia 0 a generácie 1 až 10."),

        ("MODEL", "Počiatočný stav",
         "Populácia A: 8 červených jedincov. "
         "Populácia B: 8 modrých jedincov."),

        ("MODEL", "Výber rodiča",
         "Rovnomerne náhodný výber s vrátením."),

        ("MODEL", "Dedenie",
         "Potomok preberá alelu a označenie zakladateľa "
         "od jedného konkrétneho rodiča."),

        ("SCENÁR", "Izolácia",
         "m = 0. Rodič vždy pochádza z populácie potomka."),

        ("SCENÁR", "Občasná migrácia",
         "m = 1/6. Pri hode 6 sa vyberá rodič "
         "z druhej populácie."),

        ("SCENÁR", "Úplné premiešanie",
         "m = 1/2. Rodičovská populácia A alebo B "
         "sa určuje náhodne s rovnakou pravdepodobnosťou."),

        ("ROZŠÍRENIE B", "Variant B1",
         "m = 1/6 iba pri tvorbe generácií 3, 4 a 5; "
         "vo všetkých ostatných generáciách m = 0."),

        ("ROZŠÍRENIE B", "Variant B2",
         "m = 1/2 iba pri tvorbe generácie 5; "
         "vo všetkých ostatných generáciách m = 0."),

        ("ROZŠÍRENIE B", "Očakávané migrácie",
         "V oboch variantoch E[M] = 8: "
         "B1 = 3 × 16 × 1/6 a B2 = 1 × 16 × 1/2. "
         "Skutočný počet je náhodný."),

        ("ROZŠÍRENIE B", "Význam porovnania",
         "Porovnáva sa rozložená a jednorazová migrácia "
         "pri rovnakom očakávanom celkovom počte udalostí."),

        ("IDENTIFIKÁCIA", "ID jedinca",
         "Populácia-generácia-poradové číslo, napr. A-3-5."),

        ("IDENTIFIKÁCIA", "ID rodiča",
         "Identifikátor rodiča z predchádzajúcej generácie."),

        ("IDENTIFIKÁCIA", "Zakladateľ",
         "Pôvodná línia A1 až A8 alebo B1 až B8."),

        ("IDENTIFIKÁCIA", "Migrácia",
         "Áno, keď rodič a potomok patria "
         "do rôznych populácií."),

        ("VÝPOČTY", "pA(t)",
         "Počet červených alel v A / počet jedincov v A."),

        ("VÝPOČTY", "pB(t)",
         "Počet červených alel v B / počet jedincov v B."),

        ("VÝPOČTY", "D(t)",
         "Absolútny rozdiel |pA(t) - pB(t)|."),

        ("VÝPOČTY", "Zakladatelia A/B",
         "Počet rôznych zakladateľských označení "
         "v príslušnej populácii."),

        ("VÝPOČTY", "Zakladatelia spolu",
         "Počet jedinečných označení v celom systéme. "
         "Zakladateľ v oboch populáciách sa počíta iba raz."),

        ("VÝPOČTY", "Genetický drift",
         "Náhodné zmeny genetického zastúpenia "
         "v dôsledku náhodného výberu rodičov."),

        ("REPRODUKOVATEĽNOSŤ", "Seed",
         "Nastavenie generátora náhodných čísel "
         "na zopakovanie simulácie."),

        ("REPRODUKOVATEĽNOSŤ", "Opakovanie",
         "Samostatná simulácia začínajúca v generácii 0."),

        ("HÁROK", "PREHLAD",
         "Konečné výsledky jednotlivých simulácií."),

        ("HÁROK", "JEDINCE",
         "Identifikátory jedincov, rodičov, alely, "
         "zakladatelia a migrácie."),

        ("HÁROK", "FREKVENCIE",
         "Vývoj počtu červených alel, pA, pB a D(t)."),

        ("HÁROK", "ZAKLADATELIA",
         "Počty zakladateľských línií počas generácií."),

        ("HÁROK", "MIGRACIE",
         "Všetky zaznamenané migračné udalosti."),

        ("HÁROK", "POROVNANIE_B",
         "Porovnanie B1 a B2 vrátane počtov migrácií "
         "v každej generácii, frekvencií, zakladateľov "
         "a nájdených MRCA."),

        ("HÁROK", "INTERPRETACIA_VYSLEDKOV",
         "Automatické komentáre k výsledkom simulácií."),

        ("INTERPRETÁCIA", "Upozornenie",
         "Rovnaké frekvencie alel neznamenajú "
         "automaticky rovnaké genealogické vzťahy."),

        ("INTERPRETÁCIA", "Obmedzenie",
         "Dve opakovania každého scenára nestačia "
         "na silné všeobecné štatistické závery.")
    ]

    for riadok in vysvetlivky:
        ws.append(riadok)

    return ws


# ============================================================
# 3. HÁROK S INTERPRETÁCIOU
# ============================================================

def vytvor_interpretaciu(wb, vsetky_vysledky):
    """Vytvorí komentáre podľa nameraných výsledkov."""

    ws = wb.create_sheet("INTERPRETACIA_VYSLEDKOV")

    ws.append([
        "Scenár",
        "Opakovanie",
        "Frekvencia alel",
        "Rozdiel D(t)",
        "Zakladateľské línie",
        "Biologická interpretácia"
    ])

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():

        historia = zaznam["historia"]

        zaciatok = vypocitaj_statistiky(historia[0])
        koniec = vypocitaj_statistiky(historia[max(historia)])

        pa0 = zaciatok["A"]["frekvencia_cervenej"]
        pb0 = zaciatok["B"]["frekvencia_cervenej"]
        pa10 = koniec["A"]["frekvencia_cervenej"]
        pb10 = koniec["B"]["frekvencia_cervenej"]

        d0 = zaciatok["rozdiel_frekvencii"]
        d10 = koniec["rozdiel_frekvencii"]

        zak0 = zaciatok["zakladatelia_spolu"]
        zak10 = koniec["zakladatelia_spolu"]

        stratene_linie = zak0 - zak10

        frekvencie_text = (
            f"pA: {pa0:.3f} -> {pa10:.3f}; "
            f"pB: {pb0:.3f} -> {pb10:.3f}"
        )

        rozdiel_text = (
            f"D(0) = {d0:.3f}; D(10) = {d10:.3f}"
        )

        zakladatelia_text = (
            f"Zakladatelia: {zak0} -> {zak10}; "
            f"zaniklo {stratene_linie} línií."
        )

        if scenar == "izolacia":
            interpretacia = (
                "Pri izolácii sa farebné alely medzi populáciami "
                "neprenášajú. Zakladateľské línie však môžu "
                "zanikať vplyvom genetického driftu."
            )

        elif scenar == "obcasna":
            interpretacia = (
                "Občasná migrácia umožňuje tok génov "
                "medzi populáciami. Výsledky ovplyvňuje "
                "migrácia aj genetický drift."
            )

        elif scenar == "premiesanie":
            interpretacia = (
                "Úplné premiešanie umožňuje častú výmenu "
                "genetického materiálu. Populácie sa môžu "
                "stať podobnejšími, no drift stále prebieha."
            )

        elif scenar == "rozsirenie_b1":
            interpretacia = (
                "Rozšírenie B1: migrácia m = 1/6 bola povolená "
                "pri tvorbe generácií 3, 4 a 5, inak m = 0. "
                "Výsledok ovplyvnila časovo rozložená migrácia "
                "a náhodný genetický drift."
            )

        elif scenar == "rozsirenie_b2":
            interpretacia = (
                "Rozšírenie B2: migrácia m = 1/2 bola povolená "
                "iba pri tvorbe generácie 5, inak m = 0. "
                "Výsledok ovplyvnila jednorazová intenzívna "
                "migrácia a náhodný genetický drift."
            )

        else:
            interpretacia = (
                "Výsledky závisia od migračných pravidiel."
            )

        if pa10 == 1.0 and pb10 == 1.0:
            interpretacia += (
                " V generácii 10 je červená alela "
                "fixovaná v celom systéme."
            )

        elif pa10 == 0.0 and pb10 == 0.0:
            interpretacia += (
                " V generácii 10 je modrá alela "
                "fixovaná v celom systéme."
            )

        if d10 == 0:
            interpretacia += (
                " Frekvencie červenej alely "
                "sú v oboch populáciách rovnaké."
            )

        interpretacia += (
            f" Z pôvodných {zak0} zakladateľských "
            f"línií zaniklo {stratene_linie}."
        )

        ws.append([
            scenar,
            opakovanie,
            frekvencie_text,
            rozdiel_text,
            zakladatelia_text,
            interpretacia
        ])

    return ws


# ============================================================
# 4. POROVNANIE ROZŠÍRENIA B
# ============================================================

def vytvor_porovnanie_b(wb, vsetky_vysledky):
    """
    Vytvorí hárok porovnávajúci B1 a B2.
    Kontroluje povolené generácie migrácie.
    """

    ws = wb.create_sheet("POROVNANIE_B")

    ws.append([
        "Variant",
        "Opakovanie",
        "Seed",
        "Migračné generácie",
        "m počas migrácie",
        "Očakávané migrácie",
        "Skutočné migrácie",
        "Migrácie gen. 1",
        "Migrácie gen. 2",
        "Migrácie gen. 3",
        "Migrácie gen. 4",
        "Migrácie gen. 5",
        "Migrácie gen. 6",
        "Migrácie gen. 7",
        "Migrácie gen. 8",
        "Migrácie gen. 9",
        "Migrácie gen. 10",
        "pA(10)",
        "pB(10)",
        "D(10)",
        "Zakladatelia spolu (10)",
        "MRCA A–B dvojice (zo 4)",
        "MRCA štvorice – ID",
        "Čas k MRCA štvorice",
        "Migrácie v genealógii štvorice"
    ])

    pravidla = {
        "rozsirenie_b1": ({3, 4, 5}, "3, 4, 5", "1/6"),
        "rozsirenie_b2": ({5}, "5", "1/2")
    }

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():

        if scenar not in pravidla:
            continue

        povolene, popis_generacii, m_text = pravidla[scenar]

        historia = zaznam["historia"]
        genealogia = zaznam["genealogia"]

        posledna = max(historia)

        statistiky = vypocitaj_statistiky(
            historia[posledna]
        )

        # Skutočné počty migrácií podľa generácie
        migracie_podla_generacie = {
            g: 0 for g in range(1, 11)
        }

        for generacia, populacie in sorted(historia.items()):

            for jedinec in vsetci_jedinci(populacie):

                if not je_migracia(jedinec):
                    continue

                # Kontrola, či migrácia nastala
                # v povolenej generácii
                if generacia not in povolene:

                    raise ValueError(
                        f"Migrácia mimo povolenej generácie: "
                        f"{scenar}, opakovanie {opakovanie}, "
                        f"generácia {generacia}, "
                        f"jedinec {jedinec.identifikator}"
                    )

                migracie_podla_generacie[generacia] += 1

        pocet_migracii = sum(
            migracie_podla_generacie.values()
        )

        # Počet medzipopulačných dvojíc s MRCA.
        # Spolu existujú štyri dvojice:
        # a1-b1, a1-b2, a2-b1, a2-b2.

        medzipopulacne_mrca = sum(
            1
            for (prvy, druhy), mrca in (
                genealogia["mrca_dvojice"].items()
            )
            if prvy[0].lower() != druhy[0].lower()
            and mrca is not None
        )

        mrca_stvorice = genealogia["mrca_stvorica"]

        ws.append([
            scenar,
            opakovanie,
            zaznam["seed"],
            popis_generacii,
            m_text,
            8,
            pocet_migracii,

            *(
                migracie_podla_generacie[g]
                for g in range(1, 11)
            ),

            statistiky["A"]["frekvencia_cervenej"],
            statistiky["B"]["frekvencia_cervenej"],
            statistiky["rozdiel_frekvencii"],
            statistiky["zakladatelia_spolu"],
            medzipopulacne_mrca,

            mrca_stvorice["id"]
            if mrca_stvorice else None,

            mrca_stvorice["cas"]
            if mrca_stvorice else None,

            genealogia["pocet_migracii"]
        ])

    return ws


# ============================================================
# 5. HLAVNÝ EXCEL EXPORT
# ============================================================

def exportuj_excel(vsetky_vysledky):
    """Uloží všetky simulácie do jedného Excel súboru."""

    wb = Workbook()

    prehlad = wb.active
    prehlad.title = "PREHLAD"

    jedince = wb.create_sheet("JEDINCE")
    frekvencie = wb.create_sheet("FREKVENCIE")
    zakladatelia = wb.create_sheet("ZAKLADATELIA")
    migracie = wb.create_sheet("MIGRACIE")

    prehlad.append([
        "Scenár",
        "Opakovanie",
        "Seed",
        "Generácií",
        "pA(10)",
        "pB(10)",
        "D(10)",
        "Zakladatelia spolu"
    ])

    jedince.append([
        "Scenár",
        "Opakovanie",
        "Generácia",
        "Populácia",
        "ID jedinca",
        "ID rodiča",
        "Alela",
        "Zakladateľ",
        "Migrácia"
    ])

    frekvencie.append([
        "Scenár",
        "Opakovanie",
        "Generácia",
        "Červené A",
        "Počet A",
        "pA",
        "Červené B",
        "Počet B",
        "pB",
        "D(t)"
    ])

    zakladatelia.append([
        "Scenár",
        "Opakovanie",
        "Generácia",
        "Zakladatelia A",
        "Zakladatelia B",
        "Zakladatelia spolu"
    ])

    migracie.append([
        "Scenár",
        "Opakovanie",
        "Generácia",
        "ID potomka",
        "Populácia potomka",
        "ID rodiča",
        "Populácia rodiča",
        "Alela",
        "Zakladateľ"
    ])

    # --------------------------------------------------------
    # ÚDAJE VŠETKÝCH SIMULÁCIÍ
    # --------------------------------------------------------

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():

        historia = zaznam["historia"]
        seed = zaznam["seed"]

        posledna_generacia = max(historia)

        for generacia, populacie in sorted(historia.items()):

            s = vypocitaj_statistiky(populacie)

            frekvencie.append([
                scenar,
                opakovanie,
                generacia,
                s["A"]["pocet_cervenych"],
                len(populacie["A"]),
                s["A"]["frekvencia_cervenej"],
                s["B"]["pocet_cervenych"],
                len(populacie["B"]),
                s["B"]["frekvencia_cervenej"],
                s["rozdiel_frekvencii"]
            ])

            zakladatelia.append([
                scenar,
                opakovanie,
                generacia,
                s["A"]["pocet_zakladatelov"],
                s["B"]["pocet_zakladatelov"],
                s["zakladatelia_spolu"]
            ])

            for jedinec in vsetci_jedinci(populacie):

                migracia = je_migracia(jedinec)

                jedince.append([
                    scenar,
                    opakovanie,
                    generacia,
                    jedinec.populacia,
                    jedinec.identifikator,
                    jedinec.rodic,
                    jedinec.alela,
                    jedinec.zakladatel,
                    "áno" if migracia else "nie"
                ])

                if migracia:

                    migracie.append([
                        scenar,
                        opakovanie,
                        generacia,
                        jedinec.identifikator,
                        jedinec.populacia,
                        jedinec.rodic,
                        jedinec.rodic.split("-")[0],
                        jedinec.alela,
                        jedinec.zakladatel
                    ])

        koniec = vypocitaj_statistiky(
            historia[posledna_generacia]
        )

        prehlad.append([
            scenar,
            opakovanie,
            seed,
            posledna_generacia,
            koniec["A"]["frekvencia_cervenej"],
            koniec["B"]["frekvencia_cervenej"],
            koniec["rozdiel_frekvencii"],
            koniec["zakladatelia_spolu"]
        ])

    # --------------------------------------------------------
    # DOKUMENTÁCIA A INTERPRETÁCIA
    # --------------------------------------------------------

    vytvor_navod(wb)
    vytvor_interpretaciu(wb, vsetky_vysledky)

    # Pôvodné tri genealogické hárky
    vytvor_genealogicke_harky(wb, vsetky_vysledky)

    navod = wb["NAVOD_A_METODIKA"]

    navod.append([
        "HÁROK",
        "VYBRANI_JEDINCI",
        "Štyria náhodne vybraní jedinci z generácie 10 "
        "v každej simulácii: a1, a2, b1 a b2."
    ])

    navod.append([
        "HÁROK",
        "MRCA",
        "Najbližší spoločný predok šiestich dvojíc "
        "a celej štvorice. Prázdny čas znamená, "
        "že MRCA nebol nájdený do generácie 0."
    ])

    navod.append([
        "HÁROK",
        "GENEALOGICKE_LINIE",
        "Spätné genealogické línie vybraných jedincov "
        "s identifikátormi rodičov a migráciami."
    ])

    # Nový hárok rozšírenia B
    vytvor_porovnanie_b(wb, vsetky_vysledky)

    # Každý hárok naformátujeme iba raz
    for harok in wb.worksheets:
        uprav_harok(harok)

    # --------------------------------------------------------
    # ŠPECIÁLNE ŠÍRKY A ZALAMOVANIE TEXTU
    # --------------------------------------------------------

    navod = wb["NAVOD_A_METODIKA"]

    navod.column_dimensions["A"].width = 27
    navod.column_dimensions["B"].width = 32
    navod.column_dimensions["C"].width = 95

    interpretacia = wb["INTERPRETACIA_VYSLEDKOV"]

    interpretacia.column_dimensions["A"].width = 20
    interpretacia.column_dimensions["B"].width = 16
    interpretacia.column_dimensions["C"].width = 35
    interpretacia.column_dimensions["D"].width = 28
    interpretacia.column_dimensions["E"].width = 42
    interpretacia.column_dimensions["F"].width = 100

    for harok in (navod, interpretacia):

        for riadok in harok.iter_rows(min_row=2):

            for bunka in riadok:

                bunka.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

    # --------------------------------------------------------
    # ČÍSELNÉ FORMÁTY FREKVENCIÍ
    # --------------------------------------------------------

    for harok, stlpce in [
        (prehlad, [5, 6, 7]),
        (frekvencie, [6, 9, 10]),
        (wb["POROVNANIE_B"], [18, 19, 20])
    ]:

        for stlpec in stlpce:

            for riadok in range(2, harok.max_row + 1):

                harok.cell(
                    row=riadok,
                    column=stlpec
                ).number_format = "0.000"

    # --------------------------------------------------------
    # ULOŽENIE EXCELU
    # --------------------------------------------------------

    priecinok = (
        Path(__file__).resolve().parent
        / "vysledky"
    )

    priecinok.mkdir(parents=True, exist_ok=True)

    cesta = priecinok / "kompletne_vysledky.xlsx"

    wb.save(cesta)

    return cesta


# ============================================================
# 6. EXPORT GENEALOGICKÝCH VÝSLEDKOV
# ============================================================

def vytvor_genealogicke_harky(wb, vsetky_vysledky):
    """
    Vytvorí tri genealogické hárky:
    1. VYBRANI_JEDINCI
    2. MRCA
    3. GENEALOGICKE_LINIE

    Využíva údaje z analyza.py.
    """

    vybrani = wb.create_sheet("VYBRANI_JEDINCI")
    mrca_harok = wb.create_sheet("MRCA")
    linie_harok = wb.create_sheet("GENEALOGICKE_LINIE")

    # --------------------------------------------------------
    # HLAVIČKY
    # --------------------------------------------------------

    vybrani.append([
        "Scenár",
        "Opakovanie",
        "Seed výberu",
        "Označenie",
        "ID jedinca",
        "Populácia",
        "Generácia",
        "Alela",
        "Zakladateľ"
    ])

    mrca_harok.append([
        "Scenár",
        "Opakovanie",
        "Porovnanie",
        "Typ porovnania",
        "MRCA nájdený",
        "ID spoločného predka",
        "Generácia MRCA",
        "Populácia MRCA",
        "Čas k MRCA",
        "Migrácie v celej genealógii"
    ])

    linie_harok.append([
        "Scenár",
        "Opakovanie",
        "Línia",
        "Generácia",
        "ID jedinca",
        "Populácia",
        "Alela",
        "Zakladateľ",
        "ID rodiča",
        "Populácia rodiča",
        "Migrácia"
    ])

    # --------------------------------------------------------
    # SPRACOVANIE VŠETKÝCH SIMULÁCIÍ
    # --------------------------------------------------------

    for (scenar, opakovanie), zaznam in vsetky_vysledky.items():

        genealogia = zaznam["genealogia"]

        vzorka = genealogia["vzorka"]
        linie = genealogia["linie"]
        vysledky_dvojic = genealogia["mrca_dvojice"]
        mrca_stvorice = genealogia["mrca_stvorica"]

        pocet_migracii = genealogia["pocet_migracii"]
        seed_vzorky = genealogia["seed_vzorky"]

        # ----------------------------------------------------
        # 1. VYBRANÍ JEDINCI
        # ----------------------------------------------------

        for oznacenie in ("a1", "a2", "b1", "b2"):

            jedinec = vzorka[oznacenie]

            vybrani.append([
                scenar,
                opakovanie,
                seed_vzorky,
                oznacenie,
                jedinec.identifikator,
                jedinec.populacia,
                jedinec.generacia,
                jedinec.alela,
                jedinec.zakladatel
            ])

        # ----------------------------------------------------
        # 2. MRCA ŠIESTICH DVOJÍC
        # ----------------------------------------------------

        for dvojica, vysledok in vysledky_dvojic.items():

            prvy, druhy = dvojica
            nazov = f"{prvy}-{druhy}"

            if prvy[0] == druhy[0]:
                typ = "V rámci populácie"
            else:
                typ = "Medzi populáciami"

            if vysledok is None:

                mrca_harok.append([
                    scenar,
                    opakovanie,
                    nazov,
                    typ,
                    "nie",
                    None,
                    None,
                    None,
                    None,
                    pocet_migracii
                ])

            else:

                mrca_harok.append([
                    scenar,
                    opakovanie,
                    nazov,
                    typ,
                    "áno",
                    vysledok["id"],
                    vysledok["generacia"],
                    vysledok["populacia"],
                    vysledok["cas"],
                    pocet_migracii
                ])

        # ----------------------------------------------------
        # 3. MRCA CELEJ ŠTVORICE
        # ----------------------------------------------------

        if mrca_stvorice is None:

            mrca_harok.append([
                scenar,
                opakovanie,
                "a1-a2-b1-b2",
                "Celá štvorica",
                "nie",
                None,
                None,
                None,
                None,
                pocet_migracii
            ])

        else:

            mrca_harok.append([
                scenar,
                opakovanie,
                "a1-a2-b1-b2",
                "Celá štvorica",
                "áno",
                mrca_stvorice["id"],
                mrca_stvorice["generacia"],
                mrca_stvorice["populacia"],
                mrca_stvorice["cas"],
                pocet_migracii
            ])

        # ----------------------------------------------------
        # 4. KOMPLETNÉ GENEALOGICKÉ LÍNIE
        # ----------------------------------------------------

        for oznacenie in ("a1", "a2", "b1", "b2"):

            linia = linie[oznacenie]

            for generacia in sorted(linia, reverse=True):

                jedinec = linia[generacia]

                if generacia == 0:

                    populacia_rodica = None
                    migracia = "nie"

                else:

                    rodic = linia[generacia - 1]
                    populacia_rodica = rodic.populacia

                    migracia = (
                        "áno"
                        if jedinec.populacia != rodic.populacia
                        else "nie"
                    )

                linie_harok.append([
                    scenar,
                    opakovanie,
                    oznacenie,
                    generacia,
                    jedinec.identifikator,
                    jedinec.populacia,
                    jedinec.alela,
                    jedinec.zakladatel,
                    jedinec.rodic,
                    populacia_rodica,
                    migracia
                ])

    return vybrani, mrca_harok, linie_harok

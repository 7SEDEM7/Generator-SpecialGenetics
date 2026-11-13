from export import exportuj_excel
from grafy import (
    vytvor_vsetky_grafy,
    vytvor_vsetky_genealogie,
    vytvor_vsetky_uplne_genealogie,
    vytvor_porovnavaci_graf_rozsirenia_b
)
from analyza import analyzuj_genealogiu
from simulacia import simuluj_scenar, skontroluj_historiu
from analyza import vypocitaj_statistiky

# ============================================================
# NASTAVENIA EXPERIMENTU
# ============================================================


SCENARE = {
    "izolacia": "IZOLÁCIA (m = 0)",
    "obcasna": "OBČASNÁ MIGRÁCIA (m = 1/6)",
    "premiesanie": "ÚPLNÉ PREMIEŠANIE (m = 1/2)",

    # ROZŠÍRENIE B – NAČASOVANIE MIGRÁCIE
    "rozsirenie_b1": (
        "ROZŠÍRENIE B1 – m = 1/6 "
        "PRI TVORBE GENERÁCIÍ 3, 4 A 5"
    ),

    "rozsirenie_b2": (
        "ROZŠÍRENIE B2 – m = 1/2 "
        "IBA PRI TVORBE GENERÁCIE 5"
    )
}

POCET_GENERACII = 10
POCET_OPAKOVANI = 2


# ============================================================
# VÝPIS VÝSLEDKOV
# ============================================================

def vypis_vysledky(historia):
    print(
        f"{'Gen.':<6}"
        f"{'p(A)':<10}"
        f"{'p(B)':<10}"
        f"{'D(t)':<10}"
        f"{'Zakl. A':<10}"
        f"{'Zakl. B':<10}"
        f"{'Spolu':<10}"
    )

    print("-" * 70)

    for generacia, populacie in historia.items():
        s = vypocitaj_statistiky(populacie)

        print(
            f"{generacia:<6}"
            f"{s['A']['frekvencia_cervenej']:<10.3f}"
            f"{s['B']['frekvencia_cervenej']:<10.3f}"
            f"{s['rozdiel_frekvencii']:<10.3f}"
            f"{s['A']['pocet_zakladatelov']:<10}"
            f"{s['B']['pocet_zakladatelov']:<10}"
            f"{s['zakladatelia_spolu']:<10}"
        )


# ============================================================
# HLAVNÝ PROGRAM
# ============================================================

def main():
    print("SIMULÁTOR POPULAČNEJ GENETIKY")
    print("=" * 70)

    vsetky_vysledky = {}

    for cislo_scenara, (scenar, nazov) in enumerate(
            SCENARE.items(), start=1
    ):

        for opakovanie in range(1, POCET_OPAKOVANI + 1):
            seed = 42000 + cislo_scenara * 100 + opakovanie

            print(f"\nSCENÁR: {nazov}")
            print(f"OPAKOVANIE: {opakovanie}")
            print(f"SEED: {seed}")
            print("=" * 70)

            historia = simuluj_scenar(
                scenar=scenar,
                pocet_generacii=POCET_GENERACII,
                seed=seed
            )

            # Kontrola správnosti identifikátorov a dedenia
            skontroluj_historiu(historia)
            print("Kontrola identifikátorov a dedenia: OK")

            # Genealogická analýza aktuálnej simulácie
            genealogia = analyzuj_genealogiu(
                historia=historia,
                seed=seed + 100000
            )

            # Uchovanie histórie aj genealógie
            vsetky_vysledky[(scenar, opakovanie)] = {
                "seed": seed,
                "historia": historia,
                "genealogia": genealogia
            }

            print("\nGENEALOGICKÁ ANALÝZA")
            print("-" * 60)

            # Vybraní jedinci
            for oznacenie, jedinec in genealogia["vzorka"].items():
                print(
                    f"{oznacenie}: {jedinec.identifikator} | "
                    f"Alela: {jedinec.alela} | "
                    f"Zakladateľ: {jedinec.zakladatel}"
                )

            # MRCA jednotlivých dvojíc
            print("\nMRCA jednotlivých dvojíc:")

            for dvojica, mrca in genealogia["mrca_dvojice"].items():

                nazov_dvojice = "-".join(dvojica)

                if mrca is None:
                    print(f"{nazov_dvojice}: MRCA nenájdený")
                else:
                    print(
                        f"{nazov_dvojice}: "
                        f"{mrca['id']} | "
                        f"čas = {mrca['cas']} generácií | "
                        f"populácia = {mrca['populacia']}"
                    )

            # MRCA celej štvorice
            mrca_stvorice = genealogia["mrca_stvorica"]

            if mrca_stvorice is None:
                print("\nMRCA celej štvorice: nenájdený")
            else:
                print(
                    "\nMRCA celej štvorice: "
                    f"{mrca_stvorice['id']} | "
                    f"čas = {mrca_stvorice['cas']} generácií"
                )

            print(
                "Počet jedinečných migračných udalostí: "
                f"{genealogia['pocet_migracii']}"
            )

            vypis_vysledky(historia)

    print("\n" + "=" * 70)
    print("VŠETKY SIMULÁCIE BOLI DOKONČENÉ.")
    print(f"Počet simulácií: {len(vsetky_vysledky)}")

    # Export všetkých výsledkov do Excelu
    cesta = exportuj_excel(vsetky_vysledky)

    print("\nEXCEL BOL ÚSPEŠNE VYTVORENÝ.")

    print(f"Uložený súbor: {cesta}")

    # ============================================================
    # AUTOMATICKÉ VYTVORENIE GRAFOV
    # ============================================================

    cesty_grafov = vytvor_vsetky_grafy(vsetky_vysledky)

    print("\nGRAFY BOLI VYTVORENÉ.")
    print(f"Počet grafov: {len(cesty_grafov)}")

    for cesta_grafu in cesty_grafov:
        print(f" - {cesta_grafu.name}")

    # ============================================================
    # AUTOMATICKÉ VYTVORENIE GENEALOGICKÝCH STROMOV
    # ============================================================

    cesty_genealogii = vytvor_vsetky_genealogie(
        vsetky_vysledky
    )

    print("\nGENEALOGICKÉ STROMY BOLI VYTVORENÉ.")
    print(f"Počet stromov: {len(cesty_genealogii)}")

    for cesta_stromu in cesty_genealogii:
        print(f" - {cesta_stromu.name}")

    # ============================================================
    # ÚPLNÉ POPULAČNÉ STROMY - VŠETCI JEDINCI
    # ============================================================

    cesty_uplnych_stromov = vytvor_vsetky_uplne_genealogie(
        vsetky_vysledky
    )

    print("\nÚPLNÉ POPULAČNÉ STROMY BOLI VYTVORENÉ.")
    print(f"Počet stromov: {len(cesty_uplnych_stromov)}")

    for cesta_stromu in cesty_uplnych_stromov:
        print(f" - {cesta_stromu.name}")
    # ============================================================
    # POROVNÁVACÍ GRAF ROZŠÍRENIA B
    # ============================================================

    cesta_porovnania_b = vytvor_porovnavaci_graf_rozsirenia_b(
        vsetky_vysledky
    )

    if cesta_porovnania_b is not None:
        print("\nPOROVNÁVACÍ GRAF ROZŠÍRENIA B BOL VYTVORENÝ.")
        print(f"Súbor: {cesta_porovnania_b}")
    return vsetky_vysledky


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()

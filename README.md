# Prípad dvoch populácií

**Projekt zo Špeciálnej genetiky 3 – simulačné štúdium genetického driftu, migrácie a genealógie v dvoch malých
populáciách.**

**LINK**: https://7sedem7.github.io/Generator-SpecialGenetics/
## 1. Cieľ projektu

Projekt simuluje genetický vývoj **dvoch haploidných populácií A a B** počas desiatich reprodukčných krokov. Sleduje,
ako náhodný výber rodičov (genetický drift) a migrácia genetického materiálu medzi populáciami menia frekvenciu alel,
počet prežívajúcich zakladateľských línií a genealogickú príbuznosť potomkov. Okrem troch základných režimov migrácie sa
skúma **rozšírenie B: načasovanie migrácie**.

Simulácia je ilustračný stochastický model, nie odhad parametrov skutočnej populácie. Každý scenár sa vykonáva v **dvoch
nezávislých opakovaniach**; z dvoch opakovaní nemožno vyvodzovať silné štatistické závery.

## 2. Pravidlá modelu

| Vlastnosť                       | Nastavenie                                                                         |
|---------------------------------|------------------------------------------------------------------------------------|
| Počet populácií                 | 2: A a B                                                                           |
| Veľkosť populácie               | 8 jedincov v každej populácii v každej generácii                                   |
| Ploidita                        | Haploidní jedinci, každý nesie jednu alelu                                         |
| Generácie                       | 0 až 10, spolu 11 zaznamenaných generácií                                          |
| Zakladatelia A                  | A1 až A8, všetci nesú červenú alelu                                                |
| Zakladatelia B                  | B1 až B8, všetci nesú modrú alelu                                                  |
| Rozmnožovanie                   | Každý nový jedinec má jedného rodiča náhodne vybraného **s vrátením**              |
| Dedenie                         | Potomok zdedí alelu a štítok zakladateľa svojho rodiča                             |
| Mutácia, selekcia, rekombinácia | Nie sú zahrnuté                                                                    |
| Migrácia                        | Výber rodiča z opačnej populácie; fyzický presun konkrétneho jedinca sa nesimuluje |

**Výber s vrátením** znamená, že ten istý rodič môže mať viacerých potomkov a niektorí jedinci nemusia mať v
nasledujúcej generácii žiadnych potomkov. Počet jednotlivcov zostáva konštantný, ale ich genealogická rozmanitosť sa
mení.

### Identifikátory

Každý jedinec má jednoznačné ID v tvare `populácia-generácia-poradie`, napríklad `A-3-5`. Záznam obsahuje:

- `identifikator`: jednoznačné ID v rámci simulácie;
- `populacia`: A alebo B;
- `generacia`: celé číslo 0–10;
- `poradove_cislo`: 1–8;
- `alela`: `cervena` alebo `modra`;
- `zakladatel`: A1–A8 alebo B1–B8;
- `rodic`: ID jediného rodiča z bezprostredne predchádzajúcej generácie (pri generácii 0 `None`).

Označenie zakladateľa sa dedí aj cez migračné spojenia. Napríklad jedinec v populácii B môže patriť k pôvodnej
zakladateľskej línii A4.

## 3. Scenáre migrácie

Pravdepodobnosť `m` sa vzťahuje na **každého vytváraného potomka**: s pravdepodobnosťou `m` sa jeho rodič vyberie z
opačnej populácie, inak z rovnakej populácie.

| Kľúč v programe | Názov             | Pravidlo                                                                            |
|-----------------|-------------------|-------------------------------------------------------------------------------------|
| `izolacia`      | Izolácia          | `m = 0`, rodič vždy z vlastnej populácie                                            |
| `obcasna`       | Občasná migrácia  | `m = 1/6` v každej generácii; migrácia pri hode šestky                              |
| `premiesanie`   | Úplné premiešanie | `m = 1/2` v každej generácii; rodičovská populácia A/B s rovnakou pravdepodobnosťou |
| `rozsirenie_b1` | Rozšírenie B1     | `m = 1/6` **iba pri tvorbe generácií 3, 4 a 5**; inak `m = 0`                       |
| `rozsirenie_b2` | Rozšírenie B2     | `m = 1/2` **iba pri tvorbe generácie 5**; inak `m = 0`                              |

**Pozor:** „migrácia v generácii 5“ označuje rodičovský výber pri tvorbe *potomkov generácie 5*, čiže spojenie z
generácie 4 do generácie 5.

### Prečo porovnávame B1 a B2?

Pri 16 potomkoch na generáciu majú oba varianty rovnaký očakávaný počet migračných väzieb v celej simulácii:

- B1: `3 × 16 × (1/6) = 8`;
- B2: `1 × 16 × (1/2) = 8`.

Ide o **očakávaný**, nie garantovaný počet. Skutočný počet je náhodný. Variabilitu výsledkov spôsobuje migrácia aj
genetický drift. Porovnanie preto demonštruje vplyv odlišných migračných režimov, no izolované účinky načasovania
nemožno z dvoch opakovaní spoľahlivo zovšeobecniť.

## 4. Organizácia programu

Súbory sa nachádzajú v koreňovom priečinku projektu (vedľa `main.py`).

| Súbor          | Úloha                                                                                              |
|----------------|----------------------------------------------------------------------------------------------------|
| `main.py`      | Spustenie piatich scenárov × dvoch opakovaní; kontrola, genealogická analýza, export a grafy       |
| `scenare.py`   | Rozhodnutie, z ktorej populácie sa vyberie rodič, vrátane časových okien B1/B2                     |
| `simulacia.py` | Definícia jedinca, zakladatelia, tvorba ďalších generácií, simulácia a kontrola histórie           |
| `analyza.py`   | Výpočty frekvencií a zakladateľov, výber vzorky, línie predkov, MRCA a počítanie migračných väzieb |
| `export.py`    | Výstupný súbor Excel vrátane genealogických hárkov a porovnania B                                  |
| `grafy.py`     | Grafy frekvencií, zakladateľov, genealógie štvorice, celej populácie a porovnanie B                |
| `README.md`    | Táto dokumentácia                                                                                  |
| `.gitignore`   | Vylúčenie nepotrebných lokálnych súborov zo správy verzií                                          |

### Prehľad toku údajov

1. `main.py` nastaví scenár, opakovanie a seed.
2. `simulacia.py` vytvorí generáciu 0 a postupne generácie 1–10; `scenare.py` vyberá rodičovskú populáciu.
3. `skontroluj_historiu` overí populácie, ID, rodičov a dedenie.
4. `analyza.py` vypočíta štatistiky a genealogické výsledky náhodne vybranej štvorice.
5. `export.py` zapíše výsledky všetkých simulácií do **jedného Excelu**.
6. `grafy.py` uloží obrázky `PNG` do samostatného priečinka.

## 5. Ako projekt spustiť

Vyžaduje sa Python 3.12 alebo kompatibilný Python 3 a knižnice `openpyxl` a `matplotlib`.
Modul `random`, `dataclasses`, `pathlib`, `collections`, `statistics` a `typing` sú súčasťou štandardnej knižnice
Pythonu.

Vo vstavanom termináli PyCharmu v priečinku projektu:

```bash
python -m pip install openpyxl matplotlib
python main.py
```

Pri spustení z PyCharmu možno namiesto terminálu použiť zelené tlačidlo **Run** nad `main.py`. Program vykoná 10
simulácií a uloží Excel aj grafy. Vypísané `seed` umožňujú zopakovať ten istý beh pri rovnakom kóde a verziách Pythonu.

**Pred spustením zavrite otvorený súbor `kompletne_vysledky.xlsx` v Exceli.** Export zapisuje zošit nanovo pod rovnakým
názvom. Vlastné ručné úpravy tohto výstupného súboru sa môžu prepísať; pred spustením si prípadne vytvorte záložnú
kópiu.

## 6. Nezávislé opakovania a náhodné seedy

Každá simulácia začína zhodnou generáciou 0, ale používa vlastný generátor náhodných čísel a vlastný seed. Použité
seedy:

| Scenár            | Opakovanie 1 | Opakovanie 2 |
|-------------------|-------------:|-------------:|
| Izolácia          |        42101 |        42102 |
| Občasná migrácia  |        42201 |        42202 |
| Úplné premiešanie |        42301 |        42302 |
| Rozšírenie B1     |        42401 |        42402 |
| Rozšírenie B2     |        42501 |        42502 |

Genealogická štvorica sa vyberá samostatným pseudonáhodným výberom; v analyzovanej verzii programu je seed
vzorky `seed + 100000`. Výber genealogickej vzorky **nesmie spätne ovplyvniť priebeh simulácie**.

## 7. Výpočty a interpretácia

### Frekvencia červenej alely

`pA(t) = (počet jedincov s červenou alelou v A v generácii t) / 8`

`pB(t) = (počet jedincov s červenou alelou v B v generácii t) / 8`

Keďže model je haploidný, každý jedinec nesie jednu sledovanú alelu. Frekvencia modrej alely v populácii je `1 − p`.

### Rozdiel frekvencií

`D(t) = |pA(t) − pB(t)|`

Platí `0 ≤ D(t) ≤ 1`. Hodnota nula znamená rovnaké frekvencie červenej alely, **nie automaticky spoločný nedávny pôvod
jedincov**.

### Počet zakladateľských línií

- `ZA(t)`: počet rôznych štítkov `zakladatel` medzi jedincami A v generácii t.
- `ZB(t)`: to isté pre B.
- `Zspolu(t)`: počet jedinečných štítkov v zjednotení A a B, pričom zakladateľ prítomný v oboch populáciách sa počíta
  len raz.

Počet `Zspolu(t)` sa bez mutácií alebo nových zakladateľov **nemôže zvýšiť**. Počty v jednotlivej populácii sa však
vplyvom migrácie zvýšiť môžu.

### Genetický drift

Náhodný výber rodičov spôsobuje zmeny frekvencií alel a náhodnú stratu niektorých zakladateľských línií. Aj bez selekcie
sa môže alela fixovať alebo stratiť.

### Genealógia, spoločný predok a MRCA

V každej simulácii sa z generácie 10 vyberú **dvaja rôzni jedinci z A (`a1`, `a2`) a dvaja rôzni z B (`b1`, `b2`)**.
Každému sa spätne sleduje jeho jediná rodičovská línia do generácie 0.

Vyhodnocuje sa šesť dvojíc (`a1-a2`, `a1-b1`, `a1-b2`, `a2-b1`, `a2-b2`, `b1-b2`) a celá štvorica. **MRCA** (*most
recent common ancestor*) je najbližší spoločný predok v sledovanom genealogickom zázname. Ak spoločný predok do
generácie 0 neexistuje, zapíše sa „nenájdený“; neznamená to, že spoločný predok neexistuje v dlhšej historickej
minulosti.

Pre vzorku z generácie 10 je čas späť k MRCA v generácii `g`:

`T_MRCA = 10 − g` generácií.

Napríklad pri MRCA `B-2-1` v generácii 2 je `T_MRCA = 8`.

### Počítanie migrácií

Migračná udalosť nastane, ak má rodič a potomok rôzne označenie populácie. V Exceli sa rozlišujú:

1. **Všetky migrácie v populácii:** každé rodičovsko-potomkovské spojenie medzi A a B sa spočíta raz.
2. **Migrácie v genealógii vybranej štvorice:** započítajú sa iba *jedinečné* migračné spojenia ležiace na sledovaných
   predkovských líniách. Ak viaceré línie zdieľajú tú istú vetvu, spojenie sa nepočíta opakovane.

Tieto dva počty preto môžu byť výrazne odlišné. Nulový počet migrácií v genealógii štvorice **neznamená**, že v celej
simulácii neprebehla žiadna migrácia.

## 8. Výstupný Excel

Súbor: `vysledky/kompletne_vysledky.xlsx`. V aktuálnom exporte obsahuje **11 hárkov**:

| Hárok                     | Obsah                                                                                             |
|---------------------------|---------------------------------------------------------------------------------------------------|
| `NAVOD_A_METODIKA`        | Vysvetlivky modelu, metodiky, výpočtov a hárkov                                                   |
| `PREHLAD`                 | Konečný stav všetkých desiatich simulácií                                                         |
| `JEDINCE`                 | Každý jedinec v každej generácii vrátane rodiča, alely, zakladateľa a migrácie                    |
| `FREKVENCIE`              | Frekvencie červenej alely v A/B a rozdiel `D(t)` po generáciách                                   |
| `ZAKLADATELIA`            | Miestne aj celkové počty zakladateľských línií po generáciách                                     |
| `MIGRACIE`                | Jednotlivé migrácie vrátane ID rodiča a potomka                                                   |
| `INTERPRETACIA_VYSLEDKOV` | Automaticky vytvorené slovné komentáre pre jednotlivé behy                                        |
| `VYBRANI_JEDINCI`         | Štyria vybraní jedinci každej simulácie                                                           |
| `MRCA`                    | MRCA šiestich dvojíc a celej štvorice, čas a súvisiace údaje                                      |
| `GENEALOGICKE_LINIE`      | Spätné línie jedincov `a1`, `a2`, `b1`, `b2`                                                      |
| `POROVNANIE_B`            | B1/B2: očakávané/skutočné migrácie, počty podľa generácie, konečné frekvencie, zakladatelia, MRCA |

**Poznámka:** Prázdne bunky MRCA označujú, že MRCA nebol nájdený v sledovanom intervale. Nie sú číselnou nulou.

### Kontrola rozšírenia B v Exceli

V `POROVNANIE_B` musia byť pri B1 všetky migrácie mimo generácií **3, 4, 5** nulové; pri B2 musia byť nulové vo všetkých
generáciách okrem **5**. Export kontroluje nepovolené migrácie a pri nájdenej chybe vyvolá výnimku.

## 9. Obrázky

Všetky `PNG` sa ukladajú do `vysledky/grafy/`.

Pre **každú z 10 simulácií** sa vytvárajú štyri obrázky:

| Vzor názvu                                     | Čo zobrazuje                                                |
|------------------------------------------------|-------------------------------------------------------------|
| `{scenar}_opakovanie_{n}_frekvencie.png`       | `pA(t)`, `pB(t)` a `D(t)`                                   |
| `{scenar}_opakovanie_{n}_zakladatelia.png`     | Počet zakladateľských línií v A, B a celom systéme          |
| `{scenar}_opakovanie_{n}_genealogia.png`       | Predkovské línie vybranej štvorice a genealogické zbiehanie |
| `{scenar}_opakovanie_{n}_uplna_genealogia.png` | Všetkých 176 jedincov a ich 160 rodičovských spojení        |

Jeden ďalší súhrnný obrázok je `porovnanie_rozsirenia_b.png` (tri panely: rozdiel `D(t)`, zakladateľské línie a migrácie
podľa generácií). Celkom teda vzniká **41 obrázkov**.

V genealogických obrázkoch je generácia **0 hore** a generácia **10 dole**. Pri úplnej genealógii je populácia A vľavo (
modré kruhy), B vpravo (zelené štvorce). Sivé čiary zobrazujú vnútropopulačné rodičovské väzby, červené prerušované
čiary medzipopulačné rodičovské väzby („migrácie“). Krížik označuje jedinca bez potomka v **ďalšej sledovanej generácii
**; jedinci generácie 10 sa v tomto zmysle nehodnotia. Zlaté obrysy označujú zakladateľov, ktorých línie prežívajú do
generácie 10. Graf vykresľuje **reprodukčnú sieť**, nie fyzický presun osôb medzi populáciami.

Pri porovnávacom grafe B sú samostatné opakovania znázornené jemnejšie; silnejšia čiara zobrazuje aritmetický priemer *
*dvoch** opakovaní. Farebné pozadie označuje povolené migračné okná.

## 10. Súhrn konkrétnych výsledkov

Nasledujúce výsledky pochádzajú z konzolového výpisu vykonaného projektu a z hárku `POROVNANIE_B` pre uvedené seedy.

| Scenár            | Opakovanie | pA(10) | pB(10) | D(10) | Zakladatelia spolu v gen. 10 |
|-------------------|-----------:|-------:|-------:|------:|-----------------------------:|
| Izolácia          |          1 |  1,000 |  0,000 | 1,000 |                            2 |
| Izolácia          |          2 |  1,000 |  0,000 | 1,000 |                            3 |
| Občasná migrácia  |          1 |  0,875 |  0,250 | 0,625 |                            2 |
| Občasná migrácia  |          2 |  1,000 |  1,000 | 0,000 |                            2 |
| Úplné premiešanie |          1 |  1,000 |  1,000 | 0,000 |                            3 |
| Úplné premiešanie |          2 |  1,000 |  1,000 | 0,000 |                            2 |
| Rozšírenie B1     |          1 |  1,000 |  0,000 | 1,000 |                            2 |
| Rozšírenie B1     |          2 |  0,750 |  0,750 | 0,000 |                            3 |
| Rozšírenie B2     |          1 |  0,750 |  0,625 | 0,125 |                            4 |
| Rozšírenie B2     |          2 |  0,250 |  0,625 | 0,375 |                            4 |

### Skutočné migrácie pri rozšírení B

| Variant | Opakovanie | Skutočné migrácie | Rozloženie podľa generácií |
|---------|-----------:|------------------:|----------------------------|
| B1      |          1 |                 7 | g3: 1, g4: 4, g5: 2        |
| B1      |          2 |                 6 | g3: 1, g4: 3, g5: 2        |
| B2      |          1 |                 7 | g5: 7                      |
| B2      |          2 |                 9 | g5: 9                      |

V ostatných generáciách bolo pri týchto variantoch 0 migrácií. Obe stratégie majú očakávanie ôsmich migrácií, ale
jednotlivé realizácie sa líšia.

### Interpretácia

Izolácia zachovala rozdiel medzi pôvodne červenou populáciou A a modrou populáciou B (`D(10) = 1`), hoci drift znížil
počet zakladateľských línií. Pri nepretržitej migrácii sa v niektorých behoch frekvencie vyrovnali, no presná
genealogická história závisí od náhodného výberu rodičov. V rozšírení B sa výsledky oboch režimov líšili medzi
opakovaniami aj medzi variantmi; na všeobecné poradie ich „účinnosti“ sú však dve opakovania nedostatočné.

Významný príklad rozdielu medzi frekvenciou a genealógiou: pri občasnej migrácii v opakovaní 2 sa našiel spoločný predok
celej vybranej štvorice `B-2-1`, `T_MRCA = 8` generácií. Rovnaké frekvencie alel v dvoch populáciách však **samy osebe**
MRCA nedokazujú.

## 11. Kontroly správnosti

V simulácii a pri interpretácii výstupov sú dôležité tieto invarianty:

- v každej generácii 8 jedincov v A a 8 v B;
- jedinečné, správne vytvorené identifikátory;
- každý jedinec generácie `t > 0` má existujúceho rodiča z generácie `t−1`;
- alela a zakladateľské označenie potomka zhodné s rodičom;
- pri izolácii nie sú medzipopulačné rodičovské spojenia;
- pri B1 sú medzipopulačné spojenia len pri generáciách 3–5, pri B2 len pri generácii 5;
- `pA(t)` a `pB(t)` v intervale [0, 1]; `D(t)` v intervale [0, 1];
- `Zspolu(t+1) ≤ Zspolu(t)`;
- počet jedincov za 11 generácií je `11 × 2 × 8 = 176` a počet rodičovských väzieb je `10 × 2 × 8 = 160` na simuláciu.

Pri poslednom úspešnom vykonaní program hlásil kontroly dedenia `OK`, 10 simulácií, úspešný export Excelu a vytvorenie
40 základných obrázkov; súhrnný graf B bol doplnený následne.

## 12. Obmedzenia a reprodukovateľnosť

- N = 8 je zámerne malá populácia, takže náhodné výkyvy môžu byť výrazné.
- Počet opakovaní 2 na scenár postačuje na názorné porovnanie, nie na robustnú inferenčnú analýzu.
- Migračné udalosti sú voľby rodiča z opačnej populácie, nie presuny dospelých jedincov.
- Pri modelovaní sa predpokladá jednorodičovské haploidné dedenie bez mutácie, selekcie a rekombinácie.
- Čas k MRCA sa zisťuje len po generáciu 0. „Nenájdený“ nie je nekonečný čas.
- Rovnaké frekvencie alel nemusia znamenať totožné zakladateľské línie alebo spoločného predka štvorice.
- Program je deterministický vzhľadom na zadaný seed a konkrétnu implementáciu pseudonáhodných volaní; pri zmene
  algoritmu alebo poradia volaní sa môžu výsledky zmeniť.

## 13. Odporúčané podklady na odovzdanie

1. Zdrojové `.py` súbory a tento `README.md`.
2. `vysledky/kompletne_vysledky.xlsx` so všetkými 11 hárkami.
3. Vybrané grafy do reportu: frekvencie alel, zakladatelia, genealógia štvorice a porovnávací graf B. Ostatné obrázky
   môžu zostať v prílohe.
4. Záverečný report (cieľ, metodika, výsledky, diskusia, záver).
5. Voliteľná študijná pomôcka vysvetľujúca všetky matematické vzorce, symboly a genealogické pojmy.

---

**Poznámka k dokumentácii:** Tento README je pripravený podľa predložených častí
súborov `simulacia.py`, `export.py`, `grafy.py`, konzolového výpisu a tabuľky rozšírenia B. Pred finálnym odovzdaním
treba zosúladiť posledné drobné zmeny kódu a aktuálny názov súboru README v priečinku projektu.

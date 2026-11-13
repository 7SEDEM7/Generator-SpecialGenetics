# Matematika a vysvetlivky

**Prípad dvoch populácií – Špeciálna genetika 3**

> Verzia čitateľná priamo v PyCharme. Bez LaTeXu a značiek `$$`. Vizuálne vysádzané vzorce nájdeš v súbore [MATEMATIKA_A_VYSVETLIVKY.html](MATEMATIKA_A_VYSVETLIVKY.html).

## 1. Model a základné symboly

Sledujeme dve haploidné populácie A a B. V každej generácii je v každej populácii 8 jedincov (spolu 16). Generácie označujeme t = 0 až 10. V generácii 0 má populácia A iba červenú alelu a B iba modrú.

| Symbol / pojem | Význam |
| --- | --- |
| A, B | Populácie |
| t | Číslo generácie (0–10) |
| N_A(t), N_B(t) | Počty jedincov; vždy 8 |
| p_A(t), p_B(t) | Frekvencia červenej alely |
| m_t | Pravdepodobnosť rodiča z opačnej populácie pri tvorbe generácie t |
| F_A(t), F_B(t), F_spolu(t) | Počty jedinečných zakladateľských línií |
| MRCA | Najbližší spoločný predok |
| T_MRCA | Počet generácií späť k MRCA |

**Dôležité:** Každý potomok má jediného rodiča a preberá jeho alelu aj označenie zakladateľa. Model neuvažuje mutácie, selekciu ani rekombináciu.

## 2. Frekvencie alel a genetický rozdiel

### 2.1 Frekvencia červenej alely

```text
p_A(t) = počet červených v A / N_A(t)
```

```text
p_B(t) = počet červených v B / N_B(t)
```

Keďže každý jedinec je haploidný, nesie jednu sledovanú alelu. Frekvencia modrej alely je 1 − p_A(t) alebo 1 − p_B(t).

**Príklad:** B1, opakovanie 2, generácia 10: v každej populácii je 6 červených z 8 jedincov. p_A(10) = 6 / 8 = 0,750 a p_B(10) = 6 / 8 = 0,750.

### 2.2 Absolútny genetický rozdiel

```text
D(t) = |p_A(t) − p_B(t)|; rozsah 0 až 1
```

**Príklad:** B2, opakovanie 2: D(10) = |0,250 − 0,625| = 0,375.

D = 0 znamená rovnaké frekvencie červenej alely v A aj B; D = 1 maximálny rozdiel. Samotné D nevypovedá o tom, či majú konkrétni jedinci spoločného predka.

### 2.3 Genetický drift a fixácia

Genetický drift je náhodná zmena frekvencií alel medzi generáciami spôsobená náhodným výberom rodičov. Fixácia červenej alely v populácii nastáva pri p = 1; jej strata pri p = 0. Pri N = 8 môže drift pôsobiť veľmi rýchlo.

## 3. Výber rodiča a migrácia

```text
P(rodič z druhej populácie) = m_t; P(z vlastnej) = 1 − m_t
```

Pre každého zo 16 potomkov sa najprv zvolí rodičovská populácia a potom jeden z jej 8 jedincov rovnomerne náhodne s vrátením. Ten istý rodič môže mať viac detí alebo žiadne.

| Scenár | Pravdepodobnosť migrácie |
| --- | --- |
| Izolácia | m = 0 v každej generácii |
| Občasná migrácia | m = 1/6 v každej generácii |
| Úplné premiešanie | m = 1/2 v každej generácii |
| Rozšírenie B1 | m = 1/6 iba pri tvorbe generácií 3, 4, 5 |
| Rozšírenie B2 | m = 1/2 iba pri tvorbe generácie 5 |

**Dôležité:** Migráciou tu nazývame rodičovskú väzbu medzi populáciami. Nejde o fyzické presťahovanie existujúceho jedinca.

## 4. Zakladateľské línie

```text
F_spolu(t) = počet prvkov v zjednotení zakladateľov A a B
```

F_A(t) a F_B(t) sú počty rôznych štítkov zakladateľa v príslušnej populácii. Zakladateľský štítok prítomný v oboch populáciách počítame v F_spolu(t) iba raz.

**Príklad:** Ak A obsahuje línie {A3, A4} a B línie {A4, B2}, potom F_A = 2, F_B = 2, ale F_spolu = 3.

```text
Počet stratených línií do t = 10 = 16 − F_spolu(10)
```

**Príklad:** B1, opakovanie 1: F_spolu(10) = 2, preto sa stratilo 16 − 2 = 14 pôvodných zakladateľských línií.

**Dôležité:** V jednej populácii môže počet rozličných zakladateľov migráciou stúpnuť; počet jedinečných línií v oboch populáciách spolu však bez nových zakladateľov nemôže stúpnuť. Strata línie nie je to isté ako úmrtie reprodukčnej vetvy jedného jedinca.

## 5. Očakávané a skutočné migrácie

```text
E[M_t] = 16 × m_t; E[M_celkom] = súčet E[M_t] pre t = 1,…,10
```

| Variant | Migrácia povolená | Výpočet očakávania |
| --- | --- | --- |
| B1 | generácie 3, 4, 5 | 3 × 16 × (1/6) = 8 |
| B2 | generácia 5 | 1 × 16 × (1/2) = 8 |

Očakávaný počet 8 nie je príkaz, aby nastalo presne 8 migrácií. Pri nezávislých rozhodnutiach platí B1: M ~ Bin(48, 1/6), B2: M ~ Bin(16, 1/2). Obe rozdelenia majú priemer 8, no rozdielny rozptyl.

```text
Var(M) = n × m × (1 − m); B1 ≈ 6,667; B2 = 4
```

| Beh | Gen. 3 | Gen. 4 | Gen. 5 | Spolu |
| --- | --- | --- | --- | --- |
| B1 / op. 1 | 1 | 4 | 2 | 7 |
| B1 / op. 2 | 1 | 3 | 2 | 6 |
| B2 / op. 1 | 0 | 0 | 7 | 7 |
| B2 / op. 2 | 0 | 0 | 9 | 9 |

**Dôležité:** Všetky ostatné generácie majú pri B1 a B2 nulové migrácie. „Skutočné migrácie“ zahŕňajú všetkých potomkov v celej simulácii.

## 6. Genealógia, koalescencia a MRCA

Z generácie 10 sa náhodne vyberú odlišní a1, a2 z A a b1, b2 z B. Pomocou ID rodiča spätne sledujeme každého jedinca po generáciu 0.

Počítame MRCA pre šesť dvojíc: a1–a2, b1–b2, a1–b1, a1–b2, a2–b1, a2–b2; a tiež pre celú štvoricu. Koalescencia nastane, keď sa dve spätne sledované línie spoja v rovnakom predkovi.

```text
T_MRCA = 10 − g_MRCA
```

**Príklad:** Občasná migrácia, opakovanie 2: MRCA štvorice je B-2-1 v generácii 2. Čas k MRCA = 10 − 2 = 8 generácií.

Ak je MRCA „nenájdený“, spoločný predok sa nevyskytol v sledovanom intervale generácií 0–10. Neznamená to istú nepríbuznosť v staršej minulosti.

### Jedinečné migračné hrany v rodokmeni

Ak sa štyri predkové línie spoja, spoločné rodičovské hrany pri počítaní migrácií nezapočítavame viackrát. Jedinečnú hranu identifikuje dvojica (ID rodiča, ID potomka).

**Dôležité:** „Migrácie v genealógii štvorice“ počítajú len predkové väzby skúmaných štyroch jedincov, a preto sa môžu výrazne líšiť od „skutočných migrácií“ celej populácie.

## 7. Výsledky rozšírenia B a priemery

| Beh | pA(10) | pB(10) | D(10) | F_spolu(10) | Migrácie |
| --- | --- | --- | --- | --- | --- |
| B1 / op. 1 | 1,000 | 0,000 | 1,000 | 2 | 7 |
| B1 / op. 2 | 0,750 | 0,750 | 0,000 | 3 | 6 |
| B2 / op. 1 | 0,750 | 0,625 | 0,125 | 4 | 7 |
| B2 / op. 2 | 0,250 | 0,625 | 0,375 | 4 | 9 |

```text
Priemer = súčet hodnôt / počet opakovaní
```

**Príklad:** Priemerné D_B1(10) = (1,000 + 0,000) / 2 = 0,500. Priemerné D_B2(10) = (0,125 + 0,375) / 2 = 0,250.

**Príklad:** Priemer F_spolu(10): B1 = (2 + 3) / 2 = 2,5; B2 = (4 + 4) / 2 = 4,0.

V týchto konkrétnych behoch B2 dosiahol nižšie priemerné D(10) a zachoval viac línií. Sú však len dve opakovania na variant, preto nemožno dokazovať všeobecnú prevahu B2. Výsledky závisia od driftu aj od skutočného počtu migrácií.

## 8. Ako čítať výstupy

| Výstup | Čo obsahuje |
| --- | --- |
| FREKVENCIE | pA(t), pB(t) a D(t) v každej generácii |
| ZAKLADATELIA | Počty línií v A, B a spolu |
| MIGRACIE | Každú medzipopulačnú rodičovskú väzbu |
| MRCA | Spoločných predkov šiestich dvojíc a štvorice |
| POROVNANIE_B | Migračné okná, celkové migrácie, D(10), zakladateľov, MRCA |
| Graf štvorice | Predkovia iba štyroch vybraných jedincov |
| Úplný strom | Všetkých 176 jedincov a 160 rodičovských väzieb |

**Dôležité:** Zhodné frekvencie alel nie sú dôkazom rovnakého pôvodu všetkých jedincov. Pri hodnotení genealogických výsledkov treba rešpektovať časový horizont 10 generácií.

## 9. Najčastejšie otázky pri obhajobe

Prečo sa počet zakladateľov znižuje? Náhodný výber rodičov spôsobí, že niektoré línie nemajú pokračovateľov.

Prečo migračná udalosť neznamená, že alela sa musí zmeniť? Dieťa preberá alelu konkrétneho rodiča; obe populácie už môžu obsahovať tú istú alelu.

Prečo majú B1 a B2 rovnaké očakávanie, ale iné výsledky? Migrácia nastáva v inom čase a rodičia sa vyberajú náhodne; skutočný počet migrácií nie je pevný.

Prečo MRCA niekedy nenájdeme? Dve línie sa v sledovanom horizonte nemuseli spojiť.

Čo nemožno tvrdiť? Že z dvoch opakovaní vyplýva všeobecná štatistická zákonitosť.

---

Tento materiál je študijná pomôcka. Hodnoty vychádzajú z desiatich zaznamenaných behov projektu; dve opakovania na variant nemajú postačujúcu štatistickú silu na všeobecné závery.

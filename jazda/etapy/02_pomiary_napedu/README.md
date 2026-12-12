# 2. Pomiary napędu

**Status: DZIAŁA**

## Cel
Zmierzyć najmniejszy gaz i promień skrętu na planszy.

## Wynik
| Pomiar | Wynik |
|---|---|
| Ruszanie, koła prosto | gaz 0,28 → ok. 0,28 m/s |
| Ruszanie, pełny skręt | gaz ok. 0,44–0,46 |
| Najmniejszy promień | lewo 0,316 m, prawo 0,308 m |

Przyjęto: R_MIN 0,32 m, gaz od 0,28 (prosto) do 0,46 (pełny skręt), limit 0,50.

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/measure.py` | pomiar: jazda prosto, rampa gazu, koło |
| `jetson/cmd_receiver.py` | **wersja używana do dziś** |

## Korzysta też z
`cmd_vel_udp.py` z kroku 1.

## Uwagi
- Plansza stawia zmienny opór, a przy skręconych kołach potrzeba wyraźnie więcej gazu niż na wprost.
- Pomiary są zapisane tylko w notatkach, bez osobnych logów.
- Zależą od baterii: przy 9,68 V auto nie ruszało (krok 8).

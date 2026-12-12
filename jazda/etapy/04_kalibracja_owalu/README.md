# 4. Kalibracja owalu z butelek

**Status: DZIAŁA**

## Cel
Znaleźć położenie i wymiary toru na mapie.

## Wynik
8 butelek na środkowej linii, widzianych LiDAR-em: środek (1,026; 0,682), kąt −0,15°, R 0,720 m, prosta 0,875 m, błąd dopasowania 0,4 cm. Prosta wyszła o ok. 10 cm krótsza niż w owalu Olka (0,981 m).

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/kalibracja.py` | wykrywa butelki i wywołuje dopasowanie |
| `rp4/owal_fit.py` | dopasowanie owalu do punktów |
| `rp4/test_owal_fit.py` | testy dopasowania |
| `kalib/owal_butelki.json` | wynik, R 0,72 |
| `kalib/punkty_2026-12-11.json` | położenia butelek |
| `kalib/baza.json` | skan bez butelek |

## Korzysta też z
Mapa z kroku 3.

## Uwagi
- Butelka ma 6,5 cm średnicy, program dodaje jej promień.
- Później próbowano innych owali (krok 5a), ale ten okazał się właściwy.
- Do jazdy R zmniejszono do 0,69 m (krok 5b).

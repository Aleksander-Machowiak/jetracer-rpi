# 8. Fuzja: LiDAR + kamera

**Status: CZĘŚCIOWO**

## Cel
Wykrywać też przeszkody niższe niż LiDAR (ok. 10,7 cm nad podłogą).

## Wynik
Przeszkoda 7 cm ominięta, wykryła ją tylko kamera. **Oba testy ciągłe zostały przerwane**: raz skok orientacji T265, raz słaba bateria.

## Przejazdy
| Log `okrazenia_…csv` | Wersja `owal_jazda.py` | Owal | Okr. | Czas [s] | Śr. [cm] | Maks. [cm] | Uwagi |
|---|---|---|---|---|---|---|---|
| 20261212_042615 | 12.12 04:13 | butelki 0,69 | 0,99 | 26 | 2,7 | 9,6 | udany: przeszkoda 7 cm, LiDAR 0 wykryć, kamera 34 |
| 20261212_043003 | 12.12 04:13 | butelki 0,69 | 0 | 0 |  |  | nie ruszył: brak położenia LiDAR-u w TF |
| 20261212_043214 | 12.12 04:30 | butelki 0,69 | 0,76 | 87 | 13,1 | 64,0 | skok orientacji T265 po STOP, zadziałało zabezpieczenie 30 cm |
| 20261212_044146 | 12.12 04:30 | butelki 0,69 | 0,55 | 38 | 9,4 | 28,4 | zatrzymany ręcznie: słaba bateria, trzeba było popchnąć |

Logi: `pomiary\rp4_logi` (poza repo)

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/owal_jazda.py` | dołącza punkty z `/camera_scan` |
| `rp4/przeszkody.py` | źródło wykrycia: LiDAR, kamera, oba |
| `rp4/poza_startu.py` | podaje AMCL miejsce startu |
| `rp4/jazda.sh` | ponawia start AMCL, zapisuje konsolę |
| `rp4/podglad.py` | podgląd ze skanem kamery |
| `rp4/podglad.html` | strona podglądu |
| `jetson/t265_jetson.py` | wyłączone skoki pozycji T265 |

## Korzysta też z
Wszystko z kroku 7, kontroler i AMCL z 5a i 5b.

## Uwagi
- Wykrycie tylko z kamery musi powtórzyć się w 2 cyklach, bo kamera daje pojedyncze fałszywe punkty.
- Kamera widzi też ludzi stojących przy torze.
- Po testach bateria silników miała 9,68 V (pełna 12,6 V).
- Drugą przeszkodę auto ominęło od wewnątrz, choć z zewnątrz było miejsce. Poprawka jest w kroku 9.

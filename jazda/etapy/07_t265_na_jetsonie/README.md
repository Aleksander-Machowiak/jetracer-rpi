# 7. T265 na Jetsonie: pozycja i dysparycja

**Status: DZIAŁA**

## Cel
Przenieść kamerę na Jetsona, liczyć tam skan z dysparycji i wysyłać wszystko do RP4.

## Wynik
Okrążenie bez przeszkód: 20,0 s (według programu), odchyłka średnio 2,5 cm, największa 8,0 cm.

| Pudełko przed autem | Kamera | LiDAR |
|---|---|---|
| 45 cm | 45,7 cm | 45,3 cm |
| 80 cm | 79,1 cm | 81,0 cm |

## Przejazdy
| Log `okrazenia_…csv` | Wersja `owal_jazda.py` | Owal | Okr. | Czas [s] | Śr. [cm] | Maks. [cm] | Uwagi |
|---|---|---|---|---|---|---|---|
| 20261212_040724 | 12.12 03:15 | butelki 0,69 | 1,00 | 23 | 2,5 | 8,0 | udany, oceniony jako prawie idealny |

Logi: `pomiary\rp4_logi` (poza repo)

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `jetson/t265_jetson.py` | pozycja 200 Hz i skan z dysparycji ok. 8 Hz → UDP |
| `jetson/t265_start.sh` | start i stop kamery (wersja z 04:35) |
| `rp4/t265_most.py` | UDP → tematy ROS, **używany do dziś** |
| `rp4/t265_tryb.sh` | przełącza kamerę: Jetson albo RP4 |
| `rp4/jetracer_bringup.launch.py` | launch Olka z nowym argumentem `t265` |
| `uslugi/jetracer-bringup_t265-jetson.conf` | bringup bez kamery |
| `uslugi/jetracer-odomtf_t265-jetson.conf` | skala T265 1,0 |

## Korzysta też z
`owal_jazda.py` i `przeszkody.py` z kroku 6 bez zmian. Obliczanie dysparycji: moduł Norberta (krok 0).

## Uwagi
- Głębia z dysparycji była zaniżona, stąd mnożnik 1,17.
- Skala odległości T265 na Jetsonie to 1,0 (na RP4 było 0,88).
- Skan ograniczony do ok. 8 Hz, bo przy 20 Hz Jetson zgłaszał przeciążenie zasilania.
- Po restarcie Jetsona kamerę trzeba uruchomić ręcznie.

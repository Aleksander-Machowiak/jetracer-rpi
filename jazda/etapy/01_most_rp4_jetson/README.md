# 1. Most RP4 → Jetson

**Status: DZIAŁA**

## Cel
Komenda `/cmd_vel` z RP4 ma poruszyć koła podłączone do Jetsona.

## Wynik
RP4 wysyła v i ω po UDP (port 5005, 20 Hz), Jetson przelicza je na skręt i gaz. Test z kołami w powietrzu udany. Bez komend przez 0,3 s auto staje.

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/cmd_vel_udp.py` | `/cmd_vel` → UDP |
| `rp4/cmd_seq.py` | test: sekwencja komend |
| `jetson/cmd_receiver.py` | UDP → skręt i gaz, pierwsza wersja |
| `jetson/test_cmd_receiver.py` | testy przeliczenia |
| `uslugi/jetracer-bringup.service` | autostart LiDAR-u, T265 i modelu |
| `uslugi/jetracer-most.service` | autostart mostu |
| `uslugi/cmd-receiver.service` | autostart odbiornika |

## Uwagi
- Kabel Ethernet: RP4 10.0.0.1, Jetson 10.0.0.2.
- Gaz 0,20 kręci kołami w powietrzu, ale nie rusza auta na planszy. Stąd krok 2.
- Parametry w tej wersji (R_MIN, gaz) były wstępne, właściwe są w kroku 2.

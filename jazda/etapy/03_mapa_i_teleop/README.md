# 3. Mapa pokoju i sterowanie klawiszami

**Status: DZIAŁA**

## Cel
Zrobić mapę pokoju, po której auto będzie się lokalizować.

## Wynik
Mapa `pokoj_2026-12-11`, rozdzielczość 3 cm, zrobiona ze `slam_no_loop.yaml` Olka. Auto prowadzone klawiszami, start z miejsca Olka.

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/teleop.py` | sterowanie klawiszami |
| `rp4/jedz.sh` | uruchamia `teleop.py` |
| `rp4/pose_to_tf.py` | pozycja T265 → TF, pierwsza wersja |
| `mapy/pokoj_2026-12-11.yaml` | opis mapy |
| `mapy/pokoj_2026-12-11.pgm` | obraz mapy |

## Korzysta też z
Kroki 1 i 2.

## Uwagi
- Pliki `.posegraph` i `.data` (15 MB) są w `kopie\starsze\rp4_2026-12-12_koniec\mapy`.
- Dane ROS 2 na RP4 gubiły się przez pamięć współdzieloną. Pomogło `FASTDDS_BUILTIN_TRANSPORTS=UDPv4`.
- Po zmianie ustawienia mebli albo toru mapę trzeba zrobić od nowa.

# 5b. Okrążenia, lokalizacja AMCL

**Status: DZIAŁA**

## Cel
To samo co w 5a, ale położenie wyznacza AMCL.

## Wynik
3 okrążenia: 18,1 / 17,2 / 16,9 s (według programu), odchyłka średnio 1,2–1,6 cm, największa 7,9 cm. Potwierdzone wzrokowo na torze.

## Przejazdy
| Log `okrazenia_…csv` | Wersja `owal_jazda.py` | Owal | Okr. | Czas [s] | Śr. [cm] | Maks. [cm] | Uwagi |
|---|---|---|---|---|---|---|---|
| 20261212_020958 | 12.12 01:45 | butelki 0,72 | 1,00 | 21 | 1,2 | 7,8 | cały przejazd ok. 3 cm na zewnątrz |
| 20261212_021355 | 12.12 02:12 | butelki 0,69 | 3,00 | 54 | 1,4 | 7,9 | udany, zaakceptowany |

Logi: `pomiary\rp4_logi` (poza repo)

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/owal_jazda.py` | filtr położenia dopasowany do AMCL, okrążenie liczone od dolnej prostej |
| `rp4/amcl_owal.yaml` | AMCL i mapa, **używany do dziś** |
| `kalib/owal.json` | R 0,69 m, **używany do dziś** |

## Korzysta też z
`cmd_receiver.py` (2), mapa (3), `nav2_owal.yaml`, `cmd_vel_udp.py`, `pose_to_tf.py` (5a).

## Uwagi
- Kluczowa zmiana: `laser_min_range` 0,7 m. Osoba idąca z powerbankiem obok auta psuła dopasowanie skanu.
- R zmniejszone o 3 cm, bo auto jechało równo na zewnątrz linii.

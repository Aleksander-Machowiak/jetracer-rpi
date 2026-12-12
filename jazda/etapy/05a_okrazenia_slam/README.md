# 5a. Okrążenia, lokalizacja SLAM Toolbox

**Status: NIE WYSTARCZYŁO**

## Cel
Przejechać okrążenia po owalu z kontrolerem Nav2 (RPP).

## Wynik
Auto robiło okrążenia, ale na łukach wyjeżdżało poza linię. Przyczyną nie był owal ani kontroler, tylko błędne położenie auta na mapie.

## Przejazdy
| Log `okrazenia_…csv` | Wersja `owal_jazda.py` | Owal | Okr. | Czas [s] | Śr. [cm] | Maks. [cm] | Uwagi |
|---|---|---|---|---|---|---|---|
| 20261211_231203 | 11.12 22:56 | butelki 0,72 | 0,52 | 18 | 1,7 | 4,2 | przerwany w połowie; stawał na łukach |
| 20261211_231813 | 11.12 22:56 | butelki 0,72 | 1,00 | 46 | 1,9 | 7,3 | bardzo wolno (46 s), pętla prędkości w moście |
| 20261211_233522 | zmieniona 23:20 | butelki 0,72 | 1,00 | 15 | 3,5 | 15,2 | w 3. łuku wyjechał za pomarańczową linię |
| 20261211_234143 | zmieniona 23:20 | butelki 0,72 | 3,00 | 48 | 3,4 | 14,1 | 3 okrążenia, ale poza linią na łukach |
| 20261212_001516 | zmieniona 23:20 | auto na linii, 10 punktów | 1,00 | 15 | 3,8 | 19,7 | wjeżdżał do środka zamiast na zewnątrz |
| 20261212_002113 | zmieniona 00:16 | auto na linii, 10 punktów | 1,00 | 14 | 5,0 | 16,2 | te same problemy |
| 20261212_002736 | zmieniona 00:16 | auto na linii, 10 punktów | 1,00 | 16 | 4,6 | 19,7 | te same problemy |
| 20261212_003106 | 12.12 00:28 | auto na linii, 10 punktów | 1,00 | 16 | 2,8 | 7,9 | w logu najlepszy, na torze najgorszy: cały 1. łuk za bardzo do środka |
| 20261212_010911 | 12.12 01:04 | pchanie, 69 próbek | 1,00 | 17 | 3,7 | 14,8 | w 3. łuku mocno skręcił do środka |
| 20261212_011555 | 12.12 01:15 | pchanie, 69 próbek | 1,00 | 19 | 4,3 | 16,1 | bez poprawy |
| 20261212_012412 | 12.12 01:22 | pchanie, 69 próbek | 1,00 | 39 | 6,9 | 28,0 | nieważny: kabel na torze uznany za przeszkodę, auto przestawione ręką |
| 20261212_012727 | 12.12 01:22 | pchanie, 69 próbek | 1,00 | 19 | 2,9 | 12,0 | bez wykrywania kolizji w kontrolerze |
| 20261212_013703 | 12.12 01:34 | butelki 0,72 | 1,06 | 20 | 10,4 | 85,7 | skok pozycji T265 o ok. 80 cm |
| 20261212_014101 | 12.12 01:39 | pchanie, 69 próbek | 1,00 | 19 | 1,6 | 7,9 | w logu 1,6 cm, a na torze 2. łuk przy samej krawędzi |

Logi: `pomiary\rp4_logi` (poza repo)

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/owal_jazda.py` | trasa po owalu → kontroler, dojazd z miejsca Olka, stop przy odchyłce > 30 cm; ostatnia wersja dla SLAM |
| `rp4/nav2_owal.yaml` | kontroler Nav2, **używany do dziś** |
| `rp4/slam_lokalizacja.yaml` | SLAM Toolbox w trybie lokalizacji |
| `rp4/cmd_vel_udp.py` | dodana pętla prędkości (domyślnie wyłączona), **używany do dziś** |
| `rp4/pose_to_tf.py` | dodana skala odległości T265, **używany do dziś** |
| `rp4/kal_auto.py` | owal z pozycji auta stawianego na linii |
| `rp4/sonda_luk.py` | zapis pozycji przy pchaniu po linii |
| `rp4/miarka.py` | porównanie T265 z miarką |
| `kalib/owal_auto_na_linii.json` | próba: 10 ustawień auta |
| `kalib/owal_pchanie.json` | próba: pchanie, 69 próbek |
| `kalib/t265.yaml` | wyłącza podwójne TF z kamery |
| `uslugi/jetracer-odomtf.service` | autostart `pose_to_tf.py` |

## Korzysta też z
Kroki 1–4.

## Uwagi
- **Mała odchyłka w logu nie oznacza dobrego przejazdu.** O 01:41 log pokazał 1,6 cm, a auto jechało przy krawędzi toru. Log liczy odchyłkę z tej samej lokalizacji, która się myliła.
- SLAM przy szybszym pchaniu mylił się na łukach o 18–23 cm.
- T265 na RP4 zawyżała odległość o ok. 10%, stąd skala 0,88.
- Wykrywanie kolizji w kontrolerze wyłączone: kabel na torze zatrzymywał auto.
- Wersji `owal_jazda.py` z 23:20 i 00:16 nie udało się odzyskać. Pozostałe są w `kopie\starsze\wersje_plikow`.

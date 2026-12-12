# Przejazd 12.12.2026, 14:08: 10 okrążeń na MPPI z przestawianymi butelkami

Jeden ciągły przejazd. Po minięciu butelek zespół przestawiał je w inne miejsca. Ostatni przejazd na tym aucie.

## Najważniejsze liczby
| | |
|---|---|
| Okrążenia | 10 z 10, auto dojechało do mety |
| Czas okrążenia bez postoju | 14,1–16,7 s (9 okrążeń) |
| 9. okrążenie | 188,1 s, w tym 170 s postoju (165,3 + 4,8 s) |
| Czas jazdy bez postojów, droga, średnia prędkość | 152 s, 58,4 m, 0,38 m/s |
| Odchyłka od środka toru, razem z objazdami | średnio 7,8 cm, najwięcej 33,4 cm |
| Minięte przeszkody | 56 (29 od zewnątrz, 27 od środka) |
| Odstęp od przeszkody | mediana 3,5 cm, połowa minięć w zakresie 2,3–6,0 cm |
| Minięcia bliżej niż 2 cm | 13, z tego 7 bliżej niż 0,5 cm |
| Nowe przeszkody według programu | 80: LiDAR 71, kamera 8, oba naraz 1 |
| Typowa odległość pierwszego wykrycia | LiDAR 1,9 m, kamera 0,94 m |
| Pierwsza decyzja programu | od środka 39, od zewnątrz 29, prosto 8, STOP 4 |
| Zgodność LiDAR-u z mapą | średnio 79%, najmniej 56–57% (próg zatrzymania 55%) |
| CPU w jeździe | RP4 72%, Jetson 29% (całe urządzenie) |
| Bateria silników | 11,83 → 11,70 V |

## Tabele (`tabele`, otwierają się w Excelu)
| Plik | Co zawiera |
|---|---|
| `01_okrazenia.csv` | podsumowanie każdego okrążenia i całości |
| `02_trajektoria_7hz.csv` | pozycja, kąt, odchyłka, prędkość, zgodność z mapą, liczba wykrytych przeszkód |
| `03_sterowanie_i_zuzycie_1hz.csv` | prędkość i skręt wysłane do Jetsona, gaz, bateria, PWM, CPU obu urządzeń |
| `04_decyzje.csv` | każda nowa przeszkoda i pierwsza decyzja programu, STOP i ruszenie |
| `05_miniecia_przeszkod.csv` | każda minięta przeszkoda: miejsce, strona, odstęp |
| `06_postoje.csv` | dwa postoje z czasem i miejscem |
| `07_wykrycia.csv` | wszystkie wykrycia: miejsce i czujnik |

Tabele odtworzy polecenie: `python narzedzia\opracuj_przejazd.py <ten folder>` (z folderu `jetracer`).

## Pozostałe foldery (poza repo)
- `surowe`: oryginalne logi programu: pozycje, pełne skany LiDAR-u i kamery, wykrycia, konsola, historia panelu.
- `ros_logi`: dzienniki węzłów ROS. `system`: dzienniki Jetsona i RP4, statystyki obciążenia RP4.
- `konfiguracja`: programy, mapa, kalibracja i parametry MPPI odczytane z działającego systemu zaraz po jeździe.

## Jak czytać te dane
- **Odchyłka to nie błąd kontrolera.** Liczy się od środka toru, więc objazd też ją zwiększa. Do oceny samego kontrolera służą czyste przejazdy: MPPI `20261212_130626` (2,4 cm) i RPP `20261212_115417` (2,0 cm).
- **Odchyłka pochodzi z lokalizacji auta (AMCL)**, czyli z tego samego źródła, które prowadzi jazdę. Niezależnego pomiaru nie było.
- **Odstęp policzono ze skanów LiDAR-u** i obrysu auta 30 × 20 cm. Przy wartościach bliskich 0 nie da się stwierdzić, czy auto dotknęło butelki.
- **Prędkość wysłana do Jetsona** jest już po regulatorze prędkości. MPPI zadawał 0,30–0,31 m/s, a auto jechało średnio 0,38 m/s.
- **Decyzje** w tabeli 04 są wstępne. Program mógł je zmienić, gdy podjechał bliżej. Ostateczną stronę pokazuje tabela 05.
- Dwie z 80 decyzji nie mają godziny, bo nie dało się ich jednoznacznie dopasować. Godziny z różnych urządzeń zgadzają się do ok. 1 s.
- Przyczyny długiego postoju nie znamy. Program widział coś 4 cm od środka trasy.

## Czego nie ma
- **Koszty trajektorii MPPI.** Ta wersja Nav2 (1.3.13) ich nie udostępnia. Wagi kosztów są w `konfiguracja\rp4\nav2_mppi.yaml`.
- **Trajektorie rozważane przez MPPI.** Podgląd był wyłączony, żeby nie obciążać RP4.
- **Planowana trasa objazdu w każdej chwili.** Próba odtworzenia ze skanów dawała czasem inną stronę objazdu niż w jeździe, więc jej nie zapisano.
- **Pobór prądu.** Auto mierzy tylko napięcie baterii.

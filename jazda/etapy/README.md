# Etapy podejścia 2

Każdy folder to jeden krok: pliki w wersji z tamtej chwili, wynik z logów i uwagi. Folder zawiera tylko pliki dodane lub zmienione w danym kroku, resztę wymienia sekcja „Korzysta też z”.

| Krok | Folder | Co osiągnięto | Status |
|---|---|---|---|
| 0 | [00_stan_od_olka](00_stan_od_olka/README.md) | czujniki, model, SLAM, planowanie w RViz | punkt wyjścia |
| 1 | [01_most_rp4_jetson](01_most_rp4_jetson/README.md) | komenda z RP4 rusza kołami | działa |
| 2 | [02_pomiary_napedu](02_pomiary_napedu/README.md) | najmniejszy gaz i promień skrętu | działa |
| 3 | [03_mapa_i_teleop](03_mapa_i_teleop/README.md) | mapa pokoju, jazda klawiszami | działa |
| 4 | [04_kalibracja_owalu](04_kalibracja_owalu/README.md) | położenie toru z 8 butelek | działa |
| 5a | [05a_okrazenia_slam](05a_okrazenia_slam/README.md) | okrążenia ze SLAM, wyjazdy poza linię | **nie wystarczyło** |
| 5b | [05b_okrazenia_amcl](05b_okrazenia_amcl/README.md) | 3 okrążenia z AMCL, średnio 1,2–1,6 cm | działa |
| 6 | [06_przeszkody_lidar](06_przeszkody_lidar/README.md) | objazd i STOP, sam LiDAR | działa |
| 7 | [07_t265_na_jetsonie](07_t265_na_jetsonie/README.md) | kamera i dysparycja na Jetsonie | działa |
| 8 | [08_fuzja_lidar_kamera](08_fuzja_lidar_kamera/README.md) | przeszkoda 7 cm wykryta kamerą, testy ciągłe przerwane | częściowo |
| 9 | [09_omijanie_wielu_przeszkod](09_omijanie_wielu_przeszkod/README.md) | 3 okrążenia po ok. 14–15 s, do 6 przeszkód, bez postojów | działa |
| 10 | [10_mppi](10_mppi/README.md) | MPPI zamiast RPP: pusty tor 12,8–13,7 s; z 6 butelkami 14,3–15,0 s bez postojów; 10 okrążeń z przestawianymi butelkami | działa |
| 11 | [11_handover](11_handover/README.md) | skrypty do wgrania i uruchomienia, instrukcja dla nowej osoby | sprawdzone bez auta |

**Najlepsza wersja do jazdy: krok 10** (w `rp4/` i `jetson/` są te same programy, po kroku 11 bez haseł w skryptach). Kontroler przełącza `~/start.sh rpp` albo `~/start.sh mppi`.

- Wszystkie 43 przejazdy w jednej tabeli: `przejazdy.csv` (otwiera się w Excelu).
- Wszystkie odzyskane wersje plików, także pośrednie: `kopie\starsze\wersje_plikow` (poza repo).
- Czas w tabelach to cały przejazd z dojazdem na tor, więc jest dłuższy niż czas okrążenia podany przez program.
- Odchyłka pochodzi z lokalizacji auta, nie z niezależnego pomiaru.

## Nowy krok
1. Skopiuj do nowego folderu pliki, które się zmieniły.
2. Dopisz `README.md` w tym samym układzie: cel, wynik, przejazdy, pliki, uwagi.
3. Dodaj wiersz tutaj i w `przejazdy.csv`.

# JetRacer, podejście 2 (LiDAR + T265)

Wszystko w tym folderze dotyczy podejścia 2. Podejście 1 (kamera CSI i sieci neuronowe) jest w osobnym repo: `github.com/rumcajzzzz/JetRacer`.

| Folder | Co tu jest |
|---|---|
| `HANDOVER.md` | **zacznij tutaj**: od podłączenia do jazdy, wszystkie tryby |
| `laptop/` | skrypty na laptopa: połączenie, wgranie, uruchomienie |
| `rp4/` | najnowsze pliki dla Raspberry Pi 4 (z usługami, mapą i kalibracją) |
| `jetson/` | najnowsze pliki dla Jetsona |
| `etapy/` | historia krok po kroku: pliki, wyniki, uwagi |
| `narzedzia/` | diagnostyka i panel, nic nie rusza silnikami |
| `pomiary/` | tabele z ostatniego przejazdu: 10 okrążeń na MPPI |
| `docs/architektura.html` | schematy architektury, otwórz w przeglądarce |
| `INSTRUKCJA.md` | co się uruchamia po kolei, RViz, zmiany względem wersji Olka, inny pokój |

## Pliki potrzebne do jazdy

| Plik | Gdzie | Rola | Krok |
|---|---|---|---|
| `start.sh` | RP4 | uruchamia wszystko poza jazdą | 9 |
| `jazda.sh` | RP4 | restart AMCL i start jazdy | 6, 8, 9 |
| `owal_jazda.py` | RP4 | główny program: trasa, objazd, STOP | 5a–9 |
| `przeszkody.py` | RP4 | wykrywanie przeszkód, używany przez `owal_jazda.py` | 6, 8, 9 |
| `poza_startu.py` | RP4 | podaje AMCL miejsce startu | 8 |
| `kal_auto.py` | RP4 | odczyt położenia, używany przez `jazda.sh sprawdz` | 5a |
| `owal_fit.py` | RP4 | obliczenia owalu, używane przez `kal_auto.py` i `kalibracja.py` | 4 |
| `nav2_owal.yaml` | RP4 | ustawienia kontrolera Nav2 | 5a |
| `nav2_mppi.yaml` | RP4 | ustawienia kontrolera MPPI (`start.sh mppi`) | 10 |
| `symulacja.sh`, `symulacja.py` | RP4 | próba kontrolera bez silników | 10 |
| `amcl_owal.yaml` | RP4 | ustawienia AMCL i mapa | 5b |
| `pose_to_tf.py` | RP4 | pozycja T265 → TF i prędkość | 3, 5a |
| `cmd_vel_udp.py` | RP4 | komendy do Jetsona | 1, 5a |
| `t265_most.py` | RP4 | odbiera dane kamery z Jetsona | 7 |
| `cmd_receiver.py` | Jetson | komendy → skręt i gaz | 1, 2 |
| `t265_jetson.py`, `t265_start.sh` | Jetson | pozycja i skan z T265 | 7, 8 |
| `uslugi/` | oba | autostart i nakładki usług | 1, 5a, 7, 9 |
| `kalib/owal.json`, `kalib/t265.yaml` | RP4 | położenie owalu, ustawienia T265 | 5a, 5b |
| `mapy/pokoj_2026-12-11.*` | RP4 | mapa pokoju dla AMCL | 3 |
| `ros2_ws/jetracer_bringup.launch.py` | RP4 | launch Olka z argumentem `t265` | 7 |

## Pliki pomocnicze, niepotrzebne do jazdy

| Plik | Rola | Krok |
|---|---|---|
| `podglad.py`, `podglad.html`, `costmap_podglad.yaml` | mapa na żywo, port 8080 | 6, 8 |
| `owal_od_startu.py` | owal od miejsca startu po zmianie pokoju, bez butelek | 9 |
| `t265_tryb.sh` | przełącza kamerę między Jetsonem a RP4 | 7 |
| `tylko_rp4.sh` | wersja z oboma czujnikami na RP4: mapowanie, SLAM, AMCL | 3, 5a, 6 |
| `teleop.py` | sterowanie klawiszami | 3 |
| `cmd_seq.py` | test komend | 1 |
| `measure.py` | pomiar gazu i promienia skrętu | 2 |
| `kalibracja.py` | kalibracja owalu z butelek | 4 |
| `sonda_luk.py`, `miarka.py` | szukanie błędu lokalizacji | 5a |
| `test_cmd_receiver.py`, `test_owal_fit.py`, `test_przeszkody.py` | testy | 1, 4, 9 |

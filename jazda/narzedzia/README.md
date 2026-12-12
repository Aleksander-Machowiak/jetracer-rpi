# Narzędzia diagnostyczne (12.12.2026)

Uruchamiane na RP4 z `/tmp` (scp, potem `python3 /tmp/<plik>`, z `FASTDDS_BUILTIN_TRANSPORTS=UDPv4` i `source /opt/ros/jazzy/setup.bash`). Żadne nie rusza silników.

- `pudlo.py` – odległość przeszkody przed autem: kamera (`/camera_scan`) vs LiDAR (`/scan`) w base_link; użyte do skali głębi 1,17.
- `porownaj.py` – punkty kamery i LiDAR-u przed autem, najbliższy punkt LiDAR-u do każdego punktu kamery.
- `wykryj.py` – wykrywanie przeszkód na postoju (LiDAR / kamera / fuzja) tym samym kodem co `owal_jazda.py`.
- `punkty.py` – lista punktów kamery i LiDAR-u, które wpadają w pas toru (szukanie duchów).
- `pchanie.py` – zapis T265 vs AMCL podczas pchania auta ręką (skala T265). Uwaga: plik zapisuje się dopiero na końcu czasu.
- `teraz.py` – bieżące odom→base_link, odom→camera, map→base_link.
- `dopasuj.py` – jak skan LiDAR-u pasuje do mapy w pozycji AMCL i przesuniętej (czy AMCL ma rację).
- `dryf.py` – co 2 s odom→base, map→odom, map→base (dryf na postoju).
- `skoki.py` – skoki w `/camera/pose/sample` i aktualizacje `/amcl_pose` na postoju.
- `bench.py` – czas SGBM + remap na RP4 na sztucznych klatkach.
- `fake.py` (Jetson) + `test_most.sh` (RP4) – test mostu UDP sztucznymi pakietami (tematy przemapowane na /test/...).
- `orient.sh` – szybki przegląd RP4 (tematy, cv2, CPU).

## Opracowanie przejazdu (laptop)
- `opracuj_przejazd.py <folder przejazdu>` – z logów w `surowe`, `system` i `konfiguracja` robi 7 tabel w `tabele`. Wzór folderu: `pomiary\przejazd_2026-12-12_1408_10_okrazen`.

## Panel diagnostyczny (`panel/`)
- Start na laptopie: `panel/panel.bat` → http://localhost:8090 (`/plan` = strona architektury z notatek).
- Tylko odczyt, bez przycisków. Na urządzeniach nie zapisuje kodu (czytniki idą przez SSH na wejście Pythona), tworzy tylko `/tmp/panel_czytnik.pid`.
- `czytnik_jetson.py`: bateria INA219, rejestry PWM silnika i serwa, dziennik cmd-receiver, alarmy zasilania, log kamery.
- `czytnik_rp4.py`: węzeł ROS `panel_czytnik` (częstotliwości tematów, AMCL, ostrzeżenia /rosout), usługi, tmux, konsola jazdy.
- Obciążenie w spoczynku (12.12, 60 s): Jetson 2 % jednego rdzenia, RP4 6 % jednego rdzenia i 70 MB. W jeździe niezmierzone.

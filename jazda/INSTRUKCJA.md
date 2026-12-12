# JetRacer, podejście 2: uruchomienie krok po kroku

Pierwsza instalacja, tryby jazdy i typowe błędy są w `HANDOVER.md`. Tutaj te same kroki bez skryptów z `laptop/`.

Polecenia `ssh` działają tak samo w PowerShellu na Windowsie i w terminalu Ubuntu. Na laptopie nie trzeba instalować ROS 2. Potrzebne są to konkretne auto i ta sama sieć Wi‑Fi.

> Status 12.12.2026, 14:00: wszystko wgrane i sprawdzone na aucie. Kontroler zmienia `./start.sh mppi` albo `./start.sh rpp` (zostaje po restarcie). Okno zasłonięte, bo słońce oślepia kamerę. Auto musi stać dokładnie na taśmie u Olka, program tego nie sprawdzi.

## 1. Przed startem
1. Włącz RP4 i Jetsona, odczekaj ok. 1 minutę. Kabel Ethernet łączy oba urządzenia, kamera T265 jest w Jetsonie.
2. Postaw auto na taśmie startowej (to samo miejsce co przy mapowaniu Olka) i odsuń się od LiDAR-u.
3. Bateria silników powinna mieć ponad 11 V (widać ją w panelu, punkt 5).

## 2. Uruchomienie, silniki stoją

    ssh jetson@192.168.1.28 ./t265_start.sh
    ssh rb_jetracer@192.168.1.27 ./start.sh

Na końcu wszystkie wiersze powinny mieć `OK`. Sam stan: `./start.sh stan`.

## 3. Jazda, silniki ruszają

    ssh -t rb_jetracer@192.168.1.27 ./jazda.sh 3

Liczba to okrążenia. **Ctrl+C zatrzymuje auto.** Z drugiego terminala:

    ssh rb_jetracer@192.168.1.27 ./jazda.sh stop

Jeśli program odmówi startu, auto stoi za daleko od taśmy albo ktoś zasłania LiDAR. Popraw i powtórz.

## 4. Koniec

    ssh rb_jetracer@192.168.1.27 ./start.sh stop
    ssh jetson@192.168.1.28 ./t265_start.sh stop

## 5. Podgląd
- Mapa na żywo w przeglądarce: http://192.168.1.27:8080
- Panel obu urządzeń: `narzedzia/panel/panel.bat` na laptopie, potem http://localhost:8090

## 6. Co się uruchamia i w jakiej kolejności

| Nr | Gdzie | Co | Czyta | Wysyła |
|---|---|---|---|---|
| samo | RP4 | `jetracer-bringup`: LiDAR i model auta (launch Olka z `t265:=false`) | | `/scan`, `/tf_static` |
| samo | RP4 | `jetracer-odomtf`: `pose_to_tf.py` | `/camera/pose/sample` | `/tf` (odom → kamera), `/odom_20hz` |
| samo | RP4 | `jetracer-most`: `cmd_vel_udp.py` | `/cmd_vel`, `/odom_20hz` | UDP 5005 do Jetsona |
| samo | Jetson | `cmd-receiver`: `cmd_receiver.py` | UDP 5005 | silnik i serwo |
| 1 | Jetson | `t265_start.sh`: `t265_jetson.py` | kamera T265 | UDP 5006 pozycja, 5007 skan |
| 2 | RP4 | sesja `most`: `t265_most.py` | UDP 5006, 5007 | `/camera/pose/sample`, `/camera_scan` |
| 3 | RP4 | sesja `nav`: `controller_server`, plik `nav2_owal.yaml` (RPP) albo `nav2_mppi.yaml` (MPPI) | akcja `follow_path`, `/tf`, `/odom_20hz` | `/cmd_vel` |
| 4 | RP4 | sesja `loc`: `map_server` i `amcl`, plik `amcl_owal.yaml` | `/scan`, `/tf` | `/map`, `/amcl_pose`, `/tf` (map → odom) |
| 5 | RP4 | sesja `cm`: mapa kosztów do podglądu, plik `costmap_podglad.yaml` | `/scan`, `/tf` | `/costmap` |
| 6 | RP4 | sesja `podglad`: `podglad.py` | `/costmap`, `/scan`, `/camera_scan` | strona :8080 |
| 7 | RP4 | `jazda.sh`: ponownie uruchamia `loc`, potem `owal_jazda.py` | `/tf`, `/scan`, `/camera_scan`, `kalib/owal.json` | akcja `follow_path` |

## 7. Dla Olka: co się zmieniło
- **Nie uruchamiaj ręcznie `jetracer_bringup.launch.py`.** Usługa robi to po włączeniu. Drugi egzemplarz będzie walczył o port LiDAR-u.
- T265 jest w Jetsonie. Powrót do kamery w RP4: przełóż kabel i wykonaj `./t265_tryb.sh rp4`, z powrotem `./t265_tryb.sh jetson 1.0`.
- Mapa: zamiast `map03_1` jest `~/mapy/pokoj_2026-12-11.yaml`, zrobiona Twoim `slam_no_loop.yaml`.
- Położenie: zamiast SLAM Toolbox działa AMCL na gotowej mapie.
- Owal: zamiast `/track_path` jest plik `~/kalib/owal.json`. Trasę wysyła `owal_jazda.py` prosto do kontrolera.
- **Mapa kosztów z tunelem (`map03_oval`, Planner Server, Smoother) nie bierze udziału w jeździe.** Pliki zostały w `~/ros2_ws`. Przeszkody omija `owal_jazda.py`, przesuwając trasę.
- `/costmap` to inna mapa kosztów: powstaje na żywo z LiDAR-u i służy tylko do podglądu.
- Przed testami z Twojej instrukcji (sekcje 5–8) wykonaj `./start.sh stop`. Inaczej będą dwa węzły `map_server` i dwa źródła położenia auta.

## 8. RViz
**Ubuntu z ROS 2 Jazzy** w tej samej sieci Wi‑Fi (tak pracował Olek):

    source /opt/ros/jazzy/setup.bash
    rviz2

Ustaw `Fixed Frame: map` i dodaj: `Map` z `/map`, `Map` z `/costmap`, `LaserScan` z `/scan` i `/camera_scan` (Reliability: Best Effort), `TF`. Konfiguracje Olka są w `Konfiguracje Rviz.zip` w jego repo. Trzeba w nich zmienić nazwę tematu mapy kosztów. Ten wariant nie był sprawdzony od czasu zmian.

**Windows:** użyj podglądu :8080. RViz w WSL na Windows 10 otworzy się po instalacji ROS 2, ale sieć WSL nie przepuści danych z RP4 bez dodatkowej konfiguracji.

## 9. Inny pokój
Owal leży na planszy zawsze tak samo względem taśmy startowej, więc butelek nie trzeba powtarzać. **Ta procedura nie była jeszcze sprawdzona.**

1. Zrób nową mapę, zaczynając z taśmy startowej.
2. Wróć na taśmę, ustaw auto równo i przy działającym SLAM uruchom `python3 ~/owal_od_startu.py zapisz`.
3. Wpisz nazwę nowej mapy w `amcl_owal.yaml` i `owal_jazda.py` (`--mapa`), a w `costmap_podglad.yaml` początek mapy.
4. Przejedź okrążenie próbne. Jeśli auto zjeżdża coraz bardziej na końcu toru, powtórz krok 2 z poprawką kąta w stopniach, np. `python3 ~/owal_od_startu.py 1.5 zapisz`.

Najważniejszy jest kąt ustawienia auta: 1° to ok. 4 cm na dalekim końcu toru.

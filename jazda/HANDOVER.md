# Handover: JetRacer, podejście 2

Auto jeździ po owalu toru Waveshare i omija przeszkody. RP4 planuje i wyznacza położenie, Jetson steruje silnikiem i serwem.

> Programy do jazdy były sprawdzone na aucie 12.12.2026. Skrypty z `laptop/` i `rp4/tylko_rp4.sh` powstały później i były sprawdzone tylko na atrapach. Przy pierwszym użyciu trzymaj koła w powietrzu.

## 1. Co jest potrzebne
- JetRacer z Jetsonem Nano, RP4, LiDAR-em RPLIDAR A1 i kamerą T265.
- Karta RP4 z obrazem od Olka: Ubuntu 24.04, ROS 2 Jazzy, `~/ros2_ws`, `~/t265_ws`. Karta Jetsona z JetPack 4.5, pakietem `jetracer` i librealsense 2.50. Skrypty nie instalują tych systemów.
- Plansza z taśmą startową.
- Laptop z terminalem Bash: Ubuntu albo Git Bash na Windowsie. ROS 2 na laptopie jest potrzebny tylko do RViz (`laptop/jetracer_laptop_ubuntu2404_setup.sh`).

## 2. Sieć (raz)
| Połączenie | Adres |
|---|---|
| kabel Ethernet, RP4 | 10.0.0.1/24, bez bramy |
| kabel Ethernet, Jetson | 10.0.0.2/24, bez bramy |
| Wi‑Fi | laptop, RP4 i Jetson w tej samej sieci |

RP4, w `/etc/netplan/50-cloud-init.yaml` pod `network: ethernets:`, potem `sudo netplan apply`:

    eth0:
      optional: true
      dhcp4: true
      addresses: [10.0.0.1/24]

Jetson:

    sudo nmcli con mod "Wired connection 1" ipv4.method manual ipv4.addresses 10.0.0.2/24 ipv4.gateway "" ipv4.never-default yes
    sudo nmcli con up "Wired connection 1"

Gdy nie ma Wi‑Fi: RP4 przez adapter USB–UART, Jetson przez kabel USB, oba 115200 (PuTTY albo `laptop/uart.ps1`).

## 3. Połączenie i wgranie (raz)
1. Wpisz adresy Wi‑Fi do `laptop/ustawienia.env`.
2. Wgraj klucz SSH i sprawdź połączenie. Usługi pokażą `BLAD`, dopóki ich nie wgrasz.

       cd laptop
       ./polacz.sh klucz

3. Wgraj pliki. Skrypt zapyta o hasło sudo na obu urządzeniach i ustawi tryb z kamerą na Jetsonie.

       ./wgraj.sh
       ./polacz.sh

Kalibracja owalu, która jest już na RP4, zostaje. Nadpisuje ją dopiero `./wgraj.sh --kalibracja`.

## 4. Jazda
Przed każdą jazdą:
- auto dokładnie na taśmie startowej, program nie wykryje złego ustawienia,
- okno zasłonięte, bo słońce oślepia T265,
- ludzie co najmniej 0,7 m od auta,
- bateria silników powyżej 11 V (poniżej ok. 10,5 V auto staje na zakrętach).

Skrypt sam przygotuje wszystko i ruszy dopiero po wpisaniu `start`. **Ctrl+C zatrzymuje auto**, z drugiego terminala `./jedz.sh stop`.

### Podział RP4 + Jetson (wersja końcowa)
T265 jest wpięta do Jetsona, a ten liczy też skan z dysparycji.

| Polecenie | Co robi |
|---|---|
| `./jedz.sh mppi 3` | 3 okrążenia na MPPI z omijaniem |
| `./jedz.sh rpp 3` | 3 okrążenia na RPP z omijaniem |
| `./jedz.sh mppi 3 --bez-przeszkod` | sam owal |

### Oba czujniki na RP4 (pierwsza wersja)
Przełóż T265 do RP4 (niebieski port USB), potem `./jedz.sh kamera rp4`. Jetson tylko steruje silnikami. Nie ma skanu z kamery, więc auto nie widzi przeszkód niższych niż ok. 11 cm.

| Polecenie | Co robi |
|---|---|
| `./jedz.sh rp4-amcl 3` | AMCL, RPP, omijanie samym LiDAR-em (krok 6, działało) |
| `./jedz.sh rp4-slam 3` | SLAM Toolbox, RPP, bez omijania (krok 5a, wyjeżdżało poza linię) |

- Programy jazdy pochodzą z tamtych kroków i leżą na RP4 w `~/etapy`.
- Pętla prędkości w `jetracer-most` jest teraz włączona, w krokach 5a i 6 nie była.
- `rp4-slam` potrzebuje plików `pokoj_2026-12-11.posegraph` i `.data` w `~/mapy`. Mają 15 MB i nie ma ich w repo. Można je zrobić od nowa (punkt 5).
- Powrót: kabel do Jetsona i `./jedz.sh kamera jetson`.

### Pozostałe
| Polecenie | Co robi |
|---|---|
| `./jedz.sh symulacja mppi` | próba kontrolera bez silników |
| `./jedz.sh teleop` | sterowanie klawiszami |
| `./jedz.sh stan` | co działa |
| `./jedz.sh koniec` | zatrzymuje wszystko |

Podgląd: mapa na żywo `http://<adres RP4>:8080`, panel obu urządzeń `narzedzia/panel/panel.bat`, potem http://localhost:8090.

## 5. Nowa mapa
W trybie z dowolnym położeniem kamery, auto na taśmie startowej, na RP4:

    ./start.sh stop
    ./tylko_rp4.sh mapa
    ./tylko_rp4.sh zapisz nowa_mapa
    ./tylko_rp4.sh stop

Między `mapa` a `zapisz` przejedź pokój klawiszami (`./jedz.sh teleop`). Gdy kamera jest na Jetsonie, przed `mapa` musi działać `./t265_start.sh` na Jetsonie i `python3 ~/t265_most.py` na RP4.
Potem popraw położenie owalu i nazwę mapy: `INSTRUKCJA.md`, punkt 9.

## 6. Gdy coś nie działa
| Objaw | Przyczyna i rozwiązanie |
|---|---|
| `brak pozycji z kamery` | po restarcie Jetsona uruchom `./t265_start.sh`; sprawdź kabel Ethernet |
| T265 w RP4 niewidoczna, w `lsusb` jest Intel Myriad | wyjmij i włóż kamerę; tak jest po każdym restarcie RP4 |
| `ODMOWA STARTU` | auto nie stoi na taśmie albo ktoś zasłania LiDAR |
| zła data na RP4 po włączeniu | odczekaj ok. 2 minuty |
| auto buczy i nie rusza | słaba bateria silników |
| auto staje przed pustym miejscem | ktoś stoi przy torze, kamera widzi nogi |
| RP4 się restartuje | zbyt słabe zasilanie, potrzebne 5 V / 3 A |
| auto jedzie po przejeździe w złe miejsce | zatrzymaj, postaw na taśmie i uruchom od nowa |

Auto zatrzymuje się samo, gdy: Jetson nie dostaje komend przez 0,3 s, odchyłka od trasy przekroczy 30 cm albo skan LiDAR-u przestanie pasować do mapy.

## 7. Gdzie szukać dalej
- Rola każdego pliku: `README.md`.
- Co się uruchamia i w jakiej kolejności: `INSTRUKCJA.md`.
- Jak doszliśmy do tej wersji i wyniki przejazdów: `etapy/README.md`.

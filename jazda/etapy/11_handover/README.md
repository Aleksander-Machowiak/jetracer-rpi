# 11. Handover

**Status: SPRAWDZONE BEZ AUTA**

## Cel
Ktoś spoza zespołu ma wgrać projekt i uruchomić wybrany tryb jazdy.

## Wynik
Polecenia wpisywane dotąd ręcznie przez SSH są w skryptach. Wgrywanie i wszystkie tryby przeszły próbę na atrapach `ssh`, `scp` i `systemctl`. Na prawdziwym aucie nikt ich nie uruchomił, bo dostęp skończył się 12.12.2026.

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `HANDOVER.md` | instrukcja od zera |
| `laptop/ustawienia.env` | adresy i loginy |
| `laptop/polacz.sh` | klucz SSH i sprawdzenie połączenia |
| `laptop/wgraj.sh` | kopiuje pliki i instaluje usługi |
| `laptop/jedz.sh` | uruchamia wybrany tryb |
| `laptop/uart.ps1` | polecenia przez kabel szeregowy, gdy nie ma sieci |
| `rp4/tylko_rp4.sh` | wersja z oboma czujnikami na RP4 |
| `rp4/t265_tryb.sh` | usunięte hasło, `sudo` pyta o nie samo |
| `rp4/uslugi`, `rp4/kalib`, `rp4/mapy`, `rp4/ros2_ws` | zebrane z wcześniejszych kroków |
| `narzedzia/panel/panel.py` | adresy z `ustawienia.env` |

## Uwagi
- Programy do jazdy (`owal_jazda.py`, `przeszkody.py`, `start.sh`, `jazda.sh`) są bez zmian.
- Pliki w folderach kroków 0–10 zostały takie, jakie były na aucie.

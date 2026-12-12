# 10. MPPI zamiast RPP

**Status: DZIAŁA na pustym torze i z 6 butelkami.** RPP zostaje jako działająca wersja.

## Co to zmienia
Zmienia się tylko kontroler, czyli to, jak auto trzyma się wyznaczonej trasy. Wykrywanie przeszkód i wybór strony objazdu dalej robi `przeszkody.py`, więc oba kontrolery porównujemy na tej samej trasie. Mapa kosztów w tej wersji nie wpływa na MPPI.

## Ustawienia (`nav2_mppi.yaml`)
Model Ackermanna, promień skrętu min. 0,33 m, 1500 trajektorii, horyzont 2 s (20 kroków po 0,1 s), prędkość zadana 0,30–0,31 m/s, 10 Hz.

## Symulacja na RP4 (`symulacja.sh`, bez silników, osobna domena ROS)
2 okrążenia, dojazd z miejsca Olka, 6 wirtualnych butelek, STOP i koniec trasy. Model auta jest uproszczony, więc liczby służą tylko do porównania.

| Warunki | RPP: średnio / maks. | MPPI: średnio / maks. |
|---|---|---|
| opóźnienie 0,15 s | 0,8 / 3,5 cm | 1,9 / 6,8 cm |
| opóźnienie 0,20 s, auto szybsze o 40% | 1,6 / 7,8 cm | 2,6–2,9 / 8,9–12,1 cm |
| obciążenie (jeden rdzeń) | 6% | 11–12% |

Odchyłka liczona od zaplanowanej trasy razem z objazdami.

## Jazda po pustym torze (po 3 okrążenia)

| | RPP (`okrazenia_20261212_115417.csv`) | MPPI (`okrazenia_20261212_130626.csv`) |
|---|---|---|
| Czas okrążeń | 14,4 / 14,0 / 14,0 s | 13,7 / 12,9 / 12,8 s |
| Odchyłka średnia | 2,0 cm | 2,4 cm |
| Odchyłka w 95% czasu poniżej | 3,6 cm | 5,0 cm |
| Odchyłka największa | 7,8 cm | 8,0 cm |

Czasów nie można porównywać wprost: przy MPPI bateria była świeżo po ładowaniu (ok. 12,6 V, przy RPP ok. 11,8 V), a prędkość zadana wynosiła do 0,31 zamiast 0,30 m/s. Odchyłka pochodzi z lokalizacji auta, a nie z niezależnego pomiaru. Po jednym przejeździe na kontroler.

## Jazda z 5 butelkami (`okrazenia_20261212_131356.csv`)
- 3 pełne okrążenia po 18,5 / 13,6 / 13,8 s, żadna butelka nie potrącona, odstęp 4–8 cm.
- Na 1. okrążeniu jeden zbędny STOP (ok. 2 s): LiDAR raz zobaczył coś z 1,9 m, prawdopodobnie osobę przy torze, a program trzymał to w pamięci bez potwierdzenia. Poprawka w `przeszkody.py` (`forget`): przeszkoda widziana mniej niż 3 razy i nieobecna w 5 kolejnych odczytach jest usuwana. Na 4 nagraniach usunęła tylko 4 takie odczyty, wszystkie butelki zostały.
- Na 1. okrążeniu auto minęło 3 butelki szerokim łukiem od środka toru (ok. 30 cm i więcej), na 3. te same minęło od zewnątrz zjazdem 7–10 cm. Auto się nie uczy, przyczyny były dwie:
  - kamera z ponad 1 m widziała ścianę 13–20 cm za blisko i poszerzała butelkę, więc wydawało się, że z zewnątrz nie ma miejsca;
  - niedokładne odczyty z daleka ważyły przy wyborze strony tyle samo co późniejsze, dokładniejsze.
- Poprawka w `przeszkody.py`: kamera z ponad 1 m nie poszerza tego, co widzi LiDAR (niskie przeszkody, których LiDAR nie widzi, wykrywa jak wcześniej), a przed wyborem strony liczy się 8 ostatnich odczytów. W odtworzeniu tego przejazdu dwie z trzech butelek auto mija na 1. okrążeniu zjazdem 8 cm. Trzecia, na górnej prostej, dalej wymaga ok. 30 cm, bo od ściany zostałoby mniej niż 8 cm.
- Ustawienie butelek było inne niż w przejeździe RPP z 12:18, więc czasów i odchyłek nie porównujemy wprost.
- Rysunek: `pomiary\zdjecia\mppi_omijanie_3_okrazenia_2026-12-12_1313.png`. Zygzaki w prawym dolnym rogu to błąd dopasowania skanów na rysunku, zapisana trasa auta jest gładka.

## Nieudany przejazd z butelkami (`okrazenia_20261212_132742.csv`)
- Auto słusznie zatrzymało się przed butelką nr 1 (ok. 3 cm od środka trasy) i ruszyło po jej zabraniu.
- Po ruszeniu T265 podawała 0,1-0,2 m/s, a z dopasowania LiDAR-u do mapy wychodzi ok. 0,7 m/s. Pętla prędkości dodawała gazu, a program myślał, że auto jest jeszcze na prostej, więc nie skręcił. Błąd pozycji doszedł do ok. 1,4 m. T265 cały czas zgłaszała najwyższą pewność (3). AMCL tego nie poprawił.
- Dlaczego T265 się pomyliła, nie wiadomo na pewno. Najbardziej prawdopodobne: ktoś zabierał butelkę tuż przed kamerą, gdy auto stało. Kontroler (MPPI) nie miał z tym związku.
- Dodana kontrola w `owal_jazda.py`: jeśli w 3 kolejnych skanach mniej niż 55% punktów LiDAR-u zgadza się z mapą, auto się zatrzymuje. Na 7 dobrych przejazdach nie zadziałała ani razu (najniższy wynik w 3 kolejnych skanach: 67%), w tym zatrzymałaby auto po ok. 60 cm. Działa też przy dojeździe i w jeździe bez omijania.

## Okrążenie po poprawkach (`okrazenia_20261212_134018.csv`)
- Całe okrążenie w 19,3 s razem ze STOP-em przed butelką nr 1. Pozostałe 4 butelki ominięte, odstęp 4-6 cm. Na prawym i lewym łuku oraz na górnej prostej zjazd od zewnątrz już na 1. okrążeniu.
- Przed prawym górnym rogiem auto zjechało ok. 18 cm do środka, bo kamera zgłosiła tam przeszkodę, której LiDAR nie widział (prawdopodobnie fałszywą).
- Zgodność LiDAR-u z mapą: średnio 76%, najmniej 60% przy progu zatrzymania 55%. Zapas jest mały, trzeba go obserwować przy ludziach stojących przy torze.
- Przesunięcie pozycji programu względem LiDAR-u jest podobne jak przed uderzeniem, więc LiDAR najpewniej się nie przestawił.

## Nieudany przejazd, zbędny STOP (`okrazenia_20261212_134640.csv`)
- Na 0,73 okrążenia auto stanęło przed butelką w lewym górnym rogu, ruszyło i zahaczyło o nią lewym bokiem. Zatrzymało je zabezpieczenie "auto nie rusza się".
- Przyczyna 1: z ok. 1 m butelka wyglądała na stojącą 1-5 cm od środka trasy i dostała etykietę STOP. Bliżej LiDAR widział ją 11-15 cm obok, ale etykieta zostawała. Poprawka: jeśli 3 ostatnie odczyty są ponad 6 cm od środka, a do przeszkody jest jeszcze ponad 50 cm, STOP zmienia się w objazd.
- Przyczyna 2: po STOP-ie auto ruszało, gdy nic nie stało na samej trasie, nawet jeśli butelka była tuż przy przednim rogu. Poprawka: auto czeka, dopóki coś stoi 20-50 cm przed nim, także od strony, w którą skręca.
- Przyczyna 3 (od niej się zaczęło): przy butelce na górnej prostej auto jechało już na zewnątrz i ok. 55 cm przed nią skręciło do środka, do 31 cm. Objazd od zewnątrz mieścił się przy ścianie na styk, a przesunięcie odczytu o 1 cm zmieniało wybór ok. 1 m przed butelką (odtworzone na nagraniu). Przez to auto podjechało do następnej butelki pod złym kątem. Kontroler tylko wykonał nową trasę. Poprawka: nowy objazd od zewnątrz wymaga 8 cm luzu od ściany, ale raz wybrany zostaje, dopóki luz nie spadnie poniżej 5 cm.
- Sprawdzone na 6 nagraniach, każde odtworzone 12 razy z losowo gubionymi skanami: zbędny STOP z tego przejazdu zniknął (wcześniej 6 na 12), słuszne STOP-y zostały.

## Udany przejazd końcowy (`okrazenia_20261212_140000.csv`)
- 2 pełne okrążenia z 6 butelkami: 15,0 i 14,3 s, bez postojów. Średnia odchyłka razem z objazdami: 4,0 i 9,8 cm.
- Odstęp zwykle 4-6 cm, raz ok. 0 cm (prawy łuk, 1. okrążenie). Butelka się nie przesunęła.
- Przy butelce na górnej prostej: 1. okrążenie od zewnątrz, 2. od środka (31 cm), ale wybrane już z 1,9 m i przejechane płynnie.
- Na 3. okrążeniu jazda przerwana poleceniem `~/jazda.sh stop`. Program zakończył się po 1,5 s od polecenia. Drogi zatrzymania nie zmierzono.
- Rysunek: `pomiary\zdjecia\mppi_omijanie_i_stop_2026-12-12_1400.png`.

## 10 okrążeń z przestawianymi butelkami (`okrazenia_20261212_140854.csv`)
- 10 z 10 okrążeń w jednym przejeździe: 9 po 14,1-16,7 s, jedno 188 s z powodu postojów (165 i 5 s).
- 56 miniętych przeszkód, odstęp najczęściej 2-6 cm, 13 razy poniżej 2 cm. Czy któraś została dotknięta, nie ustalono.
- Wszystkie dane, tabele i opis: `pomiary\przejazd_2026-12-12_1408_10_okrazen\README.md`.

## Uwagi
- Bez `max_robot_pose_search_dist: 10` MPPI odrzucał trasę skracającą się przed STOP-em i metą ("Resulting plan has 0 poses") i auto stawało. Wykryte w symulacji.
- Horyzont 3 s ścinał objazdy, 1,2–1,5 s był niestabilny przy opóźnieniu 0,2 s.

## Uruchamianie
`~/start.sh mppi` albo `~/start.sh rpp` przełącza kontroler, `~/start.sh stan` pokazuje wybrany. Każdy zapis konsoli zaczyna się od nazwy kontrolera.

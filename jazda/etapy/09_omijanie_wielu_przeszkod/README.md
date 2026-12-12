# 9. Omijanie wielu przeszkód

**Status: DZIAŁA** (bez testu przerwania jazdy poleceniem stop)

## Cel
Usunąć problemy z kroku 8 i uprościć uruchamianie.

## Wynik
Pierwszy przejazd (`okrazenia_20261212_112256.csv`) przerwany ręcznie przy 0,63 okrążenia. Auto trzymało środek, średnio 2,0 cm, ale objazd wybrał stronę ściany i wjechało w kabel. Poprawione.

Drugi przejazd (`okrazenia_20261212_113039.csv`): całe okrążenie w 14,2 s, ale ze zbędnym objazdem od środka, przed nim średnio 2,3 cm od środka toru.

**Czysty przejazd bez omijania (`okrazenia_20261212_115417.csv`): 3 okrążenia po 14,4 / 14,0 / 14,0 s, odchyłka średnio 1,7 / 2,1 / 2,2 cm, największa 7,8 cm.** To punkt odniesienia dla jazdy z przeszkodami i dla MPPI. Na żywo: przejazd dobry, zakręty brane lekko po zewnętrznej.

**Przejazd z przeszkodami (`okrazenia_20261212_115739.csv`): prawie 3 okrążenia, 6 przeszkód (od 2. okrążenia 5), wszystkie ominięte.** Odstęp od przeszkód wynosił zwykle 2–6 cm, licząc z LiDAR-u. Okrążenia 18,2 i 14,2 s. Rysunek: `pomiary\zdjecia\omijanie_3_okrazenia_2026-12-12.png`.

Do poprawy:
- **Prawy łuk objechany od środka (ok. 34 cm), choć od zewnątrz wystarczyły 3–4 cm.** Przy wyborze strony program brał najwęższe miejsce w promieniu prawie 1 m, czyli ścianę na prostej przed łukiem. Poprawione: ściana jest sprawdzana punkt po punkcie na trasie objazdu, a szerokość przeszkody podaje LiDAR, bo kamera zawyżała ją o 10–15 cm. Potwierdzone w następnym przejeździe.
- Raz auto stanęło na ok. 2 s przed przeszkodą, którą mogło od razu ominąć. Pierwszy pomiar pokazał ją na środku toru, a decyzja o STOP już się nie zmienia.
- Auto skończyło 110 cm przed startem, bo przeszkoda na lewym łuku stała blisko mety.

**Drugi przejazd z przeszkodami (`okrazenia_20261212_120624.csv`): pełne 3 okrążenia po 14,6 / 13,9 / 14,4 s, 6 przeszkód, bez postojów.** Prawy łuk objechany od zewnątrz. Rysunek: `pomiary\zdjecia\omijanie_3_okrazenia_2026-12-12_1206.png`.

- Odstęp od przeszkód miejscami 0–4 cm (dokładność pomiaru ok. 2–3 cm), więc margines zwiększono z 4 do 6 cm.
- W lewym górnym rogu zjazd o 24–34 cm zamiast kilkunastu: pojedyncze punkty z kamery poszerzały przeszkodę. Teraz liczy się typowa szerokość z wielu pomiarów, a decyzję o stronie i STOP można poprawić przez pierwsze 5 pomiarów. Potwierdzone w następnym przejeździe.

**Trzeci przejazd z przeszkodami (`okrazenia_20261212_121151.csv`): pełne 3 okrążenia, ale potrącona butelka nr 4 (górna prosta).**

- LiDAR widział ją z 1,94 m, a program zajął się nią dopiero z 1,02 m, bo obsługiwał naraz tylko najbliższą przeszkodę (nr 3). Ta butelka wymaga największego zjazdu, ok. 28 cm, więc zabrakło miejsca.
- Na 2. okrążeniu stała już na środku toru i auto słusznie się zatrzymało. Po ręcznym przestawieniu 3. okrążenie było czyste.
- Poprawka: program śledzi wszystkie widoczne przeszkody naraz. W odtworzeniu trzech nagrań butelka nr 4 jest zauważana z ok. 1,9 m, a strona objazdu jest zawsze ta sama.

**Czwarty przejazd z przeszkodami (`okrazenia_20261212_121846.csv`): pełne 3 okrążenia po 14,7 / 15,1 / 14,4 s, bez postojów i bez potrącenia butelki nr 4.** Na 1. okrążeniu jej nie było, na 2. stała w kłopotliwym miejscu i została ominięta, na 3. stała bliżej ściany. Przeszkody zauważane z ok. 1,9 m, odstęp zwykle 3-9 cm (raz ok. 1 cm na lewym łuku). Rysunek: `pomiary\zdjecia\omijanie_3_okrazenia_2026-12-12_1218.png`.

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/przeszkody.py` | objazd od zewnątrz tylko, gdy według mapy jest tam miejsce; krótsza rampa |
| `uslugi/jetracer-most_petla-predkosci.conf` | włączona pętla prędkości (**wgrane na RP4**) |
| `rp4/owal_jazda.py` | pozycja auta z chwili skanu, zatrzymanie po Ctrl+C, po zerwaniu SSH i gdy auto stoi 2,5 s mimo gazu |
| `rp4/jazda.sh` | `jazda.sh stop`, Ctrl+C dochodzi do programu |
| `rp4/start.sh` | uruchamia wszystko poza jazdą, sprawdzone na aucie |
| `rp4/owal_od_startu.py` | owal liczony sztywno od miejsca startu, bez butelek (tylko na laptopie) |
| `rp4/costmap_podglad.yaml` | mapa kosztów do podglądu, węższe obwódki; nie wpływa na jazdę |
| `rp4/test_przeszkody.py` | testy objazdu, także względem ściany |

## Korzysta też z
Wszystko z kroku 8. Uruchomienie opisuje `INSTRUKCJA.md`.

## Uwagi
- **Po łuku lokalizacja chwilowo myli kąt o kilka stopni**, więc skan ściany leży krzywo na mapie i zachodzi ok. 13 cm na tor (rysunek `pomiary\zdjecia\skany_na_mapie_2026-12-12.png`). Program dosuwa teraz skan do ścian mapy, zanim szuka przeszkód. Na nagraniach zniknęło 6 z 6 fałszywych wykryć ściany, a dostawione w symulacji pudełko było widoczne w 96–100% skanów.
- Przeszkoda raz zapisana zostaje na liście do minięcia, nawet jeśli już odeszła. Dlatego nikt nie powinien wchodzić na tor przed autem.
- **Ograniczenie: słońce oślepia kamerę.** W trzecim przejeździe (`okrazenia_20261212_114054.csv`) słońce świeciło prosto w T265 i odbijało się od planszy. Dysparycja pokazała gładką ścianę ok. 40 cm przed autem, choć LiDAR miał tam wolne 1,17 m. Zdjęcie: `pomiary\zdjecia\t265_slonce_2026-12-12_1144.png`. Testy z kamerą robić przy zasłoniętym oknie.
- **Fałszywe przeszkody przy ścianach brały się z opóźnienia.** Skan LiDAR-u ma 140 ms, a program nakładał go na aktualną pozycję auta, więc po łuku ściana przesuwała się na tor. Odtworzenie przejazdu z samych ścian mapy dało fałszywą przeszkodę w tym samym miejscu, a po poprawce żadnej. Teraz program bierze pozycję z chwili skanu. Opóźnienie kamery (90 ms) jest oszacowane, nie zmierzone.
- Ten sam błąd był w krokach 6–8, więc część tamtych objazdów mogła być zbędna.
- Każdy przejazd zapisuje teraz surowe skany do `skany_*.json`.
- Na prostych od środka toru do ściany jest 23–26 cm, a auto ma 20 cm szerokości. Objazd od zewnątrz się tam nie mieści.
- Pierwsza wersja reguły wyboru strony nie sprawdzała ściany. To był błąd tego kroku, w kroku 8 auto objeżdżało prawie zawsze od środka.
- Bramka startowa nie sprawdza, gdzie auto naprawdę stoi: przepuściła je z biurka. Auto trzeba ustawić dokładnie na taśmie.
- Po udanej jeździe: zmień status, dopisz przejazdy i skopiuj pliki z RP4.
- Jeśli będzie gorzej, wróć do plików z kroku 8.

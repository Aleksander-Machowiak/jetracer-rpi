# 6. Omijanie przeszkód i STOP, sam LiDAR

**Status: DZIAŁA**

## Cel
Ominąć przeszkodę na torze, a przed przeszkodą na samym środku się zatrzymać.

## Wynik
3 okrążenia z przeszkodami bez przerwań kontrolera. STOP i dalsza jazda po usunięciu przeszkody potwierdzone na torze.

## Przejazdy
| Log `okrazenia_…csv` | Wersja `owal_jazda.py` | Owal | Okr. | Czas [s] | Śr. [cm] | Maks. [cm] | Uwagi |
|---|---|---|---|---|---|---|---|
| 20261212_022715 | 12.12 02:18 | butelki 0,69 | 1,00 | 25 | 6,5 | 18,3 | objazd od zewnątrz, przejechał przy ścianie |
| 20261212_023029 | zmieniona 02:30 | butelki 0,69 | 3,00 | 59 | 6,2 | 16,5 | 3 okrążenia z przeszkodami |
| 20261212_025032 | 12.12 02:44 | butelki 0,69 | 1,00 | 19 | 7,9 | 20,1 | z podglądem na żywo |
| 20261212_025211 | 12.12 02:44 | butelki 0,69 | 3,00 | 51 | 7,7 | 24,1 | 3 okrążenia, 0 przerwań kontrolera |
| 20261212_030745 | 12.12 03:05 | butelki 0,69 | 2,90 | 93 | 4,7 | 31,7 | STOP zbyt czuły: stał, choć mógł ominąć |
| 20261212_031610 | 12.12 03:15 | butelki 0,69 | 2,92 | 89 | 5,5 | 30,1 | udany, STOP potwierdzony na torze |

Logi: `pomiary\rp4_logi` (poza repo)

## Pliki dodane lub zmienione w tym kroku
| Plik | Do czego |
|---|---|
| `rp4/owal_jazda.py` | objazd, STOP, bramka startu |
| `rp4/przeszkody.py` | wykrywanie przeszkód i liczenie objazdu |
| `rp4/jazda.sh` | restart AMCL i start jazdy |
| `rp4/podglad.py` | podgląd w przeglądarce, port 8080 |
| `rp4/podglad.html` | strona podglądu |
| `rp4/costmap_podglad.yaml` | mapa kosztów tylko do podglądu |

## Korzysta też z
Wszystko z 5b.

## Uwagi
- Objazd od środka owalu, bo na zewnątrz jest ściana.
- STOP, gdy środek przeszkody jest do ±5 cm od trasy. Próg ±2 cm odrzucony: pomiar środka ma rozrzut ok. ±5 cm.
- Pierwsza wersja STOP była zbyt czuła. Pomogła mediana z wielu pomiarów.
- Odchyłka w tabeli zawiera zamierzony objazd, a czas zawiera postój przy STOP.
- Wersji `owal_jazda.py` z 02:30 nie udało się odzyskać. Najbliższa to 02:33 w `kopie\starsze\wersje_plikow`.

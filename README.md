# AdwentCalendar 🎄 (zwykły Kalendarz Adwentowy)

Plugin (Paper / Purpur **1.21.4+**, Java 21) z jednym, zwykłym kalendarzem adwentowym: domek z laskami cukrowymi, śnieżnym dachem z soplami, dzwonkami, tabliczką „KALENDARZ”, choinką, bałwanem i prezentami. 24 kolorowe drzwiczki (czerwone, zielone, kremowe), dzisiejsze świecą na złoto, otwarte pokazują prezent w środku.

## Okno kalendarza (`/kalendarz`)
Drewniany domek z laskami cukrowymi, śnieżnym dachem i szyldem. W środku 24 prezenty **różnych rozmiarów**, każdy z plakietką numeru:
- złota = do odebrania, zielona = odebrane (prezent przyciemniony), niebieska z zegarem = zablokowany, szara = nie do nadrobienia,
- większe prezenty pokazują **ikonę nagrody** i duży zegar / ptaszek / iskrę,
- najechanie na dowolny kawałek prezentu pokazuje opis: „Dzień #7 / Prezent: ... / status”,
- LPM odbiera nagrodę, PPM pokazuje podgląd, na dole przyciski: postęp, skrzynia z nagrodami, zamknij.
Klik w drzwiczki w świecie otwiera okno odbioru („PREZENT”) z podglądem i przyciskiem „Odbierz nagrodę!”.

## Instalacja
1. Zbuduj plugin (niżej) i wrzuć jar do `plugins/`.
2. Wgraj **paczkę tekstur** graczom: w `config.yml` wpisz `resource-pack.url` (link do `AdwentPack.zip` z `plugins/AdwentCalendar/`) albo włącz `self-host`. Ręcznie: `/adwent pack`.
   Chcesz mieć obok własne tekstury (np. Eventówki)? Połącz paczki: `python3 tools/merge_packs.py wynik.zip paczka1.zip paczka2.zip`.
3. `/adwent` - panel administratora.

## Budowanie
- `mvn package` (Java 21) -> `target/AdwentCalendar-2.0.0.jar`
- lub wrzuć projekt na GitHub: workflow `.github/workflows/build.yml` zbuduje jar (Actions -> Artifacts).

## Gracze
`/kalendarz` (menu), `/kalendarz odbierz` (skrzynia nagród gdy ekwipunek był pełny), `/adwent pack`.
Powiadomienia: ramka z listą nagród po otwarciu, tytuł na ekranie, action bar, przypomnienie po wejściu i alert o nowym dniu (klikalny przycisk).

## Admin (`adwent.admin`, `/adwent`)
Panel: lista kalendarzy, stawianie (LPM) / przedmiot do stawiania (PPM), **edytor nagród** (przedmioty, komendy `{player} {uuid} {day} {calendar}`, wiadomość, kopiowanie na inne dni), ustawienia globalne, ostatnia aktywność.
Menu kalendarza (też SHIFT + PPM na drzwiczki): skala (powiększanie/zmniejszanie), obrót, przenoszenie, teleport, złote drzwiczki na dziś, tryb wg daty / dowolny, symulowany dzień, kolejność drzwiczek, napis, duplikowanie, gracze i ich postęp, reset, usuwanie.
Komendy: `place [nazwa], give [gracz], list, clone, remove, tp, scale, rotate, move, label, highlight, mode, day, reset, open, reward <dzień> <gui|addcmd|clearcmds|setmsg|reset|info>, pack, reload`.

## Migracja ze starego pluginu (3 rozmiary)
`data.yml` i `rewards.yml` można skopiować: dawne kalendarze stają się zwykłymi, a nagrody z „Dużego” (LARGE) są używane jako nagrody kalendarza.

## Gdyby coś wyglądało źle
- Kalendarz stoi tyłem: `rotation-offset: 180` w `config.yml`.
- Fioletowo-czarne kratki: gracz nie ma paczki (`/adwent pack`) lub ma klienta starszego niż 1.21.4.
- Tło okna przesunięte o kilka pikseli: dopasuj `EX`/`EY` w `tools/gui_art.py` i `GuiFont.java`.
- Tekstury i modele: `tools/generate_pack.py`, `tools/gui_art.py`. Makiety: `tools/preview_world.py`, `tools/preview_gui.py` (to makiety, nie zrzuty z gry).

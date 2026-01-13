# Q-SYS Art-Net DMX Controller

Profesjonalny plugin do systemu Q-SYS Designer umożliwiający sterowanie oświetleniem DMX poprzez protokół Art-Net. Projekt zawiera kompletny plugin `.qplug` oraz narzędzie diagnostyczne w Pythonie.

## Autor

**Tomasz Gąsiorowski**
**agtom sp. z o.o.**

## Funkcjonalności

*   **Komunikacja Art-Net**: Pełna zgodność z protokołem Art-Net v2 (OpCode `0x5000`), obsługa wyboru Universe i adresu IP.
*   **16-Kanałowy Mikser**: 16 niezależnych faderów do sterowania kanałami DMX.
*   **Sekcja Master**: Globalny suwak jasności (Master Dimmer) oraz przycisk Blackout (natychmiastowe wygaszenie).
*   **System Scen (Scenes)**:
    *   20 banków pamięci do zapisu i wywoływania ustawień.
    *   **Fade Engine**: Płynne przejścia między scenami z regulowaną prędkością (0-10 sekund).
    *   Interpolacja liniowa działająca z częstotliwością 20Hz dla zapewnienia płynności animacji.
    *   Persystencja danych: Zapisane sceny są pamiętane po restarcie systemu (przechowywane w strukturze pluginu).
*   **Diagnostyka**:
    *   Wbudowany podgląd logów wysyłanych pakietów.
    *   Mechanizm Keep-Alive (wysyłanie ramki co 3 sekundy zgodnie ze specyfikacją Art-Net).

## Zawartość Repozytorium

1.  `ArtNet_Controller.qplug` - Główny plik pluginu. Należy go zaimportować do Q-SYS Designer.
2.  `debug_artnet_receiver.py` - Skrypt Python do monitorowania sieci i weryfikacji poprawności wysyłanych danych DMX.

## Instalacja

1.  Pobierz plik `ArtNet_Controller.qplug`.
2.  Przenieś go do folderu pluginów użytkownika Q-SYS:
    *   Domyślnie: `%USERPROFILE%\Documents\QSC\Q-SYS Designer\Plugins`
3.  Uruchom lub zrestartuj Q-SYS Designer.
4.  W panelu "Schematic Elements" znajdź plugin w sekcji "User Plugins" i przeciągnij go do projektu.

## Instrukcja Obsługi

### Konfiguracja Połączenia
*   **IP Address**: Adres IP urządzenia odbiorczego (bramka Art-Net / węzeł DMX).
*   **Universe**: Numer Universe (domyślnie 0).
*   **Status**: Wskaźnik połączenia (Zielony = OK, Czerwony = Błąd/Brak IP).

### Sterowanie
*   Użyj suwaków **1-16** do ustawienia wartości poszczególnych kanałów.
*   Suwak **Master** skaluje wszystkie wyjścia (0-100%).
*   Przycisk **BLACKOUT** natychmiastowo ustawia wyjścia na 0 (nie kasując ustawień faderów).

### Sceny
1.  Ustaw fadery w pożądanej konfiguracji.
2.  Naciśnij mały przycisk **Save** (S) pod numerem sceny (1-20), aby zapisać.
3.  Ustaw czas przejścia suwakiem **Fade Time**.
4.  Naciśnij duży przycisk z numerem sceny, aby ją wywołać z zadanym czasem przejścia.

## Debugowanie

### Opcja 1: PowerShell (Zalecane - nie wymaga instalacji)
Jeśli nie masz zainstalowanego Pythona, użyj dołączonego skryptu PowerShell.

1. Kliknij prawym przyciskiem myszy na plik `debug_artnet_receiver.ps1`.
2. Wybierz "Uruchom za pomocą programu PowerShell".
3. Alternatywnie w terminalu wpisz:
   ```powershell
   powershell -ExecutionPolicy Bypass -File debug_artnet_receiver.ps1
   ```

### Opcja 2: Python Receiver
Dołączony skrypt `debug_artnet_receiver.py` pozwala sprawdzić, czy pakiety faktycznie wychodzą z Q-SYS i czy mają poprawne wartości.

**Wymagania:** Python 3.x

**Uruchomienie:**
```bash
python debug_artnet_receiver.py
```

Oba narzędzia nasłuchują na porcie UDP 6454 i wyświetlają nagłówki oraz wartości pierwszych 16 kanałów.

## Licencja

Ten projekt jest udostępniony na licencji MIT. Zobacz plik `LICENSE` dla szczegółów.

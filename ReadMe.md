# BPMN AI Analyzer - Polish AI Assistant

## Opis Projektu

Inteligentny system obsługi zgłoszeń klientów wykorzystujący procesy BPMN i sztuczną inteligencję. Aplikacja automatycznie analizuje problemy użytkowników, klasyfikuje je według priorytetów (niski, średni, wysoki, krytyczny) i kieruje do odpowiednich ścieżek rozwiązania zgodnie z diagramem BPMN.

## Główne Funkcje

- **Automatyczna klasyfikacja priorytetów** - 4 poziomy (niski, średni, wysoki, krytyczny)
- **Integracja z Ollama AI** - lokalna analiza języka naturalnego
- **Parsowanie BPMN** - dynamiczne odczytywanie przepływów procesów
- **Baza wiedzy** - gotowe odpowiedzi dla 16+ typowych problemów
- **Korekta AI** - automatyczna weryfikacja i poprawianie błędnych klasyfikacji
- **Tryb interaktywny** - konwersacyjny interfejs czatu

## System Priorytetów

| Priorytet | Czas reakcji | Przykłady |
|-----------|--------------|-----------|
| **Niski** | Automatyczna odpowiedź | Zmiana hasła, pytania informacyjne |
| **Średni** | Do 2h | Problemy z płatnością, błędy aplikacji |
| **Wysoki** | Do 30min | Konto zablokowane, nieautoryzowana transakcja |
| **Krytyczny** | Natychmiast | Hakowanie konta, atak na system |

## Instalacja
GitHub https://github.com/jpDG1/bpmn-ai-analyzer.git
### Wymagania

- Python 3.8+
- Ollama
- Model językowy gemma3:4b

### Krok 1: Instalacja Ollama
**Windows:**
Pobierz installer z [https://ollama.com/download](https://ollama.com/download)

### Krok 2: Pobranie modelu AI
```bash
ollama pull gemma3:4b
```

Sprawdź czy model działa:
```bash
ollama run gemma3:4b
```

### Krok 3: Instalacja zależności Python
```bash
pip install requests python-dotenv
```

### Krok 4: Konfiguracja

Utwórz plik `.env` w katalogu projektu:
```env
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
```

### Krok 5: Przygotowanie pliku BPMN

Umieść plik `process.bpmn` w tym samym katalogu co `ai_assistant.py`

## Struktura Projektu
```
projekt/
├── ai_assistant.py       # Główny plik aplikacji
├── process.bpmn          # Diagram procesu BPMN
├── .env                  # Konfiguracja środowiska
└── README.md             # Dokumentacja
```

## Uruchomienie

### Start aplikacji
```bash
python ai_assistant.py
```

### Testowanie

Po uruchomieniu możesz testować różne scenariusze:

**Niski priorytet:**
```
Twój problem: zapomniałem hasła
Twój problem: jak zmienić hasło
```

**Średni priorytet:**
```
Twój problem: płatność nie przechodzi
Twój problem: nie otrzymałem potwierdzenia zamówienia
Twój problem: aplikacja się zawiesza
```

**Wysoki priorytet:**
```
Twój problem: konto zablokowane
Twój problem: nieautoryzowana transakcja
```

**Krytyczny priorytet:**
```
Twój problem: zhakowane konto
Twój problem: atak na system
```

### Zakończenie

Wpisz `koniec`, `exit`, `quit` lub `q` aby zakończyć program.

## Przykładowe Użycie
```
POLSKI ASYSTENT AI - SYSTEM OBSŁUGI ZGŁOSZEŃ BPMN
==================================================================
BPMN proces: process.bpmn
Zadania w procesie: 24

Twój problem: płatność nie przechodzi

ASYSTENT AI - OBSŁUGA ZGŁOSZEŃ
============================================================
PRZEKIEROWANIE DO OPERATORA

Problemy z płatnością:
1. Sprawdź stan konta i limity
2. Upewnij się, że dane karty są poprawne
3. Spróbuj innej metody płatności
4. Skontaktuj się z bankiem

Przekierowuję Cię do operatora w celu weryfikacji transakcji.

ANALIZA:
- Priorytet: ŚREDNI
- Następny krok BPMN: KOLEJKA PRIORYTETOWA
- Powód: Problem operacyjny: płatność nie przechodzi (średni priorytet)

RZECZYWISTY PRZEPŁYW BPMN (ŚREDNI):
1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Określenie FINALNEGO priorytetu
3. [SYSTEM] KOLEJKA PRIORYTETOWA
4. [SYSTEM] Czas oczekiwania: 0-5min
5. [UŻYTKOWNIK] Przyjęcie przez operatora
6. [UŻYTKOWNIK] Pełna analiza: 10-15min
7. [SYSTEM] Rozwiązanie w ciągu 2h
8. [SYSTEM] Ankieta satysfakcji
9. [SYSTEM] Zakończenie procesu

============================================================
Czas obsługi: 2026-02-07 14:30:45
Proces: process.bpmn
```

## Architektura Systemu

### Główne Komponenty

**1. PolishAIAssistant** - główna klasa systemu
- `load_and_parse_bpmn()` - parsowanie plików BPMN
- `analyze_with_ai()` - analiza z użyciem Ollama
- `correct_priority()` - korekta błędnych klasyfikacji
- `process_user_request()` - główna logika przetwarzania

**2. Baza Wiedzy**
- 16+ gotowych scenariuszy
- Instrukcje krok po kroku
- Automatyczne odpowiedzi

**3. Integracja AI**
- Komunikacja z Ollama via REST API
- Format JSON dla odpowiedzi
- Temperature: 0.3 dla stabilności

## Przepływy BPMN

### Niski Priorytet
```
1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Podaj automatyczną odpowiedź
3. [UŻYTKOWNIK] Zgłoszenie rozwiązania
4. [SYSTEM] Koniec procesu
```

### Średni Priorytet
```
1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Określenie FINALNEGO priorytetu
3. [SYSTEM] KOLEJKA PRIORYTETOWA
4. [SYSTEM] Czas oczekiwania: 0-5min
5. [UŻYTKOWNIK] Przyjęcie przez operatora
6. [UŻYTKOWNIK] Pełna analiza: 10-15min
7. [SYSTEM] Rozwiązanie w ciągu 2h
```

### Wysoki Priorytet
```
1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Określenie FINALNEGO priorytetu
3. [SYSTEM] POMIJA WSZYSTKIE KOLEJKI
4. [SYSTEM] Natychmiastowe powiadomienie operatorów
5. [UŻYTKOWNIK] Przyjęcie przez operatora SENIOR
6. [UŻYTKOWNIK] Szybka diagnoza: 5min
7. [SYSTEM] Rozwiązanie w 30 minut
```

### Krytyczny Priorytet
```
1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Wykrycie krytycznego problemu
3. [SYSTEM] PROCEDURA AWARYJNA
4. [SYSTEM] Powiadomienie: Dev/Infra/Management
5. [SYSTEM] Status page update
6. [SYSTEM] Częsta komunikacja co 5min
```
### Dostosowanie priorytetów

Edytuj listy słów kluczowych w metodzie `correct_priority()`

## Technologie

- **Python 3.8+** - język programowania
- **Ollama** - lokalne modele AI
- **gemma3:4b** - model językowy
- **xml.etree.ElementTree** - parsowanie BPMN
- **requests** - komunikacja HTTP
- **python-dotenv** - zarządzanie konfiguracją


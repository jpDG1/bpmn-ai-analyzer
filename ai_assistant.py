import requests
import json
import time
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class PolishAIAssistant:
    def __init__(self, bpmn_file: str = "process.bpmn"):
        # Inicjalizacja zmiennych i ładowanie danych
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model = os.getenv("OLLAMA_MODEL", "gemma3:4b")
        self.bpmn_file = bpmn_file
        self.bpmn_data = self.load_and_parse_bpmn()
        self.knowledge_base = self.load_knowledge_base()

    def load_and_parse_bpmn(self) -> Dict:
        # Ładuje i parsuje plik BPMN w celu uzyskania rzeczywistego przepływu
        try:
            with open(self.bpmn_file, 'r', encoding='utf-8') as f:
                xml_content = f.read()

            root = ET.fromstring(xml_content)

            # Listy do przechowywania elementów BPMN
            service_tasks = []
            user_tasks = []
            gateways = []

            # Proste parsowanie głównych elementów
            for elem in root.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag

                if tag == 'serviceTask':
                    service_tasks.append({
                        'id': elem.get('id'),
                        'name': elem.get('name', ''),
                        'type': 'service'
                    })
                elif tag == 'userTask':
                    user_tasks.append({
                        'id': elem.get('id'),
                        'name': elem.get('name', ''),
                        'type': 'user'
                    })
                elif tag == 'exclusiveGateway':
                    gateways.append({
                        'id': elem.get('id'),
                        'name': elem.get('name', 'Gateway'),
                        'type': 'exclusive'
                    })

            return {
                'service_tasks': service_tasks,
                'user_tasks': user_tasks,
                'gateways': gateways,
                'total_tasks': len(service_tasks) + len(user_tasks)
            }

        except Exception as e:
            print(f"Błąd parsowania BPMN: {str(e)}")
            return {'service_tasks': [], 'user_tasks': [], 'gateways': [], 'total_tasks': 0}

    def load_knowledge_base(self) -> Dict:
        # Baza wiedzy dla automatycznych odpowiedzi
        return {
            # NISKI PRIORYTET (automatyczne rozwiązanie)
            "zapomniałem hasła": {
                "response": "Aby zresetować hasło:\n1. Kliknij 'Zapomniałem hasła' na stronie logowania\n2. Wprowadź swój adres e-mail\n3. Sprawdź skrzynkę e-mail i kliknij link resetujący\n4. Ustaw nowe hasło\n\nCzy to rozwiązało twój problem?",
                "can_resolve": True,
                "priority": "niski",
                "bpmn_step": "Podaj automatyczną odpowiedź"
            },
            "jak zmienić hasło": {
                "response": "Aby zmienić hasło:\n1. Zaloguj się do konta\n2. Przejdź do ustawień konta\n3. Wybierz 'Zmiana hasła'\n4. Wprowadź stare hasło i nowe hasło\n5. Potwierdź zmianę\n\nCzy potrzebujesz dalszej pomocy?",
                "can_resolve": True,
                "priority": "niski",
                "bpmn_step": "Podaj automatyczną odpowiedź"
            },

            # ŚREDNI PRIORYTET (przekierowanie do operatora)
            "płatność nie przechodzi": {
                "response": "Problemy z płatnością:\n1. Sprawdź stan konta i limity\n2. Upewnij się, że dane karty są poprawne\n3. Spróbuj innej metody płatności\n4. Skontaktuj się z bankiem\n\nPrzekierowuję Cię do operatora w celu weryfikacji transakcji.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },
            "nie otrzymałem potwierdzenia": {
                "response": "Problem z potwierdzeniem zamówienia:\n1. Sprawdź folder spam w e-mail\n2. Sprawdź historię zamówień w koncie\n3. Poczekaj kilka minut\n4. Sprawdź czy płatność została zaksięgowana\n\nPrzekierowuję Cię do operatora w celu sprawdzenia statusu zamówienia.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },
            "błąd podczas aktualizacji": {
                "response": "Problem z aktualizacją danych:\n1. Sprawdź poprawność wprowadzanych danych\n2. Spróbuj później\n3. Wyczyść cache przeglądarki\n4. Spróbuj innej przeglądarki\n\nPrzekierowuję Cię do operatora w celu rozwiązania problemu.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },
            "aplikacja się zawiesza": {
                "response": "Problem z zawieszaniem aplikacji:\n1. Zrestartuj aplikację\n2. Sprawdź aktualizacje aplikacji\n3. Wyczyść cache aplikacji\n4. Sprawdź dostępność pamięci urządzenia\n\nPrzekierowuję Cię do operatora w celu dalszej diagnostyki.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },
            "nie otrzymuję e-maili": {
                "response": "Problem z e-mailami:\n1. Sprawdź folder spam\n2. Sprawdź poprawność adresu e-mail\n3. Dodaj nasz adres do kontaktów\n4. Sprawdź ustawienia filtrowania\n\nPrzekierowuję Cię do operatora w celu sprawdzenia systemu mailingowego.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },
            "płatność nie działa": {
                "response": "Problemy z płatnością:\n1. Sprawdź limit karty\n2. Upewnij się, że dane karty są poprawne\n3. Spróbuj innej metody płatności\n4. Skontaktuj się z bankiem\n\nJeśli problem nadal występuje, potrzebny jest operator.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },
            "nie mogę się zalogować": {
                "response": "Problemy z logowaniem:\n1. Sprawdź, czy caps lock jest wyłączony\n2. Wyczyść cache przeglądarki\n3. Spróbuj innej przeglądarki\n4. Jeśli problem występuje nadal, zresetuj hasło\n\nJeśli to nie pomaga, potrzebny jest operator.",
                "can_resolve": False,
                "priority": "średni",
                "bpmn_step": "KOLEJKA PRIORYTETOWA"
            },

            # WYSOKI PRIORYTET (pilna sprawa)
            "konto zablokowane": {
                "response": "Pilna sprawa: Konto zablokowane\n\nNatychmiastowe działania:\n1. Sprawdź e-mail z powiadomieniem o blokadzie\n2. Skontaktuj się z działem bezpieczeństwa\n3. Przygotuj dokumenty weryfikacyjne\n\nPrzekierowuję Cię do operatora w trybie pilnym.",
                "can_resolve": False,
                "priority": "wysoki",
                "bpmn_step": "POMIJA WSZYSTKIE KOLEJKI"
            },
            "nieautoryzowana transakcja": {
                "response": "Pilna sprawa: Nieautoryzowana transakcja\n\nNatychmiastowe działania:\n1. Zablokuj kartę/konto\n2. Skontaktuj się z bankiem\n3. Zgłoś sprawę na policję\n4. Sprawdź inne konta i karty\n\nPrzekierowuję Cię do operatora w trybie pilnym.",
                "can_resolve": False,
                "priority": "wysoki",
                "bpmn_step": "Natychmiastowe powiadomienie operatorów"
            },
            "wyciek danych": {
                "response": "Pilna sprawa: Wyciek danych osobowych\n\nNatychmiastowe działania:\n1. Zmień hasła do wszystkich kont\n2. Włącz powiadomienia o podejrzanej aktywności\n3. Monitoruj swoje konta bankowe\n4. Skontaktuj się z działem bezpieczeństwa\n\nPrzekierowuję Cię do operatora w trybie pilnym.",
                "can_resolve": False,
                "priority": "wysoki",
                "bpmn_step": "Natychmiastowe powiadomienie operatorów"
            },

            # KRYTYCZNY PRIORYTET (awaria systemu)
            "zhakowane konto": {
                "response": "KRYTYCZNA SPRAWA: Podejrzenie hakowania konta\n\nNatychmiastowe działania:\n1. ZMIEŃ HASŁO\n2. Włącz weryfikację dwuetapową\n3. Sprawdź aktywność konta\n4. Skontaktuj się z nami natychmiast\n\nPrzekierowuję Cię do operatora w trybie awaryjnym.",
                "can_resolve": False,
                "priority": "krytyczny",
                "bpmn_step": "PROCEDURA AWARYJNA"
            },
            "hakowanie konta": {
                "response": "KRYTYCZNA SPRAWA: Podejrzenie hakowania konta\n\nNatychmiastowe działania:\n1. ZMIEŃ HASŁO\n2. Włącz weryfikację dwuetapową\n3. Sprawdź aktywność konta\n4. Skontaktuj się z nami natychmiast\n\nPrzekierowuję Cię do operatora w trybie awaryjnym.",
                "can_resolve": False,
                "priority": "krytyczny",
                "bpmn_step": "PROCEDURA AWARYJNA"
            },
            "atak na system": {
                "response": "KRYTYCZNA SPRAWA: Atak na system\n\nNatychmiastowe działania:\n1. Odłącz system od sieci\n2. Powiadom administratora systemu\n3. Rozpocznij procedurę odzyskiwania\n4. Skontaktuj się z działem IT\n\nPrzekierowuję Cię do operatora w trybie awaryjnym.",
                "can_resolve": False,
                "priority": "krytyczny",
                "bpmn_step": "PROCEDURA AWARYJNA"
            }
        }

    def get_real_bpmn_flow(self, priority: str) -> str:
        # Zwraca rzeczywisty przepływ BPMN na podstawie pliku

        # Pobiera zadania z BPMN
        service_tasks = self.bpmn_data.get('service_tasks', [])
        user_tasks = self.bpmn_data.get('user_tasks', [])

        # Słowa kluczowe do filtrowania według priorytetu
        priority_keywords = {
            "niski": ["STANDARD", "następnego dnia", "opcjonalna", "automatyczną"],
            "średni": ["PRIORYTET", "5min", "operatora", "2h", "KOLEJKA"],
            "wysoki": ["WYSOKI", "natychmiastowe", "SENIOR", "30 min", "POMIJA", "KOLEJKI"],
            "krytyczny": ["awaryjna", "Dev/Infra", "Status page", "5min", "PROCEDURA", "AWARYJNA"]
        }

        keywords = priority_keywords.get(priority, [])

        # Znajduje odpowiednie zadania
        relevant_tasks = []

        for task in service_tasks + user_tasks:
            task_name = task.get('name', '').lower()
            for keyword in keywords:
                if keyword.lower() in task_name:
                    relevant_tasks.append(task)
                    break

        # Formatuje przepływ
        flow = f"\nRZECZYWISTY PRZEPŁYW BPMN ({priority.upper()}):\n"

        if relevant_tasks:
            for i, task in enumerate(relevant_tasks[:8], 1):
                task_type = "[UŻYTKOWNIK] " if task.get('type') == 'user' else "[SYSTEM] "
                flow += f"{i}. {task_type}{task.get('name', 'Zadanie')}\n"
        else:
            # Jeśli nie znaleziono, pokazuje ogólny przepływ
            flow += self.get_fallback_flow(priority)

        return flow

    def get_fallback_flow(self, priority: str) -> str:
        # Zapasowy przepływ, jeśli nie udało się znaleźć w BPMN
        flows = {
            "niski": """1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Podaj automatyczną odpowiedź
3. [UŻYTKOWNIK] Zgłoszenie rozwiązania
4. [SYSTEM] Koniec procesu""",

            "średni": """1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Określenie FINALNEGO priorytetu
3. [SYSTEM] KOLEJKA PRIORYTETOWA
4. [SYSTEM] Czas oczekiwania: 0-5min
5. [UŻYTKOWNIK] Przyjęcie przez operatora
6. [UŻYTKOWNIK] Pełna analiza: 10-15min
7. [SYSTEM] Rozwiązanie w ciągu 2h
8. [SYSTEM] Ankieta satysfakcji
9. [SYSTEM] Zakończenie procesu""",

            "wysoki": """1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Określenie FINALNEGO priorytetu
3. [SYSTEM] POMIJA WSZYSTKIE KOLEJKI
4. [SYSTEM] Natychmiastowe powiadomienie operatorów
5. [UŻYTKOWNIK] Przyjęcie przez operatora SENIOR
6. [UŻYTKOWNIK] Szybka diagnoza: 5min
7. [SYSTEM] Rozwiązanie w 30 minut
8. [SYSTEM] Dokumentacja RCA
9. [SYSTEM] Ankieta satysfakcji
10. [SYSTEM] Zakończenie procesu""",

            "krytyczny": """1. [SYSTEM] Asystent AI analizuje zapytanie
2. [SYSTEM] Wykrycie krytycznego problemu
3. [SYSTEM] PROCEDURA AWARYJNA
4. [SYSTEM] Powiadomienie: Dev/Infra/Management
5. [SYSTEM] Status page update
6. [SYSTEM] Częsta komunikacja co 5min
7. [SYSTEM] Rozwiązanie + dokumentacja RCA
8. [SYSTEM] Ankieta satysfakcji
9. [SYSTEM] Zakończenie procesu"""
        }

        return flows.get(priority, flows["średni"])

    def analyze_with_ai(self, user_input: str) -> Dict:
        # Analizuje zapytanie użytkownika przy użyciu Ollama
        prompt = f"""Jesteś asystentem AI w systemie obsługi zgłoszeń. 
System używa procesu BPMN z następującymi kluczowymi krokami:
- Asystent AI analizuje zapytanie (słowa kluczowe)
- Określenie FINALNEGO priorytetu (niski/średni/wysoki/krytyczny)
- Różne kolejki w zależności od priorytetu
- Automatyczne odpowiedzi lub przekierowanie do operatora

ZASADY KLASYFIKACJI PRIORYTETÓW:
1. NISKI PRIORYTET: Proste problemy techniczne, zmiana ustawień, informacje które można rozwiązać samodzielnie (np. "jak zmienić hasło", "zapomniałem hasła")
2. ŚREDNI PRIORYTET: Problemy operacyjne wymagające interwencji operatora ale niepilne (np. "płatność nie przechodzi", "nie otrzymałem potwierdzenia", "błąd podczas aktualizacji danych", "aplikacja się zawiesza", "nie otrzymuję e-maili")
3. WYSOKI PRIORYTET: Pilne sprawy wymagające natychmiastowej reakcji (np. "konto zablokowane", "nieautoryzowana transakcja", "wyciek danych")
4. KRYTYCZNY PRIORYTET: Awaria systemu, atak bezpieczeństwa, masowe problemy (np. "zhakowane konto", "atak na system")

WAŻNE: Problemy z płatnością to ŚREDNI priorytet, nie niski!
WAŻNE: Problemy z aplikacją/zawieszanie się to ŚREDNI priorytet!
WAŻNE: Brak potwierdzenia zamówienia to ŚREDNI priorytet!
WAŻNE: Błędy podczas aktualizacji danych to ŚREDNI priorytet!
WAŻNE: Problemy z e-mailami to ŚREDNI priorytet!
WAŻNE: "konto zablokowane" to WYSOKI priorytet, nie średni!
WAŻNE: "nieautoryzowana transakcja" to WYSOKI priorytet, nie średni!

Problem użytkownika: "{user_input}"

Przeanalizuj dokładnie i określ:
1. Czy można rozwiązać automatycznie? (tak tylko dla niskiego priorytetu)
2. Priorytet: niski/średni/wysoki/krytyczny
3. Który krok BPMN będzie następny?

Odpowiedz TYLKO w formacie JSON:
{{
  "can_resolve": true/false,
  "priority": "niski"/"średni"/"wysoki"/"krytyczny",
  "bpmn_step": "nazwa kroku z BPMN",
  "reason": "krótkie wyjaśnienie"
}}"""

        try:
            response = requests.post(
                f'{self.ollama_url}/api/generate',
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False,
                    'format': 'json',
                    'options': {
                        'temperature': 0.3,
                        'num_predict': 200
                    }
                },
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()['response']
                try:
                    analysis = json.loads(result)
                    # Poprawiamy priorytety jeśli AI się pomyliło
                    analysis = self.correct_priority(analysis, user_input)
                    analysis["auto_response"] = self.generate_auto_response(user_input, analysis)
                    return analysis
                except json.JSONDecodeError:
                    return self.get_default_response(user_input)
            else:
                return self.get_default_response(user_input)

        except Exception:
            return self.get_default_response(user_input)

    def correct_priority(self, analysis: Dict, user_input: str) -> Dict:
        # Korekta priorytetów jeśli AI się pomyliło
        user_lower = user_input.lower()
        current_priority = analysis.get("priority", "").lower()

        # Słowa kluczowe dla ŚREDNIEGO priorytetu
        medium_priority_keywords = [
            "płatność nie przechodzi", "płatność nie działa", "płatność się nie udała",
            "nie otrzymałem potwierdzenia", "brak potwierdzenia zamówienia",
            "nie dostałem potwierdzenia", "zamówienie bez potwierdzenia",
            "błąd podczas aktualizacji", "błąd aktualizacji danych",
            "nie mogę zaktualizować danych", "problem z aktualizacją",
            "aplikacja się zawiesza", "aplikacja zawiesza się", "zawiesza się aplikacja",
            "nie otrzymuję e-maili", "nie dostaję e-maili", "brak e-maili od systemu",
            "e-maile nie docierają", "problemy z e-mailami",
            "problem z zamówieniem", "zamówienie nie przeszło",
            "błąd w systemie", "system nie działa poprawnie",
            "problem techniczny", "błąd techniczny",
            "nie działa funkcja", "funkcjonalność nie działa",
            "zgłosić problem", "zgłaszam problem",
            "płatność", "potwierdzenie", "aktualizacja", "zawiesza", "e-mail"
        ]

        # Słowa kluczowe dla WYSOKIEGO priorytetu
        high_priority_keywords = [
            "konto zablokowane", "konto zostało zablokowane", "zablokowano konto",
            "nieautoryzowana transakcja", "nieautoryzowana płatność",
            "nieznana transakcja", "podejrzana transakcja",
            "utrata dostępu", "nie mogę zalogować się do systemu", "brak dostępu do systemu",
            "wyciek danych", "wyciekły dane", "dane osobowe wyciekły",
            "poważny problem", "pilna sprawa", "pilny problem",
            "krytyczny system", "system krytyczny nie działa",
            "blokada konta", "konto zablokowane",
            "kradzież danych", "utrata danych"
        ]

        # Słowa kluczowe dla KRYTYCZNEGO priorytetu
        critical_priority_keywords = [
            "zhakowane konto", "zhakowane", "hakowanie konta", "hakowanie",
            "atak hakerski", "atak na system", "atak ddos",
            "całkowite zawieszenie", "system nie działa", "wszystko nie działa",
            "masowy problem", "wszyscy mają problem", "epidemia problemów",
            "awaria systemu", "system padł", "serwer nie odpowiada",
            "nieautoryzowany dostęp", "włamanie do systemu",
            "katastrofa systemowa", "system wyłączony"
        ]

        # Słowa kluczowe dla NISKIEGO priorytetu
        low_priority_keywords = [
            "zapomniałem hasła", "jak zmienić hasło", "zmiana hasła",
            "jak dodać", "jak usunąć", "jak edytować",
            "gdzie znaleźć", "jak sprawdzić", "jak pobrać",
            "informacja o", "pytanie o", "jak to działa",
            "instrukcja", "pomoc", "porada",
            "ustawienia", "konfiguracja", "opcje"
        ]

        # Najpierw sprawdzamy krytyczny (najwyższy priorytet)
        for keyword in critical_priority_keywords:
            if keyword in user_lower:
                if current_priority != "krytyczny":
                    print(f"Korekta: zmieniam priorytet na KRYTYCZNY dla '{keyword}'")
                    analysis["priority"] = "krytyczny"
                    analysis["can_resolve"] = False
                    analysis["reason"] = f"Krytyczny problem: {keyword}"
                return analysis

        # Następnie wysoki priorytet
        for keyword in high_priority_keywords:
            if keyword in user_lower:
                if current_priority != "wysoki":
                    print(f"Korekta: zmieniam priorytet na WYSOKI dla '{keyword}'")
                    analysis["priority"] = "wysoki"
                    analysis["can_resolve"] = False
                    analysis["reason"] = f"Pilny problem: {keyword} (wysoki priorytet)"
                return analysis

        # Następnie średni priorytet
        for keyword in medium_priority_keywords:
            if keyword in user_lower:
                if current_priority != "średni":
                    print(f"Korekta: zmieniam priorytet na ŚREDNI dla '{keyword}'")
                    analysis["priority"] = "średni"
                    analysis["can_resolve"] = False
                    analysis["reason"] = f"Problem operacyjny: {keyword} (średni priorytet)"
                return analysis

        # Na koniec niski priorytet
        for keyword in low_priority_keywords:
            if keyword in user_lower:
                if current_priority != "niski":
                    print(f"Korekta: zmieniam priorytet na NISKI dla '{keyword}'")
                    analysis["priority"] = "niski"
                    analysis["can_resolve"] = True
                    analysis["reason"] = f"Prosty problem: {keyword} (niski priorytet)"
                return analysis

        return analysis

    def generate_auto_response(self, user_input: str, analysis: Dict) -> str:
        # Generuje automatyczną odpowiedź na podstawie analizy
        if analysis.get("can_resolve", False):
            return f"Dziękuję za zgłoszenie! {analysis.get('reason', 'Rozwiązuję Twój problem automatycznie.')}\n\nCzy potrzebujesz dodatkowych informacji?"
        else:
            priority = analysis.get("priority", "średni")
            reason = analysis.get("reason", "Przekierowuję Cię do operatora.")

            if priority == "wysoki":
                return f"Dziękuję za zgłoszenie PILNEJ SPRAWY. {reason}\n\nPrzekierowuję Cię do operatora w trybie pilnym."
            elif priority == "krytyczny":
                return f"Dziękuję za zgłoszenie KRYTYCZNEJ SPRAWY. {reason}\n\nPrzekierowuję Cię do operatora w trybie awaryjnym."
            else:
                return f"Dziękuję za zgłoszenie. {reason}\n\nProszę czekać na połączenie."

    def get_default_response(self, user_input: str) -> Dict:
        # Domyślna odpowiedź, jeśli AI nie działa
        user_lower = user_input.lower()
        for key, value in self.knowledge_base.items():
            if key in user_lower:
                return {
                    "can_resolve": value["can_resolve"],
                    "priority": value["priority"],
                    "bpmn_step": value["bpmn_step"],
                    "auto_response": value["response"],
                    "reason": "Analiza na podstawie bazy wiedzy"
                }

        return {
            "can_resolve": False,
            "priority": "średni",
            "bpmn_step": "Określenie FINALNEGO priorytetu",
            "auto_response": "Dziękuję za zgłoszenie. Przeanalizowałem Twój problem i potrzebuję więcej informacji.\nPrzekierowuję Cię do operatora.",
            "reason": "Wymagana analiza przez człowieka"
        }

    def process_user_request(self, user_input: str) -> Dict:
        # Przetwarza zapytanie użytkownika
        print(f"\nUżytkownik: {user_input}")
        print("AI analizuje problem w kontekście BPMN...")

        # Analiza z AI
        analysis = self.analyze_with_ai(user_input)

        # Pobiera rzeczywisty przepływ BPMN
        bpmn_flow = self.get_real_bpmn_flow(analysis["priority"])

        result = {
            "user_input": user_input,
            "analysis": analysis,
            "bpmn_flow": bpmn_flow,
            "bpmn_step": analysis.get("bpmn_step", "Nieznany krok"),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        return result

    def format_response(self, result: Dict) -> str:
        # Formatuje odpowiedź dla użytkownika
        analysis = result["analysis"]
        bpmn_flow = result["bpmn_flow"]

        response = f"\nASYSTENT AI - OBSŁUGA ZGŁOSZEŃ\n"
        response += "=" * 60 + "\n"

        if analysis["can_resolve"]:
            response += "ROZWIĄZANIE AUTOMATYCZNE\n\n"
        else:
            priority = analysis["priority"].upper()
            if priority == "WYSOKI":
                response += "PILNA SPRAWA - PRZEKIEROWANIE DO OPERATORA\n\n"
            elif priority == "KRYTYCZNY":
                response += "KRYTYCZNA SPRAWA - PRZEKIEROWANIE DO OPERATORA\n\n"
            else:
                response += "PRZEKIEROWANIE DO OPERATORA\n\n"

        response += analysis["auto_response"] + "\n\n"

        response += f"ANALIZA:\n"
        response += f"• Priorytet: {analysis['priority'].upper()}\n"
        response += f"• Następny krok BPMN: {result['bpmn_step']}\n"
        response += f"• Powód: {analysis.get('reason', 'Standardowa analiza')}\n\n"

        response += bpmn_flow

        response += "\n" + "=" * 60
        response += f"\nCzas obsługi: {result['timestamp']}"
        response += f"\nProces: {os.path.basename(self.bpmn_file)}"

        return response

    def interactive_chat(self):
        # Interaktywny czat z użytkownikiem
        print("=" * 70)
        print("POLSKI ASYSTENT AI - SYSTEM OBSŁUGI ZGŁOSZEŃ BPMN")
        print("=" * 70)
        print(f"BPMN proces: {self.bpmn_file}")
        print(f"Zadania w procesie: {self.bpmn_data.get('total_tasks', 0)}")
        print("\nPrzykładowe problemy do zgłoszenia:")
        print("   NISKI PRIORYTET (automatyczne):")
        print("   • 'zapomniałem hasła'")
        print("   • 'jak zmienić hasło'")
        print("   ŚREDNI PRIORYTET (operator):")
        print("   • 'płatność nie przechodzi'")
        print("   • 'nie otrzymałem potwierdzenia zamówienia'")
        print("   • 'błąd podczas aktualizacji danych'")
        print("   • 'aplikacja się zawiesza'")
        print("   • 'nie otrzymuję e-maili od systemu'")
        print("   WYSOKI PRIORYTET (pilne):")
        print("   • 'konto zablokowane'")
        print("   • 'nieautoryzowana transakcja'")
        print("   KRYTYCZNY PRIORYTET (awaria):")
        print("   • 'zhakowane konto'")
        print("   • 'atak na system'")
        print("\nWpisz 'koniec' aby zakończyć")
        print("=" * 70)

        while True:
            try:
                user_input = input("\nTwój problem: ").strip()

                if user_input.lower() in ['koniec', 'exit', 'quit', 'q']:
                    print("\nDziękuję za skorzystanie z systemu BPMN AI!")
                    break

                if not user_input:
                    print("Proszę wpisać swój problem")
                    continue

                # Przetwarzanie zapytania
                result = self.process_user_request(user_input)
                print(self.format_response(result))

            except KeyboardInterrupt:
                print("\nZakończono przez użytkownika")
                break
            except Exception as e:
                print(f"Błąd: {str(e)}")


def main():
    # Główna funkcja uruchamiająca program
    print("Uruchamianie Asystenta AI")

    # Sprawdzenie obecności pliku BPMN
    if not os.path.exists("process.bpmn"):
        print("Brak pliku process.bpmn!")
        print("Umieść plik BPMN w tym samym folderze")
        return

    # Sprawdzenie połączenia z Ollama
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print("Ollama nie odpowiada poprawnie")
            print("Uruchom: ollama run gemma3:4b")
    except requests.exceptions.ConnectionError:
        print("Brak połączenia z Ollama - używam lokalnej bazy wiedzy")

    assistant = PolishAIAssistant("process.bpmn")

    # Tryb interaktywny
    assistant.interactive_chat()


if __name__ == "__main__":
    main()
import requests
import xml.etree.ElementTree as ET
import json
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class BpmnOllamaAnalyzer:
    def __init__(self, bpmn_file: str = "process.bpmn"):
        self.bpmn_file = bpmn_file
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model = os.getenv("OLLAMA_MODEL", "gemma3:4b")
        self.bpmn_xml = self.load_bpmn()

    def load_bpmn(self) -> str:
        """Ładuje BPMN XML z pliku"""
        try:
            with open(self.bpmn_file, 'r', encoding='utf-8') as f:
                print(f"Zaladowano BPMN plik: {self.bpmn_file}")
                return f.read()
        except FileNotFoundError:
            print(f"Plik {self.bpmn_file} nie znaleziony!")
            return ""
        except Exception as e:
            print(f"Blad podczas ladowania pliku: {str(e)}")
            return ""

    def extract_process_structure(self) -> Dict:
        """Wyodrębnia strukturę procesu z BPMN"""
        if not self.bpmn_xml:
            print("BPMN XML jest pusty")
            return {'process_id': 'unknown', 'process_name': 'Nieznany Proces', 'elements': {}}

        try:
            root = ET.fromstring(self.bpmn_xml)
        except ET.ParseError as e:
            print(f"Blad parsowania XML: {str(e)}")
            return {'process_id': 'unknown', 'process_name': 'Nieznany Proces', 'elements': {}}

        # Kilka możliwych przestrzeni nazw
        namespaces = {
            'bpmn': 'http://www.omg.org/spec/BPMN/20100524/MODEL',
            'zeebe': 'http://camunda.org/schema/zeebe/1.0',
            'camunda': 'http://camunda.org/schema/bpmn'
        }

        # Znajdź proces
        process = None
        for ns_prefix, ns_url in namespaces.items():
            process = root.find(f'.//{{{ns_url}}}process')
            if process is not None:
                break

        if process is None:
            print("Nie znaleziono elementu procesu w XML")
            # Utwórz podstawową strukturę
            return {
                'process_id': 'ai-analyze-request',
                'process_name': 'Proces Analizy Zapytania AI',
                'elements': {
                    'start_events': [],
                    'tasks': [],
                    'service_tasks': [],
                    'user_tasks': [],
                    'gateways': [],
                    'end_events': []
                },
                'total_elements': 0
            }

        # Znajdź wszystkie elementy
        elements = {
            'start_events': [],
            'tasks': [],
            'service_tasks': [],
            'user_tasks': [],
            'gateways': [],
            'end_events': []
        }

        # Uproszczone wyszukiwanie elementów
        try:
            # Znajdź wszystkie elementy po ich tagach
            for elem in root.iter():
                tag = elem.tag

                # Usuń przestrzeń nazw dla porównania
                if '}' in tag:
                    tag = tag.split('}')[1]

                if tag == 'startEvent':
                    elements['start_events'].append({
                        'id': elem.get('id', ''),
                        'name': elem.get('name', 'Zdarzenie Startowe')
                    })
                elif tag == 'task':
                    elements['tasks'].append({
                        'id': elem.get('id', ''),
                        'name': elem.get('name', 'Zadanie')
                    })
                elif tag == 'serviceTask':
                    elements['service_tasks'].append({
                        'id': elem.get('id', ''),
                        'name': elem.get('name', 'Zadanie Serwisowe'),
                        'type': elem.get('type', 'nieznany')
                    })
                elif tag == 'userTask':
                    elements['user_tasks'].append({
                        'id': elem.get('id', ''),
                        'name': elem.get('name', 'Zadanie Użytkownika')
                    })
                elif tag == 'exclusiveGateway':
                    elements['gateways'].append({
                        'id': elem.get('id', ''),
                        'name': elem.get('name', 'Bramka'),
                        'type': 'wyłączająca'
                    })
                elif tag == 'endEvent':
                    elements['end_events'].append({
                        'id': elem.get('id', ''),
                        'name': elem.get('name', 'Zdarzenie Końcowe')
                    })

        except Exception as e:
            print(f"Blad podczas przetwarzania elementow: {str(e)}")

        return {
            'process_id': process.get('id', 'ai-analyze-request'),
            'process_name': process.get('name', 'Proces Analizy Zapytania AI'),
            'elements': elements,
            'total_elements': sum(len(v) for v in elements.values())
        }

    def create_summary(self) -> str:
        """Tworzy krótki opis procesu dla AI"""
        structure = self.extract_process_structure()

        # Domyślny opis, jeśli struktura jest pusta
        if not structure or structure['total_elements'] == 0:
            return """# Analiza Procesu BPMN: Proces Analizy Zapytania AI

## Przegląd Procesu:
To jest system obsługi zapytań klientów wspomagany przez AI, który obsługuje zapytania poprzez wiele poziomów priorytetów z automatycznymi i wspomaganymi przez człowieka odpowiedziami.

## Główny Przepływ:
1. Użytkownik składa zapytanie
2. Asystent AI analizuje zapytanie używając słów kluczowych
3. Jeśli AI może rozwiązać → automatyczna odpowiedź
4. Jeśli AI nie może rozwiązać → określenie priorytetu:
   - NISKI: Informacje, sugestie, ulepszenia
   - ŚREDNI: Problemy, błędy, pytania
   - WYSOKI: Krytyczne incydenty, awarie
5. Przetwarzanie w zależności od priorytetu z różnymi SLA
6. Mechanizmy eskalacji dla nierozwiązanych problemów
7. Ankiety satysfakcji i zamknięcie zgłoszenia

## Kluczowe Funkcje:
- Wstępna analiza przez AI
- Wielopoziomowy system priorytetów
- Różne kolejki dla każdego priorytetu
- Procedury eskalacji
- Aktualizacja bazy wiedzy
- Ankiety satysfakcji klienta"""

        summary = f"""# Analiza Procesu BPMN: {structure['process_name']}

## Przegląd Procesu:
ID Procesu: {structure['process_id']}

## Podsumowanie Elementów:
- Zdarzenia Startowe: {len(structure['elements']['start_events'])}
- Zwykłe Zadania: {len(structure['elements']['tasks'])}
- Zadania Serwisowe: {len(structure['elements']['service_tasks'])}
- Zadania Użytkownika: {len(structure['elements']['user_tasks'])}
- Bramki Decyzyjne: {len(structure['elements']['gateways'])}
- Zdarzenia Końcowe: {len(structure['elements']['end_events'])}
- **Łączna liczba elementów:** {structure['total_elements']}

## Opis Przepływu Procesu:
To jest system obsługi zapytań wspomagany przez AI z wieloma poziomami priorytetów (Niski, Średni, Wysoki).
Główny przepływ:
1. Użytkownik składa zapytanie
2. AI analizuje zapytanie używając słów kluczowych
3. Decyzja: Czy AI może rozwiązać automatycznie?
   - TAK → Wyślij automatyczną odpowiedź → Koniec
   - NIE → Określ końcowy priorytet
4. Przetwarzanie wg priorytetu:
   - NISKI: Kolejka standardowa, czas oczekiwania: 5-20 min
   - ŚREDNI: Kolejka priorytetowa, czas oczekiwania: 0-5 min  
   - WYSOKI: Pomija wszystkie kolejki, natychmiastowe powiadomienie operatora
5. Egzekwowanie SLA w zależności od priorytetu
6. Mechanizmy eskalacji dla opóźnień
7. Rozwiązanie, dokumentacja, aktualizacja bazy wiedzy
8. Ankiety satysfakcji klienta
9. Zakończenie procesu

## Logika Biznesowa:
- AI uczy się z nowych rozwiązań, aby poprawić przyszłe odpowiedzi
- Operatorzy mają różne poziomy umiejętności (Junior, Senior, Manager)
- Krytyczne incydenty uruchamiają procedury awaryjne
- Masowe incydenty mają specjalne procedury obsługi
- Wszystkie rozwiązania są dokumentowane dla przyszłych referencji"""

        return summary

    def ask_ollama(self, question: str, context: str = None) -> str:
        """Wysyła zapytanie do Ollama"""
        if context is None:
            context = self.create_summary()

        prompt = f"""Jesteś asystentem AI analizującym proces BPMN (Business Process Model and Notation) dla systemu obsługi zapytań klientów wspomaganego przez AI.

KONTEKST PROCESU:
{context}

PYTANIE: {question}

Proszę udziel szczegółowej, ustrukturyzowanej odpowiedzi skupiając się na:
1. Logice biznesowej i przepływie
2. Punktach decyzyjnych i warunkach
3. Rolach i odpowiedzialnościach
4. Umowach SLA (Service Level Agreements)
5. Procedurach eskalacji
6. Integracji z systemem AI

Odpowiedz w jasnym, zwięzłym języku."""

        try:
            print(f"Zapytanie do Ollama: {question[:50]}...")
            response = requests.post(
                f'{self.ollama_url}/api/generate',
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False,
                    'options': {
                        'temperature': 0.7,
                        'num_predict': 500
                    }
                },
                timeout=30
            )
            if response.status_code == 200:
                return response.json()['response']
            else:
                return f"Blad z Ollama: {response.status_code} - {response.text}"
        except requests.exceptions.ConnectionError:
            return "Nie mozna polaczyc sie z Ollama. Upewnij sie, ze Ollama jest uruchomione: 'ollama run gemma3:4b'"
        except requests.exceptions.Timeout:
            return "Timeout zapytania. Ollama moze byc zajeta lub nie odpowiada."
        except Exception as e:
            return f"Blad: {str(e)}"

    def test_connection(self) -> bool:
        """Testuje polaczenie z Ollama"""
        try:
            print("Testowanie polaczenia z Ollama...")
            response = requests.get(f'{self.ollama_url}/api/tags', timeout=5)
            if response.status_code == 200:
                print("Ollama dziala!")
                return True
            else:
                print(f"Ollama odpowiada, ale z bledem: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("Nie udalo sie polaczyc z Ollama")
            print("Upewnij sie, ze Ollama jest uruchomione: ollama run gemma3:4b")
            return False
        except Exception as e:
            print(f"Blad: {str(e)}")
            return False

    def interactive_mode(self):
        """Tryb interaktywny dla zapytan"""
        print("=" * 60)
        print("Analizator Procesow BPMN z Ollama")
        print("=" * 60)

        # Pokaz informacje o procesie
        structure = self.extract_process_structure()
        print(f"Proces: {structure['process_name']} (ID: {structure['process_id']})")
        print(f"Laczna liczba elementow: {structure['total_elements']}")

        print("\nPrzykladowe pytania:")
        examples = [
            "Co robi ten proces?",
            "Jak dziala system priorytetow?",
            "Jakie sa SLA dla roznych typow zapytan?",
            "Jak odbywa sie eskalacja?",
            "Jaka jest rola AI w procesie?",
            "Kim sa uczestnicy procesu?",
            "Jak obslugiwane sa krytyczne incydenty?",
            "Jakie ankiety sa uzywane?",
            "Jak AI uczy sie z nowych przypadkow?",
            "Opisz caly przeplyw procesu"
        ]

        for i, example in enumerate(examples, 1):
            print(f"  {i}. {example}")

        print("\n" + "=" * 60)
        print("Wpisz 'quit' aby wyjsc")
        print("=" * 60)

        while True:
            try:
                question = input("\nTwoje pytanie: ").strip()

                if question.lower() in ['quit', 'exit', 'q', 'wyjsc']:
                    print("Do widzenia!")
                    break

                if not question:
                    continue

                print("\nAnaliza...")
                answer = self.ask_ollama(question)
                print(f"\nOdpowiedz:\n{'-' * 40}")
                print(answer)
                print(f"{'-' * 40}\n")

            except KeyboardInterrupt:
                print("\nPrzerwano przez uzytkownika")
                break
            except Exception as e:
                print(f"Blad: {str(e)}")


def main():
    print("Uruchamianie Analizatora BPMN...")

    # Sprawdz obecnosc pliku
    if not os.path.exists("process.bpmn"):
        print("Plik process.bpmn nie znaleziony!")
        print("Upewnij sie, ze plik znajduje sie w tym samym folderze")
        return

    analyzer = BpmnOllamaAnalyzer("process.bpmn")

    # Test polaczenia
    if not analyzer.test_connection():
        print("\nSprawdz ustawienia Ollama:")
        print("   1. Uruchom Ollama: ollama run gemma3:4b")
        print("   2. Sprawdz URL w pliku .env")
        print("   3. Upewnij sie, ze port 11434 jest dostepny")
        return

    # Prosty test
    print("\nTestowanie polaczenia z AI...")
    test_response = analyzer.ask_ollama("Powiedz czesc i potwierdz, ze jestes gotowy analizowac procesy BPMN.")
    print(f"Testowa odpowiedz: {test_response[:100]}...")

    # Tryb interaktywny
    analyzer.interactive_mode()


if __name__ == "__main__":
    main()
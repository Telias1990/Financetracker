#Importe der zur Ausführung benötigt werden
#json, os und csv, date, dateline, defaultdict, collections und sys
import json
import csv
import os
from datetime import date, datetime
import sys
from collections import defaultdict

# Globale Variablen
TRANSACTIONS = []
BUDGETS = {}
DATA_FILE_JSON = 'data.json'
DATA_FILE_CSV = 'data.csv'
BUDGET_FILE = 'budgets.json' # Budgets werden nur in JSON gespeichert, da einfacher
PREFERRED_FORMAT = 'json'

#Abfrage des Aufrufens der Datei

def get_data_file_name():
    return DATA_FILE_JSON if PREFERRED_FORMAT == 'json' else DATA_FILE_CSV

#Kernfunktionen ausführen und Bugdetalarm berücksichtigen
#a) Fügt eine neue Transaktion hinzu und prüft das Budget bei Ausgaben.
def add_transaction(amount, category, description, date_str=None):
    if date_str is None:
        date_str = str(date.today())
        
    try:
        amount = float(amount)
    except ValueError:
        print("Fehler: Der Betrag muss eine Zahl sein.")
        return

    transaction = {
        "datum": date_str,
        "betrag": amount,
        "kategorie": category.capitalize(),
        "beschreibung": description
    }
    TRANSACTIONS.append(transaction)
    print(f"\nTransaktion hinzugefügt: {description} ({amount:.2f} EUR)")

    # Bonus 1: Budget-Prüfung nur bei Ausgaben (negativer Betrag)
    if amount < 0:
        check_budget_alert(category.capitalize(), amount)

#b) Prüft, ob das Budget für die Kategorie überschritten wurde.
def check_budget_alert(category, amount):

    if category in BUDGETS:
        current_month = date.today().strftime("%Y-%m")
        # Berechne bisherige Ausgaben in dieser Kategorie für den aktuellen Monat
        monthly_spend = sum(t['betrag'] for t in TRANSACTIONS 
                            if t['kategorie'] == category and 
                               t['datum'].startswith(current_month) and 
                               t['betrag'] < 0)
        
        limit = BUDGETS[category]
        # Wir addieren den neuen negativen Betrag zur Summe
        total_spend = abs(monthly_spend)

        if total_spend > limit:
            print(f"\nACHTUNG BUDGET-ÜBERSchreitung in '{category}'!")
            print(f"Limit: {limit:.2f} EUR, Ausgegeben diesen Monat: {total_spend:.2f} EUR")
        elif total_spend > limit * 0.8:
             print(f"\nHinweis: Das Budget für '{category}' (Limit: {limit:.2f} EUR) ist zu 80% aufgebraucht.")

#c) Zeigt alle Transaktionen an, die in den Dateien erfasst wurden. 
def show_transactions(transactions_list=None):
    # Unverändert
    if transactions_list is None:
        transactions_list = TRANSACTIONS
    if not transactions_list:
        print("\nKeine Transaktionen vorhanden.")
        return
    print(f"\n--- Transaktionen ({len(transactions_list)} Einträge) ---")
    print(f"{'Datum':<12} | {'Betrag':<10} | {'Kategorie':<15} | Beschreibung")
    print("-" * 60)
    for t in transactions_list:
        betrag_str = f"{t['betrag']:.2f} EUR"
        print(f"{t['datum']:<12} | {betrag_str:<10} | {t['kategorie']:<15} | {t['beschreibung']}")
    print("-" * 60)

#d) Gibt den gesamten Salto wieder.
def calculate_balance():
    total = sum(t['betrag'] for t in TRANSACTIONS)
    print(f"\nGesamtsaldo: {total:.2f} EUR")
    return total

#e) Filtert die Kategorien in der Abfrage heraus.
def filter_by_category(category):
    # Unverändert
    filtered_list = [t for t in TRANSACTIONS if t['kategorie'].lower() == category.lower()]
    print(f"\n--- Filtered by Category: '{category}' ---")
    show_transactions(filtered_list)
    return filtered_list

#f) Erlaubt dem Benutzer, Budgets für Kategorien festzulegen.

def set_budget():
    category = input("Für welche Kategorie möchten Sie ein Budget setzen? (z.B. Essen): ").capitalize()
    try:
        limit = float(input(f"Monatliches Budget für '{category}' eingeben: "))
        if limit <= 0:
            print("Budget muss positiv sein.")
            return
        BUDGETS[category] = limit
        print(f"Budget von {limit:.2f} EUR für Kategorie '{category}' gesetzt.")
        save_budgets_to_file()
    except ValueError:
        print("Ungültige Eingabe für das Limit.")

#g) Speichert die Budgets in der budgets.json Datei
def save_budgets_to_file():
    with open(BUDGET_FILE, 'w', encoding='utf-8') as f:
        json.dump(BUDGETS, f, ensure_ascii=False, indent=4)
    print(f"Budgets erfolgreich in {BUDGET_FILE} gespeichert.")

#h) Lädt Budgets beim Start des Programms.
def load_budgets_from_file():
    global BUDGETS
    if os.path.exists(BUDGET_FILE):
        try:
            with open(BUDGET_FILE, 'r', encoding='utf-8') as f:
                BUDGETS = json.load(f)
            print(f"Budgets aus {BUDGET_FILE} geladen.")
        except json.JSONDecodeError:
            print(f"Fehler beim Laden der Budgets aus {BUDGET_FILE}.")
    else:
        print(f"Hinweis: Budget-Datei '{BUDGET_FILE}' nicht gefunden.")

#i) Zeigt verschiedene Statistiken und Monatsübersichten an.

def display_statistics():
    if not TRANSACTIONS:
        print("\nKeine Transaktionen für Statistiken vorhanden.")
        return

    print("\n--- Finanzstatistiken (Aktueller Monat) ---")
    current_month_prefix = date.today().strftime("%Y-%m")
    monthly_expenses = defaultdict(float)
    total_monthly_expenses = 0
    total_monthly_income = 0
    
    #  - Sortieren der Transaktionen chronologisch (für konsistente Durchschnittsberechnung)
    sorted_transactions = sorted(TRANSACTIONS, key=lambda t: t['datum'])

    for t in sorted_transactions:
        if t['datum'].startswith(current_month_prefix):
            if t['betrag'] < 0:
                category = t['kategorie']
                monthly_expenses[category] += abs(t['betrag'])
                total_monthly_expenses += abs(t['betrag'])
            else:
                total_monthly_income += t['betrag']

    print(f"Gesamte Einnahmen diesen Monat: {total_monthly_income:.2f} EUR")
    print(f"Gesamte Ausgaben diesen Monat: {total_monthly_expenses:.2f} EUR")
    
    # - Top 3 teuerste Kategorien
    if monthly_expenses:
        sorted_categories = sorted(monthly_expenses.items(), key=lambda item: item[1], reverse=True)
        print("\nTop 3 teuerste Kategorien:")
        for i, (cat, amount) in enumerate(sorted_categories[:3]):
            print(f"{i+1}. {cat}: {amount:.2f} EUR")

    # - Durchschnittliche tägliche Ausgabe (sehr vereinfacht auf Basis des aktuellen Datums)
    days_so_far = date.today().day
    if days_so_far > 0:
        avg_daily = total_monthly_expenses / days_so_far
        print(f"\nDurchschnittliche tägliche Ausgabe (bisher): {avg_daily:.2f} EUR")

    # - Sparquote (einfache Definition: Einnahmen - Ausgaben / Einnahmen * 100)
    if total_monthly_income > 0:
        savings_rate = ((total_monthly_income - total_monthly_expenses) / total_monthly_income) * 100
        print(f"Sparquote diesen Monat: {savings_rate:.1f}%")


#j) Speichern der Daten

def save_to_file():
    filename = get_data_file_name()
    if PREFERRED_FORMAT == 'json':
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(TRANSACTIONS, f, ensure_ascii=False, indent=4)
        # print(f"\nDaten erfolgreich in {filename} (JSON) gespeichert.")
        
    elif PREFERRED_FORMAT == 'csv':
        if not TRANSACTIONS: return
        # - CSV erfordert konsistente Schlüssel. Verwenden Sie aus Sicherheitsgründen den vollständigen Schlüsselsatz aller Transaktionen.
        all_keys = set().union(*(d.keys() for d in TRANSACTIONS))
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(all_keys))
            writer.writeheader()
            writer.writerows(TRANSACTIONS)
        # print(f"\nDaten erfolgreich in {filename} (CSV) gespeichert.")
    
    # Stelle sicher, dass Budgets auch gespeichert werden, wenn man Speichern wählt
    save_budgets_to_file()
    print("Alle Daten (Transaktionen & Budgets) gespeichert.")

#k) Laden der Daten
def load_from_file():
    global TRANSACTIONS
    filename = get_data_file_name()

    if not os.path.exists(filename):
        print(f"Hinweis: Transaktionsdatei '{filename}' nicht gefunden. Starte mit leerer Liste.")
    else:
        print(f"Lade Transaktionen aus {filename}...")
        if PREFERRED_FORMAT == 'json':
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    TRANSACTIONS = json.load(f)
                print("Laden abgeschlossen.")
            except json.JSONDecodeError:
                print(f"Fehler beim Lesen der JSON-Datei {filename}. Datei ist möglicherweise beschädigt.")
                sys.exit(1)
                
        elif PREFERRED_FORMAT == 'csv':
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    TRANSACTIONS = list(reader)
                    for t in TRANSACTIONS:
                        t['betrag'] = float(t['betrag'])
            except Exception as e:
                print(f"Fehler beim Lesen der CSV-Datei {filename}: {e}")
                sys.exit(1)
        
    # - Laden der Budgets
    load_budgets_from_file()


#l) Benutzerinteraktion: Hauptmenü

def main_menu():
    # - Zeigt das Hauptmenü an und verarbeitet Benutzereingaben.
    load_from_file()

    while True:
        print("\n" + "="*40)
        print("Persönlicher Finanz-Tracker Menü")
        print("="*40)
        print("1. Einnahme hinzufügen")
        print("2. Ausgabe hinzufügen")
        print("3. Alle Transaktionen anzeigen")
        print("4. Nach Kategorie filtern")
        print("5. Kontostand anzeigen")
        print("6. Budget festlegen/aktualisieren (Bonus)")
        print("7. Statistiken anzeigen (Bonus)")
        print("8. Speichern & Beenden")
        print("9. Programm beenden (ohne Speichern)")
        print("="*40)

        choice = input("Wählen Sie eine der Optionen (1-9): ")

        if choice == '1' or choice == '2':
            try:
                amount = float(input("Betrag eingeben (z.B. 50.00): "))
                if choice == '2': amount = -abs(amount)
                category = input("Kategorie eingeben (z.B. Gehalt, Miete): ")
                description = input("Beschreibung eingeben: ")
                add_transaction(amount, category, description)
            except ValueError:
                print("Ungültige Eingabe für Betrag.")
        
        elif choice == '3':
            show_transactions()
        
        elif choice == '4':
            category = input("Geben Sie die Kategorie zum Filtern ein: ")
            filter_by_category(category)
            
        elif choice == '5':
            calculate_balance()
        
        elif choice == '6':
            set_budget() # Bonus 1 Menüpunkt
            
        elif choice == '7':
            display_statistics() # Bonus 2 Menüpunkt

        elif choice == '8':
            save_to_file()
            print("Programm wird beendet.")
            break

        elif choice == '9':
            print("Programm wird ohne Speichern beendet.")
            break
            
        else:
            print("Ungültige Auswahl. Bitte geben Sie eine Zahl von 1 bis 9 ein.")

# Startpunkt des Skripts
if __name__ == "__main__":
    main_menu()
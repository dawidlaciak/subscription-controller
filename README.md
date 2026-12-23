# Subscription Controller

REST API do zarządzania subskrypcjami (Netflix, Spotify, siłownia i podobne), zbudowane we FastAPI. Dane są zapisywane w bazie SQLite.

## Funkcje

- Dodawanie, wyświetlanie, edycja i usuwanie subskrypcji (CRUD)
- Walidacja danych wejściowych: nazwa, cena z maksymalnie dwoma miejscami po przecinku, trzyliterowy kod waluty (np. `PLN`), cykl płatności i kategoria
- Dodatkowa walidacja po stronie bazy (ograniczenia `CHECK` dla waluty, cyklu i kategorii)
- Trwałe przechowywanie danych: rekordy przetrwają restart serwera
- Automatyczna dokumentacja API (Swagger UI)
- Endpoint `/health` do sprawdzenia stanu aplikacji

## Stack

- Python
- FastAPI
- Pydantic v2
- SQLAlchemy 2.0
- SQLite
- Uvicorn

## Struktura projektu

```
app/
├── main.py          # aplikacja FastAPI i podpięcie routerów
├── database.py      # silnik, sesje, klasa bazowa, zależność get_db
├── models.py        # modele SQLAlchemy (tabele)
├── schemas.py       # modele Pydantic (dane wejściowe i odpowiedzi API)
├── utils.py         # funkcje pomocnicze
└── routers/
    └── subscriptions.py
create_tables.py     # jednorazowy skrypt tworzący tabele
```

## Uruchomienie

1. Sklonuj repozytorium:
   ```bash
   git clone https://github.com/dawidlaciak/subscription-controller.git
   cd subscription-controller
   ```
2. Utwórz i aktywuj środowisko wirtualne:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```
4. Utwórz tabele w bazie (plik `database.db` powstanie w głównym katalogu):
   ```bash
   python create_tables.py
   ```
5. Uruchom serwer:
   ```bash
   uvicorn app.main:app --reload
   ```
6. Dokumentacja API jest dostępna pod adresem: http://127.0.0.1:8000/docs

## Endpointy

| Metoda | Ścieżka                    | Opis                          | Kody odpowiedzi   |
|--------|----------------------------|-------------------------------|-------------------|
| GET    | `/health`                  | Stan aplikacji                | 200               |
| GET    | `/subscriptions`           | Lista subskrypcji             | 200               |
| POST   | `/subscriptions`           | Dodanie subskrypcji           | 201, 422          |
| GET    | `/subscriptions/{id}`      | Pobranie jednej subskrypcji   | 200, 404, 422     |
| PUT    | `/subscriptions/{id}`      | Aktualizacja subskrypcji      | 200, 404, 422     |
| DELETE | `/subscriptions/{id}`      | Usunięcie subskrypcji         | 204, 404, 422     |

## Przykład

Żądanie `POST /subscriptions`:

```json
{
  "name": "Spotify",
  "price": "23.99",
  "currency": "PLN",
  "cycle": "miesięczny",
  "next_payment_date": "2027-01-15",
  "category": "rozrywka"
}
```

Dopuszczalne wartości: `cycle` to `miesięczny` lub `roczny`, a `category` to `rozrywka`, `zdrowie`, `oprogramowanie`, `zakupy` lub `edukacja`.
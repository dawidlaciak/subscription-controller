# Subscription Controller

REST API do zarządzania subskrypcjami (Netflix, Spotify, siłownia i podobne), zbudowane we FastAPI. Projekt jest rozwijany etapami: obecnie dane są przechowywane w pamięci aplikacji.

## Funkcje

- Dodawanie, wyświetlanie, edycja i usuwanie subskrypcji (CRUD)
- Walidacja danych wejściowych: nazwa, cena z maksymalnie dwoma miejscami po przecinku, trzyliterowy kod waluty (np. `PLN`), cykl płatności i kategoria
- Automatyczna dokumentacja API (Swagger UI)
- Endpoint `/health` do sprawdzenia stanu aplikacji

> **Uwaga:** dane są trzymane w pamięci, więc po restarcie serwera wracają do wartości początkowych.

## Stack

- Python
- FastAPI
- Pydantic v2
- Uvicorn

## Uruchomienie

1. Sklonuj repozytorium:
   ```bash
   git clone https://github.com/dawidlaciak/subscription-controller.git
   cd subscription-controller
   ```
2. Utwórz i aktywuj środowisko wirtualne:
   ```bash
   python -m venv .venv
   .venv/Scripts/activate
   ```
3. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```
4. Uruchom serwer:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Dokumentacja API jest dostępna pod adresem: http://127.0.0.1:8000/docs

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
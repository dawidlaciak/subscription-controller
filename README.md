# Subscriptions Controller

REST API do zarządzania subskrypcjami (Netflix, Spotify, siłownia i podobne), zbudowane we FastAPI. Dane są przechowywane w PostgreSQL, a schemat bazy jest wersjonowany migracjami Alembica. API pozwala też rejestrować użytkowników, których hasła są zapisywane wyłącznie w postaci hashy.

## Funkcje

- Dodawanie, wyświetlanie, edycja i usuwanie subskrypcji (CRUD)
- Rejestracja użytkowników z walidacją adresu e-mail, normalizacją do małych liter i obsługą duplikatów (409)
- Bezpieczne przechowywanie haseł: hashowanie algorytmem Argon2, odpowiedzi API nigdy nie zawierają hasła
- Walidacja danych wejściowych: nazwa, cena z maksymalnie dwoma miejscami po przecinku, trzyliterowy kod waluty (np. `PLN`), cykl płatności, kategoria i opcjonalna notatka
- Dodatkowa walidacja po stronie bazy (ograniczenia `CHECK` dla waluty, cyklu i kategorii, unikalność e-maila)
- Trwałe przechowywanie danych w PostgreSQL (Docker Compose)
- Migracje schematu bazy (Alembic)
- Konfiguracja przez zmienne środowiskowe (`.env`)
- Automatyczna dokumentacja API (Swagger UI)
- Endpoint `/health` do sprawdzenia stanu aplikacji

## Stack

- Python
- FastAPI
- Pydantic v2 i pydantic-settings
- SQLAlchemy 2.0
- PostgreSQL 19 (Docker)
- Alembic
- pwdlib (Argon2)
- Uvicorn

## Struktura projektu

```
app/
├── main.py          # aplikacja FastAPI i podpięcie routerów
├── config.py        # ustawienia wczytywane z .env
├── database.py      # silnik, sesje, klasa bazowa, zależność get_db
├── models.py        # modele SQLAlchemy (tabele)
├── schemas.py       # modele Pydantic (dane wejściowe i odpowiedzi API)
├── security.py      # hashowanie i weryfikacja haseł
├── utils.py         # funkcje pomocnicze
└── routers/
    ├── subscriptions.py
    └── users.py
alembic/             # migracje bazy danych
alembic.ini
docker-compose.yml   # PostgreSQL
.env.example         # wzór konfiguracji
```

## Wymagania

- Python 3.12 lub nowszy
- Docker z Docker Compose

## Uruchomienie

1. Sklonuj repozytorium:
   ```bash
   git clone https://github.com/dawidlaciak/subscription-controller.git
   cd subscription-controller
   ```
2. Utwórz i aktywuj środowisko wirtualne:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate         # Linux/macOS: source .venv/bin/activate
   ```
3. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```
4. Utwórz plik konfiguracyjny i uzupełnij go własnymi wartościami (użytkownik, hasło i nazwa bazy):
   ```bash
   copy .env.example .env         # Linux/macOS: cp .env.example .env
   ```
5. Uruchom bazę danych:
   ```bash
   docker compose up -d
   ```
6. Zastosuj migracje:
   ```bash
   alembic upgrade head
   ```
7. Uruchom serwer:
   ```bash
   uvicorn app.main:app --reload
   ```
8. Dokumentacja API jest dostępna pod adresem: http://127.0.0.1:8000/docs

## Konfiguracja

Aplikacja czyta ustawienia z pliku `.env` (nie jest on częścią repozytorium).

| Zmienna       | Opis                          | Domyślnie   |
|---------------|-------------------------------|-------------|
| `DB_USER`     | Użytkownik bazy               | brak        |
| `DB_PASSWORD` | Hasło do bazy                 | brak        |
| `DB_NAME`     | Nazwa bazy                    | brak        |
| `DB_HOST`     | Adres bazy                    | `localhost` |
| `DB_PORT`     | Port bazy na komputerze       | `5433`      |

Port `5433` jest zgodny z mapowaniem w `docker-compose.yml` (kontener nasłuchuje na 5432). Jeśli zmienisz go w pliku Compose, zmień też `DB_PORT`.

## Migracje

```bash
alembic upgrade head                                  # zastosuj wszystkie migracje
alembic revision --autogenerate -m "opis zmiany"      # nowa migracja na podstawie modeli
alembic downgrade -1                                  # cofnij ostatnią migrację
```

Wygenerowaną migrację zawsze przeczytaj przed uruchomieniem. Uwaga: `docker compose down -v` usuwa wolumen z danymi.

## Endpointy

| Metoda | Ścieżka                    | Opis                          | Kody odpowiedzi        |
|--------|----------------------------|-------------------------------|------------------------|
| GET    | `/health`                  | Stan aplikacji                | 200                    |
| POST   | `/users`                   | Rejestracja użytkownika       | 201, 409, 422          |
| GET    | `/subscriptions`           | Lista subskrypcji             | 200                    |
| POST   | `/subscriptions`           | Dodanie subskrypcji           | 201, 422               |
| GET    | `/subscriptions/{id}`      | Pobranie jednej subskrypcji   | 200, 404, 422          |
| PUT    | `/subscriptions/{id}`      | Aktualizacja subskrypcji      | 200, 404, 422          |
| DELETE | `/subscriptions/{id}`      | Usunięcie subskrypcji         | 204, 404, 422          |

## Przykłady

Żądanie `POST /users`:

```json
{
  "email": "jan@example.com",
  "password": "mocne-haslo-123"
}
```

Odpowiedź (hasło nigdy nie jest zwracane, a adres jest zapisywany małymi literami):

```json
{
  "id": 1,
  "email": "jan@example.com"
}
```

Żądanie `POST /subscriptions`:

```json
{
  "name": "Spotify",
  "price": "23.99",
  "currency": "PLN",
  "cycle": "miesięczny",
  "next_payment_date": "2027-01-15",
  "category": "rozrywka",
  "notes": "Plan rodzinny"
}
```

Dopuszczalne wartości: `cycle` to `miesięczny` lub `roczny`, a `category` to `rozrywka`, `zdrowie`, `oprogramowanie`, `zakupy` lub `edukacja`. Pole `notes` jest opcjonalne. Hasło użytkownika musi mieć co najmniej 8 znaków.
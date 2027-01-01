# Subscriptions Controller

[![Tests](https://github.com/dawidlaciak/subscription-controller/actions/workflows/tests.yml/badge.svg)](https://github.com/dawidlaciak/subscription-controller/actions/workflows/tests.yml)

REST API do zarządzania subskrypcjami (Netflix, Spotify, siłownia i podobne), zbudowane we FastAPI. Każdy użytkownik widzi i zarządza wyłącznie własnymi subskrypcjami. Dane są przechowywane w PostgreSQL, a schemat bazy jest wersjonowany migracjami Alembica.

## Funkcje

- Rejestracja użytkowników z walidacją adresu e-mail, normalizacją do małych liter i obsługą duplikatów (409)
- Bezpieczne przechowywanie haseł: hashowanie algorytmem Argon2, odpowiedzi API nigdy nie zawierają hasła
- Logowanie i uwierzytelnianie tokenem JWT (OAuth2 Password Flow, nagłówek `Authorization: Bearer`)
- Izolacja danych: subskrypcje są przypisane do właściciela, a próba dostępu do cudzej subskrypcji kończy się odpowiedzią 404
- Dodawanie, wyświetlanie, edycja i usuwanie subskrypcji (CRUD)
- Walidacja danych wejściowych: nazwa, cena z maksymalnie dwoma miejscami po przecinku, trzyliterowy kod waluty (np. `PLN`), cykl płatności, kategoria i opcjonalna notatka
- Dodatkowa walidacja po stronie bazy (ograniczenia `CHECK`, unikalność e-maila, klucz obcy z kaskadowym usuwaniem)
- Automatyczne wyliczanie daty następnej płatności na podstawie daty pierwszej płatności i cyklu
- Lista nadchodzących płatności (`/subscriptions/upcoming`)
- Zadanie w tle odświeżające przeterminowane daty płatności (APScheduler)
- Testy (pytest) uruchamiane automatycznie w GitHub Actions
- Uruchamianie całej aplikacji jednym poleceniem (Docker Compose)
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
- PyJWT
- Uvicorn
- APScheduler
- pytest
- Docker i Docker Compose
- GitHub Actions

## Struktura projektu

```
app/
├── main.py          # aplikacja FastAPI, routery i harmonogram zadań
├── config.py        # ustawienia wczytywane z .env
├── database.py      # silnik, sesje, klasa bazowa, zależność get_db
├── dependencies.py  # zależności FastAPI (get_current_user)
├── models.py        # modele SQLAlchemy (tabele)
├── schemas.py       # modele Pydantic (dane wejściowe i odpowiedzi API)
├── types.py         # wspólne typy (cykl płatności, kategoria)
├── billing.py       # wyliczanie terminów płatności
├── services.py      # aktualizacja daty następnej płatności
├── maintenance.py   # zadanie w tle odświeżające daty
├── security.py      # hashowanie haseł i tworzenie tokenów JWT
├── utils.py         # funkcje pomocnicze
└── routers/
    ├── auth.py          # logowanie
    ├── subscriptions.py
    └── users.py
alembic/             # migracje bazy danych
tests/               # testy pytest
.github/workflows/   # CI
Dockerfile
docker-compose.yml   # API i PostgreSQL
.env.example         # wzór konfiguracji
```

## Wymagania

- Docker z Docker Compose
- Python 3.12 lub nowszy (tylko do uruchamiania bez kontenera i do testów)

## Konfiguracja wstępna

```bash
git clone https://github.com/dawidlaciak/subscription-controller.git
cd subscription-controller
copy .env.example .env         # Linux/macOS: cp .env.example .env
```

W pliku `.env` ustaw `DB_PASSWORD` i `SECRET_KEY`. Losowy klucz wygenerujesz poleceniem:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Uruchomienie w Dockerze

```bash
docker compose up --build -d
```

Compose uruchamia bazę, a gdy jest gotowa, startuje API, które najpierw wykonuje migracje. Dokumentacja jest pod adresem http://127.0.0.1:8000/docs.

```bash
docker compose logs api     # logi aplikacji
docker compose down         # zatrzymanie (dane zostają)
```

## Uruchomienie lokalne

W kontenerze działa tylko baza:

```bash
python -m venv .venv
.venv\Scripts\activate         # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
alembic upgrade head
uvicorn app.main:app --reload
```

## Testy

```bash
python -m pytest
```

Testy używają bazy SQLite w pamięci, więc PostgreSQL nie musi działać. Potrzebny jest natomiast plik `.env` (lub zmienne `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `SECRET_KEY`), bo konfiguracja jest wczytywana przy imporcie aplikacji.

## Konfiguracja

Aplikacja czyta ustawienia z pliku `.env` (nie jest on częścią repozytorium).

| Zmienna                       | Opis                                   | Domyślnie   |
|-------------------------------|----------------------------------------|-------------|
| `DB_USER`                     | Użytkownik bazy                        | brak        |
| `DB_PASSWORD`                 | Hasło do bazy                          | brak        |
| `DB_NAME`                     | Nazwa bazy                             | brak        |
| `DB_HOST`                     | Adres bazy                             | `127.0.0.1` |
| `DB_PORT`                     | Port bazy na komputerze                | `5433`      |
| `SECRET_KEY`                  | Tajny klucz do podpisywania tokenów    | brak        |
| `ALGORITHM`                   | Algorytm podpisu tokenu                | `HS256`     |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Czas ważności tokenu w minutach        | `15`        |

W Docker Compose `DB_HOST` i `DB_PORT` są nadpisywane (`db`, `5432`). Port `5433` jest zgodny z mapowaniem w `docker-compose.yml` (kontener nasłuchuje na 5432). Jeśli zmienisz go w pliku Compose, zmień też `DB_PORT`.

`SECRET_KEY` powinien mieć co najmniej 32 znaki i musi pozostać tajny. Jego wyciek pozwala wystawiać tokeny na dowolnego użytkownika, a jego zmiana unieważnia wszystkie wydane tokeny.

## Daty płatności

Klient podaje `first_payment_date` (może być w przeszłości). Pole `next_payment_date` wylicza serwer: to pierwszy termin nie wcześniejszy niż dzisiaj.

- Każdy termin jest liczony od daty pierwszej płatności, więc dzień miesiąca się nie „przesuwa”: dla 31 stycznia kolejne terminy to koniec lutego, potem 31 marca.
- Data jest przeliczana przy dodaniu i edycji subskrypcji, a przeterminowane daty odświeża zadanie w tle: przy starcie aplikacji i codziennie o 00:05 UTC.
- „Dzisiaj” oznacza datę w UTC.

## Uwierzytelnianie

1. Zarejestruj użytkownika (`POST /users`).
2. Zaloguj się (`POST /auth/login`). Endpoint przyjmuje **formularz** (nie JSON) z polami `username` (adres e-mail) i `password` i zwraca token:
   ```json
   {
     "access_token": "<token>",
     "token_type": "bearer"
   }
   ```
3. Dołącz token do żądań chronionych endpointów w nagłówku `Authorization: Bearer <token>`. W Swagger UI wystarczy kliknąć **Authorize** i podać e-mail oraz hasło.

Brak tokenu, token niepoprawny lub przeterminowany daje odpowiedź 401.

Token JWT jest podpisany, ale **nie zaszyfrowany**: jego zawartość można odczytać, więc nie przechowuje się w nim żadnych tajnych danych.

## Migracje

```bash
alembic upgrade head                                  # zastosuj wszystkie migracje
alembic revision --autogenerate -m "opis zmiany"      # nowa migracja na podstawie modeli
alembic downgrade -1                                  # cofnij ostatnią migrację
```

Wygenerowaną migrację zawsze przeczytaj przed uruchomieniem. Uwaga: `docker compose down -v` usuwa wolumen z danymi.

## Endpointy

| Metoda | Ścieżka                    | Opis                              | Token | Kody odpowiedzi   |
|--------|----------------------------|-----------------------------------|-------|-------------------|
| GET    | `/health`                  | Stan aplikacji                    | nie   | 200               |
| POST   | `/users`                   | Rejestracja użytkownika           | nie   | 201, 409, 422     |
| POST   | `/auth/login`              | Logowanie, zwraca token           | nie   | 200, 401, 422     |
| GET    | `/users/me`                | Dane zalogowanego użytkownika     | tak   | 200, 401          |
| GET    | `/subscriptions`           | Lista własnych subskrypcji        | tak   | 200, 401          |
| POST   | `/subscriptions`           | Dodanie subskrypcji               | tak   | 201, 401, 422     |
| GET    | `/subscriptions/upcoming`  | Nadchodzące płatności             | tak   | 200, 401, 422     |
| GET    | `/subscriptions/{id}`      | Pobranie jednej subskrypcji       | tak   | 200, 401, 404, 422|
| PUT    | `/subscriptions/{id}`      | Aktualizacja subskrypcji          | tak   | 200, 401, 404, 422|
| DELETE | `/subscriptions/{id}`      | Usunięcie subskrypcji             | tak   | 204, 401, 404, 422|

Cudza subskrypcja daje odpowiedź 404, a nie 403, dzięki czemu API nie zdradza, że taki rekord istnieje.

`/subscriptions/upcoming?days=7` zwraca płatności od dzisiaj do dzisiaj + `days` (włącznie), posortowane po dacie. `days` przyjmuje wartości od 1 do 365, domyślnie 7.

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

Logowanie (`POST /auth/login`, dane formularza):

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=jan@example.com" \
  -d "password=mocne-haslo-123"
```

Żądanie `POST /subscriptions` (z nagłówkiem `Authorization: Bearer <token>`):

```json
{
  "name": "Spotify",
  "price": "23.99",
  "currency": "PLN",
  "cycle": "miesięczny",
  "first_payment_date": "2027-01-15",
  "category": "rozrywka",
  "notes": "Plan rodzinny"
}
```

Odpowiedź zawiera dodatkowo `id` oraz wyliczone `next_payment_date`. Właściciel subskrypcji jest ustalany na podstawie tokenu, a nie danych z żądania. Dopuszczalne wartości: `cycle` to `miesięczny` lub `roczny`, a `category` to `rozrywka`, `zdrowie`, `oprogramowanie`, `zakupy` lub `edukacja`. Pole `notes` jest opcjonalne. Hasło użytkownika musi mieć co najmniej 8 znaków.

## Znane ograniczenia

- Rejestracja zwraca 409 dla istniejącego adresu e-mail, więc da się sprawdzić, czy konto istnieje. To świadomy kompromis między wygodą a prywatnością.
- Token dostępu wygasa po ustalonym czasie, ale nie ma jeszcze mechanizmu jego odwoływania ani odświeżania.
- Harmonogram działa wewnątrz procesu API, więc aplikacja zakłada jeden proces. Przy kilku workerach zadanie uruchomiłoby się w każdym z nich.

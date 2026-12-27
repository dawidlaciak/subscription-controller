# Subscriptions Controller

REST API do zarządzania subskrypcjami (Netflix, Spotify, siłownia i podobne), zbudowane we FastAPI. Każdy użytkownik widzi i zarządza wyłącznie własnymi subskrypcjami. Dane są przechowywane w PostgreSQL, a schemat bazy jest wersjonowany migracjami Alembica.

## Funkcje

- Rejestracja użytkowników z walidacją adresu e-mail, normalizacją do małych liter i obsługą duplikatów (409)
- Bezpieczne przechowywanie haseł: hashowanie algorytmem Argon2, odpowiedzi API nigdy nie zawierają hasła
- Logowanie i uwierzytelnianie tokenem JWT (OAuth2 Password Flow, nagłówek `Authorization: Bearer`)
- Izolacja danych: subskrypcje są przypisane do właściciela, a próba dostępu do cudzej subskrypcji kończy się odpowiedzią 404
- Dodawanie, wyświetlanie, edycja i usuwanie subskrypcji (CRUD)
- Walidacja danych wejściowych: nazwa, cena z maksymalnie dwoma miejscami po przecinku, trzyliterowy kod waluty (np. `PLN`), cykl płatności, kategoria i opcjonalna notatka
- Dodatkowa walidacja po stronie bazy (ograniczenia `CHECK`, unikalność e-maila, klucz obcy z kaskadowym usuwaniem)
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

## Struktura projektu

```
app/
├── main.py          # aplikacja FastAPI i podpięcie routerów
├── config.py        # ustawienia wczytywane z .env
├── database.py      # silnik, sesje, klasa bazowa, zależność get_db
├── dependencies.py  # zależności FastAPI (get_current_user)
├── models.py        # modele SQLAlchemy (tabele)
├── schemas.py       # modele Pydantic (dane wejściowe i odpowiedzi API)
├── security.py      # hashowanie haseł i tworzenie tokenów JWT
├── utils.py         # funkcje pomocnicze
└── routers/
    ├── auth.py          # logowanie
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
4. Utwórz plik konfiguracyjny i uzupełnij go własnymi wartościami (baza danych oraz klucz do podpisywania tokenów):
   ```bash
   copy .env.example .env         # Linux/macOS: cp .env.example .env
   ```
   Losowy klucz wygenerujesz poleceniem:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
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

| Zmienna                       | Opis                                   | Domyślnie   |
|-------------------------------|----------------------------------------|-------------|
| `DB_USER`                     | Użytkownik bazy                        | brak        |
| `DB_PASSWORD`                 | Hasło do bazy                          | brak        |
| `DB_NAME`                     | Nazwa bazy                             | brak        |
| `DB_HOST`                     | Adres bazy                             | `localhost` |
| `DB_PORT`                     | Port bazy na komputerze                | `5433`      |
| `SECRET_KEY`                  | Tajny klucz do podpisywania tokenów    | brak        |
| `ALGORITHM`                   | Algorytm podpisu tokenu                | `HS256`     |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Czas ważności tokenu w minutach        | [uzupełnij] |

Port `5433` jest zgodny z mapowaniem w `docker-compose.yml` (kontener nasłuchuje na 5432). Jeśli zmienisz go w pliku Compose, zmień też `DB_PORT`.

`SECRET_KEY` musi pozostać tajny. Jego wyciek pozwala wystawiać tokeny na dowolnego użytkownika, a jego zmiana unieważnia wszystkie wydane tokeny.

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
| GET    | `/subscriptions/{id}`      | Pobranie jednej subskrypcji       | tak   | 200, 401, 404, 422|
| PUT    | `/subscriptions/{id}`      | Aktualizacja subskrypcji          | tak   | 200, 401, 404, 422|
| DELETE | `/subscriptions/{id}`      | Usunięcie subskrypcji             | tak   | 204, 401, 404, 422|

Cudza subskrypcja daje odpowiedź 404, a nie 403, dzięki czemu API nie zdradza, że taki rekord istnieje.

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
  "next_payment_date": "2027-01-15",
  "category": "rozrywka",
  "notes": "Plan rodzinny"
}
```

Właściciel subskrypcji jest ustalany na podstawie tokenu, a nie danych z żądania. Dopuszczalne wartości: `cycle` to `miesięczny` lub `roczny`, a `category` to `rozrywka`, `zdrowie`, `oprogramowanie`, `zakupy` lub `edukacja`. Pole `notes` jest opcjonalne. Hasło użytkownika musi mieć co najmniej 8 znaków.

## Znane ograniczenia

- Rejestracja zwraca 409 dla istniejącego adresu e-mail, więc da się sprawdzić, czy konto istnieje. To świadomy kompromis między wygodą a prywatnością.
- Token dostępu wygasa po ustalonym czasie, ale nie ma jeszcze mechanizmu jego odwoływania ani odświeżania.
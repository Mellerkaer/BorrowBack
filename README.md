# BorrowBack

BorrowBack er en lokal Python-applikation, der holder styr på personlige udlån til venner,
familie og bekendte. Brugeren kan registrere genstande, se forsinkede udlån, markere ting som
returneret, redigere oplysninger og slette udlån.

## Problemet og formålet

Det er let at glemme, hvem der har lånt en genstand, hvornår den skal tilbage, og hvilke udlån
der er blevet forsinkede. BorrowBack samler disse oplysninger i én overskuelig lokal løsning.
Projektet er udviklet som en individuel eksamensapplikation og til én primær bruger.

## Funktioner

- En oversigt med aktive, returnerede og forsinkede udlån
- Registrering af nye udlån med validering
- Søgning i alle udlån
- Returnering med gemt returneringsdato
- Redigering og bekræftet sletning
- Forsinkede udlån vises først efter prioritet, forsinkelseslængde og værdi

## Teknologier

- Python 3.12
- Streamlit
- SQLite
- Dataclasses og type hints
- Pytest
- Ruff
- uv

## Projektstruktur

```text
BorrowBack/
├── borrowback/
│   ├── app.py
│   ├── database.py
│   ├── models.py
│   ├── services.py
│   ├── reminders.py
│   └── analytics.py
├── tests/
├── data/
├── README.md
└── pyproject.toml
```

## Installation

Installer uv, hvis det ikke allerede findes:

```bash
brew install uv
```

Klon projektet, og gå ind i mappen:

```bash
git clone https://github.com/Mellerkaer/BorrowBack.git
cd BorrowBack
uv sync
```

## Opstart

```bash
uv run streamlit run borrowback/app.py
```

Streamlit åbner normalt en lokal adresse i browseren, typisk `http://localhost:8501`.

## Brugervejledning

1. Vælg **Opret udlån**, udfyld oplysningerne, og tryk **Gem**.
2. Find udlånet under **Alle udlån**.
3. Åbn udlånet for at markere det returneret, redigere det eller slette det.

Ved sletning skal afkrydsningsfeltet aktiveres først. Sletning kan ikke fortrydes.

## Database

Databasen oprettes automatisk i `data/borrowback.db`. Tabellen `loans` indeholder udlånets
identitet, genstand, låntager, datoer, værdi, prioritet, noter, status og oprettelsestid.
Data ændres med parameteriserede SQL-forespørgsler og SQLite-transaktioner.

Filen er en permanent lokal database. Den bliver ikke slettet ved normal lukning af appen.
Tests bruger altid separate midlertidige databaser under systemets midlertidige mappe.

## BorrowBack Priority

Point beregnes af `priority_score` i `borrowback/reminders.py`:

- Lav prioritet: 10 point
- Normal prioritet: 20 point
- Høj prioritet: 40 point
- Forsinket udlån: 50 point plus op til 100 ekstra point for forsinkelsesdage
- Værdi: 1 point per hele 500 kr., maksimalt 30 point

Den samlede beregning er:

```text
prioritetspoint + forsinkelsespoint + værdipoint
```

Dashboardet bruger pointene til at sortere forsinkede udlån. Selve pointfordelingen vises ikke
i brugerfladen.

## Tests og kvalitet

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

## Begrænsninger

- Appen har én bruger og ingen login.
- Der sendes ikke e-mail eller push-notifikationer.
- Data gemmes kun lokalt på den maskine, hvor appen kører.
- Der er ikke synkronisering mellem flere enheder.

## Fremtidige forbedringer

- Beskedfunktioner og kalenderintegration
- Backup og eksport til CSV
- Flere brugere og brugerprofiler
- Søgning på datointerval
- Fotografier og kategorier for genstande

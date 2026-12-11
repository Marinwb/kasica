# Kasica - štednja i ciljevi

Veb aplikacija za praćenje ciljeva štednje: cilj, rok, uplate i povlačenja, preporučena mesečna štednja,
status cilja (na putu / kasni / ostvaren / istekao) i kalkulator štednje sa kamatom.

Autor: Vukasin Marin, MIT6/26 (Softversko inženjerstvo - TDD, 2026/27)

## Tehnologije
Python 3.12, Flask 3, SQLite (modul `sqlite3`), `unittest`.

## Pokretanje
```
pip install -r requirements.txt
python run.py            # http://127.0.0.1:5000
python -m unittest -v    # svi testovi
```

## Struktura
- `kasica/planning.py` - čista poslovna logika (rokovi, mesečna rata, napredak, status, kamata)
- `kasica/auth.py` - registracija i prijava (PBKDF2)
- `kasica/goals.py` - ciljevi, uplate, povlačenja, pregled
- `kasica/web.py` + `kasica/templates/` - Flask veb sloj
- `tests/` - automatizovani testovi (jedinični i integracioni)

Razvoj je tekao po TDD ciklusu Red - Green - Refactor; svaka faza je zaseban commit
(`RED:`, `GREEN:`, `REFACTOR:`).

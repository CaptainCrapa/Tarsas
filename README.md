Ebben a projektben a saját fantasy világom egyik városához készítek egy társasjátékot.

Itt ennek a társasjátéknak a szimulációja található.

## Helyi adatbázis

A projekt helyi SQLite adatbázist használ, amely a `db/tarsas.db` fájlban jön létre.

A Piacok tábla adatai az `Orgaan_piacok_javitott_tablazat.xlsx` fájl `Piacok` munkalapjáról kerülnek be.

### Import futtatása

`c:/Bito/repos/Tarsas/.venv/Scripts/python.exe db/import_piacok.py`

### CRUD műveletek

Listázás:

`c:/Bito/repos/Tarsas/.venv/Scripts/python.exe db/crud_piacok.py list --limit 10`

Lekérdezés ID alapján:

`c:/Bito/repos/Tarsas/.venv/Scripts/python.exe db/crud_piacok.py get B01`

Létrehozás:

`c:/Bito/repos/Tarsas/.venv/Scripts/python.exe db/crud_piacok.py create --data "{\"id\":\"X01\",\"piac_neve\":\"Teszt piac\"}"`

Frissítés:

`c:/Bito/repos/Tarsas/.venv/Scripts/python.exe db/crud_piacok.py update X01 --data "{\"piac_neve\":\"Teszt piac frissítve\"}"`

Törlés:

`c:/Bito/repos/Tarsas/.venv/Scripts/python.exe db/crud_piacok.py delete X01`

import sqlite3
from pathlib import Path

###
#__file__ identifies the current Python file (database.py).
#resolve() gives its absolute path.
#parent gives the directory containing database.py.
####
db_folder = Path(__file__).resolve().parent / 'instance'

def get_db_connection():
    db_folder.mkdir(parents=True, exist_ok=True)

    db_file = db_folder / "employees.db"

    connection = sqlite3.connect(db_file)
    connection.row_factory = sqlite3.Row
    print("Database location:", db_file.resolve())
    return connection


def get_cursor(connection):
    return connection.cursor()

def init_db():
    connection = get_db_connection()

    schema_path = Path(__file__).resolve().parent / 'schema.sql'

    try:
        print("Schema location:", schema_path)
        print("Schema exists:", schema_path.exists())

        with open(schema_path, 'r') as file:
            content = file.read()
            print("Schema content:", repr(content))

        print("Executing schema...")
        connection.executescript(content)

        cursor = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )

        print("Tables created:", [row['name'] for row in cursor.fetchall()])

    finally:
        connection.close()
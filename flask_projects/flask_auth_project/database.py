
from pathlib import Path
import sqlite3


# ==================================================
# 1. DATABASE PATH CONFIGURATION
# ==================================================

# Get the absolute path of the directory containing database.py
BASE_DIR = Path(__file__).resolve().parent

# Define the directory where the database will be stored
INSTANCE_DIR = BASE_DIR / "instance"

# Define the SQLite database file path
DB_PATH = INSTANCE_DIR / "users.db"

# Create instance directory if it doesn't exist
# parents=True: creates missing parent directories
# exist_ok=True: doesn't raise an error if directory already exists
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. DATABASE CONNECTION
# ==================================================

def get_db_connection():

    try:
        # Establish connection to SQLite database
        # If users.db doesn't exist, SQLite creates it automatically
        connection = sqlite3.connect(DB_PATH)

        # Configure rows to support column-name-based access
        # Example: row["username"] instead of row[1]
        connection.row_factory = sqlite3.Row

        # Return the connection object
        return connection

    except sqlite3.Error as e:
        # Handle database connection errors
        print(f"Database connection error: {e}")
        return None


# ==================================================
# 3. DATABASE INITIALIZATION
# ==================================================

def init_db():

    # Establish database connection
    connection = get_db_connection()

    # Stop initialization if connection fails
    if connection is None:
        raise RuntimeError("Unable to establish database connection")

    try:

        # Read SQL statements from schema.sql
        with open(BASE_DIR / "schema.sql", "r", encoding="utf-8") as file:
            schema = file.read()

        # Execute all SQL statements from schema.sql
        connection.executescript(schema)

        # Commit database changes
        connection.commit()

        print("Database initialized successfully")

    except (sqlite3.Error, OSError) as e:

        # Raise an application-level error while preserving original error
        raise RuntimeError(
            f"Database initialization failed: {e}"
        ) from e

    finally:

        # Always close the database connection
        # This executes even if an exception occurs
        connection.close()


# ==================================================
# 4. DATABASE INITIALIZATION TEST
# ==================================================

if __name__ == "__main__":

    # Initialize database and create tables
    init_db()

    # Establish connection for verification
    connection = get_db_connection()

    if connection is None:
        raise RuntimeError("Unable to connect for database verification")

    try:

        cursor = connection.cursor()

        # SQLite maintains database metadata in sqlite_master
        # Retrieve all tables present in the database
        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """)

        tables = cursor.fetchall()

        print("\nTables available in database:")

        for table in tables:
            print(table["name"])

    finally:

        # Close verification connection
        connection.close()

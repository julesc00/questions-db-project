# Database Creation Guide for QuestionsDB

## Overview
This project includes automatic database creation functionality for the `questionsdb` PostgreSQL database.

## Files Created

### 1. `database.py`
Contains the main database configuration and SQLAlchemy setup with:
- `create_database()` function - automatically creates the database if it doesn't exist
- SQLAlchemy engine and session configuration
- `get_db()` dependency for FastAPI

### 2. `create_db.py`
Standalone script to create the database manually with detailed feedback.

## Prerequisites

1. **PostgreSQL installed and running**
   ```bash
   # Check if PostgreSQL is running
   sudo systemctl status postgresql
   
   # Start PostgreSQL if not running
   sudo systemctl start postgresql
   ```

2. **Update credentials** in `database.py` and `create_db.py`:
   ```python
   DB_USER = "postgres"
   DB_PASSWORD = "your_password_here"  # Change this!
   DB_HOST = "localhost"
   DB_PORT = "5432"
   DB_NAME = "questionsdb"
   ```

## Usage

### Method 1: Automatic Creation (Recommended)
The database will be created automatically when you import from `database.py`:

```python
from database import engine, SessionLocal, get_db, Base
# Database 'questionsdb' is created automatically on import
```

### Method 2: Manual Creation Using Script
Run the standalone creation script:

```bash
python create_db.py
```

This will:
- Check if the database exists
- Create it if it doesn't exist
- Verify the connection
- Provide detailed feedback

### Method 3: Using pgAdmin4 (GUI)
1. Open pgAdmin4
2. Connect to your PostgreSQL server
3. Right-click on "Databases"
4. Select "Create" → "Database..."
5. Enter `questionsdb` as the database name
6. Click "Save"

## How the `create_database()` Function Works

```python
def create_database():
    """
    Creates the questionsdb database if it doesn't exist.
    Connects to the default 'postgres' database first to create the new database.
    """
    # 1. Connect to default 'postgres' database
    conn = psycopg2.connect(
        dbname="postgres",
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    
    # 2. Set isolation level for DDL operations
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    
    # 3. Check if database exists
    cursor.execute(
        "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
        (DB_NAME,)
    )
    exists = cursor.fetchone()
    
    # 4. Create database if it doesn't exist
    if not exists:
        cursor.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"Database '{DB_NAME}' created successfully!")
    else:
        print(f"Database '{DB_NAME}' already exists.")
```

## Verifying Database Creation

### Using psql (Command Line)
```bash
# List all databases
psql -U postgres -l

# Connect to questionsdb
psql -U postgres -d questionsdb

# Inside psql, list tables (after creating models)
\dt
```

### Using pgAdmin4
1. Refresh the "Databases" node
2. Expand to see "questionsdb"
3. Right-click → "Query Tool" to test queries

### Using Python
```python
import psycopg2

conn = psycopg2.connect(
    dbname="questionsdb",
    user="postgres",
    password="your_password",
    host="localhost",
    port="5432"
)
print("Connected successfully!")
conn.close()
```

## Troubleshooting

### Error: "could not connect to server"
- PostgreSQL is not running
- Solution: `sudo systemctl start postgresql`

### Error: "FATAL: password authentication failed"
- Wrong username or password
- Solution: Update `DB_USER` and `DB_PASSWORD` in the code

### Error: "FATAL: database 'postgres' does not exist"
- PostgreSQL installation issue
- Solution: Reinstall PostgreSQL or create the default database

### Error: "permission denied to create database"
- User lacks CREATE DATABASE privilege
- Solution: Grant privilege or use a superuser account
  ```sql
  ALTER USER your_user CREATEDB;
  ```

## Next Steps

After creating the database:

1. **Define your models** in `models.py`
2. **Create tables** using SQLAlchemy:
   ```python
   from database import engine, Base
   from models import Question, Choice  # Your models
   
   # Create all tables
   Base.metadata.create_all(bind=engine)
   ```

3. **Run your FastAPI application**:
   ```bash
   uvicorn main:app --reload
   ```

## Example Integration in FastAPI

```python
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import get_db, engine, Base
from models import Question

app = FastAPI()

# Create tables on startup
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

# Use database in endpoints
@app.get("/questions")
def get_questions(db: Session = Depends(get_db)):
    questions = db.query(Question).all()
    return questions
```

## Security Notes

- **Never commit passwords** to version control
- Use environment variables for sensitive data:
  ```python
  import os
  DB_PASSWORD = os.getenv("DB_PASSWORD", "default_password")
  ```
- Consider using `.env` files with `python-dotenv`
- Change default passwords in production

## Additional Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [FastAPI Database Tutorial](https://fastapi.tiangolo.com/tutorial/sql-databases/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)


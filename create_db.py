#!/usr/bin/env python3
"""
Standalone script to create the questionsdb database.
Run this before starting your FastAPI application.

Usage:
    python create_db.py
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Database configuration
DB_USER = "postgres"
DB_PASSWORD = "*West"  # Change this to your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "questionsdb"


def create_database():
    """
    Creates the questionsdb database if it doesn't exist.
    Connects to the default 'postgres' database first to create the new database.
    """
    try:
        print(f"Attempting to create database '{DB_NAME}'...")

        # Connect to the default 'postgres' database to create our database
        conn = psycopg2.connect(
            dbname="postgres",
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()

        # Check if database exists
        cursor.execute(
            "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
            (DB_NAME,)
        )
        exists = cursor.fetchone()

        if not exists:
            # Create the database
            cursor.execute(f"CREATE DATABASE {DB_NAME}")
            print(f"✓ Database '{DB_NAME}' created successfully!")
        else:
            print(f"✓ Database '{DB_NAME}' already exists.")

        cursor.close()
        conn.close()

        # Verify connection to the new database
        print(f"\nVerifying connection to '{DB_NAME}'...")
        test_conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )
        test_conn.close()
        print(f"✓ Successfully connected to '{DB_NAME}'!")

        return True

    except psycopg2.OperationalError as e:
        print(f"✗ Connection Error: {e}")
        print("\nPlease check:")
        print("  1. PostgreSQL is running")
        print("  2. Username and password are correct")
        print("  3. Host and port are correct")
        return False

    except psycopg2.Error as e:
        print(f"✗ Database Error: {e}")
        return False

    except Exception as e:
        print(f"✗ Unexpected Error: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("PostgreSQL Database Creation Script")
    print("=" * 50)
    print(f"\nConfiguration:")
    print(f"  Database: {DB_NAME}")
    print(f"  User: {DB_USER}")
    print(f"  Host: {DB_HOST}")
    print(f"  Port: {DB_PORT}")
    print("\n" + "=" * 50 + "\n")

    success = create_database()

    print("\n" + "=" * 50)
    if success:
        print("Database setup completed successfully!")
        print("\nNext steps:")
        print("  1. Update database.py with your PostgreSQL password")
        print("  2. Create your models in models.py")
        print("  3. Run your FastAPI application")
    else:
        print("Database setup failed!")
        print("Please fix the errors above and try again.")
    print("=" * 50)


import sqlalchemy
from sqlalchemy import create_engine, text

def check_and_create_db():
    base_url = "postgresql+psycopg2://postgres:postgres@localhost:5432/"
    db_name = "wiki_quiz"
    
    engine = create_engine(base_url, isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        res = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname='{db_name}'"))
        exists = res.fetchone()
        if not exists:
            print(f"Database {db_name} does not exist. Creating...")
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            print(f"Database {db_name} created successfully.")
        else:
            print(f"Database {db_name} already exists.")

if __name__ == "__main__":
    check_and_create_db()

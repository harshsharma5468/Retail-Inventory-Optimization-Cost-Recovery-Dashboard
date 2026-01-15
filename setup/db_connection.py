import mysql.connector
from sqlalchemy import create_engine
import os
from urllib.parse import quote_plus

def get_db_connection():
    """
    Creates and returns a MySQL connection using environment variables for credentials.
    """
    try:
        # Use environment variables for security
        host = os.getenv('MYSQL_HOST', 'localhost')
        port = os.getenv('MYSQL_PORT', 3311)
        user = os.getenv('MYSQL_USER', 'root')
        password = os.getenv('MYSQL_PASSWORD', '12345678')
        database = os.getenv('MYSQL_DATABASE', 'retail_inventory')

        # Construct connection string for SQLAlchemy
        connection_string = f"mysql+pymysql://{user}:{quote_plus(password)}@{host}:{port}/{database}"
        engine = create_engine(connection_string)
        
        # Test connection
        conn = engine.connect()
        print("Database connection established successfully.")
        return engine, conn
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        raise

if __name__ == "__main__":
    engine, conn = get_db_connection()
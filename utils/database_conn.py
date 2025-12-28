from sqlalchemy import Column, Row, String, Integer, DateTime , ForeignKey , Text , Enum, Boolean , create_engine
from sqlalchemy.orm import relationship,declarative_base , sessionmaker

from sqlalchemy.sql import func
import enum
import os 
import psycopg2
from dotenv import load_dotenv
load_dotenv()




def make_database_session():
    connection_string = os.getenv("NEON_DATABASE_URL")
    if not connection_string:
        raise ValueError("NEON_DATABASE_URL environment variable is not set.")
    
    engine = create_engine(connection_string, echo=True)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    return session


def connect_to_database():
    connection_string = os.getenv("NEON_DATABASE_URL")

    #validatte the connection string
    if not connection_string:
        raise ValueError("NEON_DATABASE_URL environment variable is not set.")
    # Create a connection to the database
    try:
        conn = psycopg2.connect(connection_string)
        print("Connection to the database established successfully.")
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        conn.close()    

    cursor = conn.cursor()
    cursor.execute("""SELECT table_name FROM information_schema.tables
        WHERE table_schema = 'public'""")
    for table in cursor.fetchall():
        print(table)
    return conn

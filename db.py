import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection(dictionary=False):

#Retorna uma conexão com o BD
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "1234"),
            database=os.getenv("DB_NAME", "chat")
        )
        return conn
    except mysql.connector.Error as err:
        print(f"Erro de conexão cm o banco ed dados: {err}")
        return None

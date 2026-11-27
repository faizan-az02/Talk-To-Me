
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def get_phone_number(query_name):
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432")
    )

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT
                    id,
                    name,
                    phone_number,
                    similarity(LOWER(name), LOWER(%s)) AS score
                FROM contacts
                WHERE similarity(LOWER(name), LOWER(%s)) >= 0.25
                ORDER BY score DESC
                LIMIT 1;
            """, (query_name, query_name))

            result = cursor.fetchone()

            print(f"Query: {query_name}, Result: {result}")

            if result:
                return {
                    result[2]
                }

            return None

    finally:
        conn.close()

import psycopg2
from psycopg2 import sql

def create_tables():
    """Создает таблицы authors и reviews в PostgreSQL"""
    conn = None
    try:
        conn = psycopg2.connect(
            host="127.0.0.1",
            database="reviews_db",
            user="postgres",
            password="123"
        )
        cursor = conn.cursor()
        
        # Удаляем старые таблицы (если есть)
        cursor.execute("DROP TABLE IF EXISTS reviews CASCADE;")
        cursor.execute("DROP TABLE IF EXISTS authors CASCADE;")
        
        # Таблица авторов
        cursor.execute("""
        CREATE TABLE authors (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        
        # Таблица отзывов
        cursor.execute("""
        CREATE TABLE reviews (
            id SERIAL PRIMARY KEY,
            author_id INTEGER REFERENCES authors(id) ON DELETE CASCADE,
            title VARCHAR(500) NOT NULL,
            text TEXT NOT NULL,
            rating INTEGER CHECK (rating >= 1 AND rating <= 5),
            date VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        
        # Индексы для быстрого поиска
        cursor.execute("CREATE INDEX idx_reviews_author_id ON reviews(author_id);")
        cursor.execute("CREATE INDEX idx_reviews_rating ON reviews(rating);")
        
        conn.commit()
        print("Таблицы authors и reviews успешно созданы!")
        
    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    create_tables()
import psycopg2
import pandas as pd
from psycopg2 import sql

def load_reviews_to_db():
    """Загружает отзывы из CSV в PostgreSQL с проверкой дублей"""
    conn = None
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="reviews_db",
            user="postgres",
            password="123"
        )
        cursor = conn.cursor()
        
        # Читаем CSV
        df = pd.read_csv('reviews.csv', encoding='utf-8-sig')
        print(f"📖 Найдено {len(df)} отзывов для загрузки")
        
        added = 0
        skipped = 0
        
        for _, row in df.iterrows():
            try:
                # Проверяем наличие автора
                cursor.execute("SELECT id FROM authors WHERE name = %s", (row['author'],))
                author = cursor.fetchone()
                
                if author:
                    author_id = author[0]
                else:
                    # Добавляем нового автора
                    cursor.execute(
                        "INSERT INTO authors (name) VALUES (%s) RETURNING id",
                        (row['author'],)
                    )
                    author_id = cursor.fetchone()[0]
                    print(f"  ➕ Добавлен новый автор: {row['author']}")
                
                # Проверяем, есть ли уже такой отзыв
                cursor.execute("""
                    SELECT id FROM reviews 
                    WHERE author_id = %s AND title = %s AND text = %s
                """, (author_id, row['title'], row['text']))
                
                if cursor.fetchone():
                    skipped += 1
                    continue
                
                # Добавляем отзыв
                cursor.execute("""
                    INSERT INTO reviews (author_id, title, text, rating, date)
                    VALUES (%s, %s, %s, %s, %s)
                """, (author_id, row['title'], row['text'], row['rating'], row['date']))
                added += 1
                
            except Exception as e:
                print(f"Ошибка при загрузке отзыва от {row['author']}: {e}")
                continue
        
        conn.commit()
        print(f"Загружено {added} новых отзывов, пропущено {skipped} дублей")
        
    except Exception as e:
        print(f"Ошибка подключения к БД: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    load_reviews_to_db()
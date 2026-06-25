from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import os

def parse_otzovik():
    """Парсит отзывы с otzovik.com и сохраняет в CSV"""
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    
    url = 'https://otzovik.com/reviews/vgues_vladivostokskiy_gosudarstvenniy_universitet_ekonomiki_i_servisa/'
    driver.get(url)
    
    print("⏳ Открыт браузер. У вас 20 секунд, чтобы ввести капчу...")
    time.sleep(20)
    
    reviews = []
    items = driver.find_elements(By.CLASS_NAME, 'item')
    
    for item in items:
        try:
            reviews.append({
                'author': item.find_element(By.CLASS_NAME, 'user-login').text,
                'title': item.find_element(By.CLASS_NAME, 'review-title').text,
                'text': item.find_element(By.CLASS_NAME, 'review-teaser').text,
                'rating': item.find_element(By.CLASS_NAME, 'rating-score').find_element(By.TAG_NAME, 'span').text,
                'date': item.find_element(By.CLASS_NAME, 'review-postdate').text
            })
        except Exception as e:
            print(f"Ошибка при парсинге отзыва: {e}")
    
    driver.quit()
    
    df = pd.DataFrame(reviews)
    
    # Проверяем, есть ли уже файл с отзывами
    if os.path.exists('reviews.csv'):
        old_df = pd.read_csv('reviews.csv')
        # Объединяем и удаляем дубли
        df = pd.concat([old_df, df]).drop_duplicates(subset=['author', 'title'], keep='last')
    
    df.to_csv('reviews.csv', index=False, encoding='utf-8-sig')
    print(f"Сохранено {len(df)} отзывов в reviews.csv")
    return df

if __name__ == "__main__":
    parse_otzovik()
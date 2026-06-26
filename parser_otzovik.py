from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import os

def parse_otzovik():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    
    base_url = 'https://otzovik.com/reviews/vgues_vladivostokskiy_gosudarstvenniy_universitet_ekonomiki_i_servisa/'
    all_reviews = []
    page = 1
    
    print("Открыт браузер. У вас 20 секунд, чтобы ввести капчу...")
    driver.get(base_url)
    time.sleep(20)
    
    while True:
        url = f"{base_url}?page={page}" if page > 1 else base_url
        driver.get(url)
        time.sleep(3)
        
        items = driver.find_elements(By.CLASS_NAME, 'item')
        if not items:
            break
        
        for item in items:
            try:
                all_reviews.append({
                    'author': item.find_element(By.CLASS_NAME, 'user-login').text,
                    'title': item.find_element(By.CLASS_NAME, 'review-title').text,
                    'text': item.find_element(By.CLASS_NAME, 'review-teaser').text,
                    'rating': item.find_element(By.CLASS_NAME, 'rating-score').find_element(By.TAG_NAME, 'span').text,
                    'date': item.find_element(By.CLASS_NAME, 'review-postdate').text
                })
            except Exception as e:
                print(f"Ошибка при парсинге отзыва: {e}")
        
        try:
            driver.find_element(By.XPATH, "//a[text()='›']")
            page += 1
        except:
            break
    
    driver.quit()
    
    new_df = pd.DataFrame(all_reviews)
    
    if os.path.exists('reviews.csv'):
        old_df = pd.read_csv('reviews.csv')
        
        # Находим новые отзывы (которых нет в старом файле)
        new_reviews = new_df[~new_df.apply(lambda x: ((old_df['author'] == x['author']) & 
                                                       (old_df['title'] == x['title'])).any(), axis=1)]
        
        if not new_reviews.empty:
            # Сортируем новые отзывы по дате и берем последние 10
            new_reviews_sorted = new_reviews.sort_values('date', ascending=False)
            new_reviews_last_10 = new_reviews_sorted.head(10)
            
            df = pd.concat([old_df, new_reviews_last_10]).drop_duplicates(subset=['author', 'title'], keep='last')
            df.to_csv('reviews.csv', index=False, encoding='utf-8-sig')
            print(f"Добавлено {len(new_reviews_last_10)} новых отзывов. Всего в файле: {len(df)}")
        else:
            print("Новых отзывов не найдено")
            df = old_df
    else:
        # Первый запуск: сохраняем все отзывы
        df = new_df
        df.to_csv('reviews.csv', index=False, encoding='utf-8-sig')
        print(f"Создан новый файл с {len(df)} отзывами")
    
    return df

if __name__ == "__main__":
    parse_otzovik()
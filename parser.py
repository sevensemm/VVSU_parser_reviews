from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get('https://otzovik.com/reviews/vgues_vladivostokskiy_gosudarstvenniy_universitet_ekonomiki_i_servisa/')
time.sleep(20)  # Вводим капчу

reviews = []
items = driver.find_elements(By.CLASS_NAME, 'item')

for item in items:
    try:
        reviews.append({
            'author': item.find_element(By.CLASS_NAME, 'user-login').text,
            'title': item.find_element(By.CLASS_NAME, 'review-title').text,
            'text': item.find_element(By.CLASS_NAME, 'review-teaser').text,  # Краткий текст
            'rating': item.find_element(By.CLASS_NAME, 'rating-score').find_element(By.TAG_NAME, 'span').text,
            'date': item.find_element(By.CLASS_NAME, 'review-postdate').text
        })
    except Exception as e:
        print(f"Ошибка: {e}")

driver.quit()
df = pd.DataFrame(reviews)
df.to_csv('reviews.csv', index=False, encoding='utf-8-sig')
print(f"Сохранено {len(df)} отзывов (краткий текст)")
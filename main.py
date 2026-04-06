import feedparser
import urllib.request
import ssl
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from deep_translator import GoogleTranslator

# Отключаем проверку SSL
ssl._create_default_https_context = ssl._create_unverified_context

# 1. Данные для обучения (можно расширять)
train_data = [
    ("government election president law policy parliament congress minister", "politics"),
    ("football match goal team win championship olympic uefa fifa basketball", "sports"),
    ("stock market economy finance trade inflation bank crypto bitcoin fed", "economy"),
    ("smartphone AI technology innovation software robot startup apple google", "technology"),
    ("movie film director cinema actor premiere netflix oscar music rock", "entertainment"),
    ("health covid disease hospital medical vaccine doctor pharmacy", "health"),
    ("space NASA rocket satellite astronomy mars moon galaxy spacex", "space")
]
train_texts, train_labels = zip(*train_data)
vectorizer = TfidfVectorizer(stop_words='english')
X_train = vectorizer.fit_transform(train_texts)
model = MultinomialNB()
model.fit(X_train, train_labels)

translator = GoogleTranslator(source='auto', target='ru')

def fetch_and_classify_news():
    rss_feeds = [
        "http://feeds.bbci.co.uk/news/rss.xml",
        "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
        "https://habr.com/ru/rss/all/all/",
        "https://www.theverge.com/rss/index.xml"
    ]
    
    raw_articles = []
    headers = {'User-Agent': 'Mozilla/5.0'}

    for url in rss_feeds:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as response:
                feed = feedparser.parse(response.read())
                raw_articles.extend(feed.entries[:5]) # Берем по 5 свежих новостей
        except Exception as e:
            print(f"Ошибка при чтении {url}: {e}")

    results = []
    for art in raw_articles:
        original_title = art.get("title", "Без заголовка")
        summary = art.get("summary", art.get("description", ""))
        link = art.get("link", "#")

        # Классификация (на английском тексте)
        text_for_ml = (original_title + " " + summary).lower()
        X_vec = vectorizer.transform([text_for_ml])
        category = model.predict(X_vec)[0]

        # Перевод заголовка на русский
        try:
            # Небольшая задержка, чтобы не забанили за частые запросы
            time.sleep(0.1)
            translated_title = translator.translate(original_title)
        except:
            translated_title = original_title

        results.append({
            "title": translated_title,
            "category": category,
            "link": link,
            "description": (summary[:150].strip() + "...") if summary else "Описание отсутствует"
        })
    
    return results
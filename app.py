from flask import Flask, render_template, request
from main import fetch_and_classify_news

app = Flask(__name__)

@app.route("/")
def index():
    query = request.args.get("q", "").strip().lower()
    
    # Получаем новости
    all_news = fetch_and_classify_news()
    
    if query:
        # Поиск по заголовку или категории
        all_news = [
            n for n in all_news 
            if query in n["title"].lower() or query in n["category"].lower()
        ]
    
    return render_template("index.html", news=all_news, query=query)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
from flask import Flask,render_template,request
import requests
import mysql.connector
from transformers import pipeline
from datetime import datetime
from newsapi import NewsApiClient

app = Flask(__name__)

summarizer = pipeline("summarization",model="sshleifer/distilbart-cnn-12-6")

# NewsAPI key
newsapi_key = "309b4bcb6dd343b7a157f1c3a125e86d"

newsapi = NewsApiClient(api_key='309b4bcb6dd343b7a157f1c3a125e86d')

# mysql connection
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Aditi@180330",
        database="news_summarizer"
    )
    cursor = conn.cursor()
    print("mysql connected")
except mysql.connector.Error as err:
    conn = None
    cursor = None
    print(f"❌ Error connecting to MySQL: {err}")

@app.route("/")
def home():
    try:

        top_headlines = newsapi.get_everything(q='India', language='en',sort_by='publishedAt', page_size=10)
        articles = top_headlines.get('articles',[])
    except Exception as e:

        articles = []
        print(f" Failed to fetch news: {e}")
    

    return render_template('index.html', articles=articles)



@app.route('/summarize',methods=['get','post'])
def summarize():
    text = request.form['news_text']
    if not text.strip():
        return render_template("result.html",summary="please enter valid text")
    
    result = summarizer(text, max_length=130, min_length=30, do_sample=False)
    summary = result[0]['summary_text']

    current_time = datetime.now()

    cursor.execute("INSERT INTO SUMMARIES (article, summary, timestamp) VALUES (%s, %s, %s)", (text, summary, current_time))
    conn.commit()

    return render_template("result.html", summary=summary)



@app.route('/news')
def fetch_news():
    try:
        newsapi = NewsApiClient(api_key="309b4bcb6dd343b7a157f1c3a125e86d")
        results = newsapi.get_everything(q='India', language='en', sort_by='publishedAt', page_size=10)
        articles = results.get("articles", [])
        return render_template("news.html", articles=articles)
    except Exception as e:
        print(f" Error fetching news: {e}")
        return render_template("news.html", articles=[])


@app.route('/summarize_article', methods=['POST'])
def summarize_article():
    text = request.form['full_text']
    result = summarizer(text, max_length=130, min_length=30, do_sample=False)
    summary = result[0]['summary_text']
    
    # Current datetime
    current_time = datetime.now()

    cursor.execute("INSERT INTO SUMMARIES (article, summary, timestamp) VALUES (%s, %s, %s)", (text, summary, current_time))
    conn.commit()

    return render_template("result.html", summary=summary)

@app.route('/history')
def history():
    cursor.execute("SELECT article, summary, timestamp FROM summaries ORDER BY timestamp DESC LIMIT 10")
    data = cursor.fetchall()
    return render_template("history.html", summaries=data)


if __name__ == "__main__":
    app.run(debug=True)

# app.py

from flask import Flask, request, jsonify
from flask_cors import CORS
from newspaper import Article
import rules

app = Flask(__name__)
CORS(app)

def scrape_article(url):
    try:
        article = Article(url)
        article.download()
        article.parse()

        return article.text, article.publish_date
    except Exception as e:
        return None, str(e)

@app.route("/verify", methods=["POST"])
def verify():
    data = request.json or {}
    content = data.get("content")
    url = data.get("url")

    publish_date = None

    if url and not content:
        content, publish_date = scrape_article(url)
        if not content:
            return jsonify({
                "error": "Failed to scrape article"
            }), 400

    if not content:
        return jsonify({
            "error": "No content available for verification"
        }), 400

    score, reasons, summary = rules.evaluate_credibility(
        content=content,
        url=url,
        article_date=publish_date
    )

    return jsonify({
        "score": score,
        "reasons": reasons,
        "summary": summary
    })

@app.route("/")
def home():
    return "Fake News Verification API with Scraper Running"

if __name__ == "__main__":
    app.run(debug=True, port=5001)

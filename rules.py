import re
from datetime import datetime
from urllib.parse import urlparse

# -------------------------
# 1. Source credibility scores
# -------------------------
SOURCE_SCORES = {
    # ---------------------
    # Highly credible international sources
    # ---------------------
    "bbc.com": 9,
    "cnn.com": 8,
    "reuters.com": 9,
    "theguardian.com": 8,
    "nytimes.com": 9,
    "washingtonpost.com": 8,
    "aljazeera.com": 8,
    "apnews.com": 9,

    # ---------------------
    # North Indian credible sources
    # ---------------------
    "timesofindia.indiatimes.com": 9,
    "hindustantimes.com": 9,
    "thehindu.com": 9,
    "indianexpress.com": 8,
    "livemint.com": 8,
    "ndtv.com": 8,

    # ---------------------
    # South Indian credible sources
    # ---------------------
    "thehindu.com/tamil": 8,
    "eenadu.net": 8,
    "sakshi.com": 8,
    "manoramaonline.com": 8,
    "dinamalar.com": 7,
    "deccanherald.com": 8,

    # ---------------------
    # Moderate credibility / opinionated sources
    # ---------------------
    "huffpost.com": 6,
    "buzzfeednews.com": 6,
    "cnbc.com": 7,
    "foxnews.com": 6,
    "scroll.in": 7,
    "firstpost.com": 7,
    "news18.com": 7,

    # ---------------------
    # Low credibility / known fake-news sites
    # ---------------------
    "fake-news-site.xyz": 2,
    "unknownsource.com": 3,
    "infowars.com": 2,
    "beforeitsnews.com": 2,
    "worldnewsdailyreport.com": 1,
    "dailybuzzlive.com": 2,
    "opindia.com": 3,
    "indiaaheadnews.com": 2,
    "beyondheadlines.in": 2
}


# Simulated historical reliability store
SOURCE_HISTORY = {}

# -------------------------
# LANGUAGE & EMOTION
# -------------------------
SENSATIONAL_WORDS = [
    "shocking", "unbelievable", "breaking", "miracle",
    "you won't believe", "must see", "scandal",
    "exclusive", "exposed"
]

# -------------------------
# HELPERS
# -------------------------
def extract_domain(url):
    try:
        return urlparse(url).netloc.replace("www.", "")
    except:
        return None

# -------------------------
# CHECK FUNCTIONS
# -------------------------
def source_check(url):
    if not url:
        return 0.3, "No source URL provided"

    domain = extract_domain(url)
    score = SOURCE_SCORES.get(domain, 3) / 10

    if domain not in SOURCE_SCORES:
        return score, "Unknown or unverified source"

    return score, None


def language_check(text):
    hits = 0
    for word in SENSATIONAL_WORDS:
        hits += len(re.findall(rf"\b{re.escape(word)}\b", text, re.IGNORECASE))

    density = hits / max(len(text.split()), 1)

    if density > 0.02:
        return 0.4, "Sensational or clickbait language detected"

    return 1.0, None


def emotion_index(text):
    exclamations = text.count("!")
    caps_words = sum(1 for w in text.split() if w.isupper())

    score = (exclamations + caps_words) / max(len(text.split()), 1)

    if score > 0.05:
        return 0.5, "High emotional manipulation detected"

    return 1.0, None


def time_check(article_date):
    if article_date and article_date > datetime.now():
        return 0.5, "Article date is in the future"
    return 1.0, None


def metadata_check(url):
    if not url:
        return 0.7, "No URL metadata available"

    if not url.startswith("https"):
        return 0.6, "Non-secure (HTTP) source"

    return 1.0, None


def historical_behavior(url):
    if not url:
        return 1.0, None

    domain = extract_domain(url)
    history = SOURCE_HISTORY.get(domain, [])

    if history.count("low") >= 3:
        return 0.6, "Source has history of unreliable reporting"

    return 1.0, None

# -------------------------
# SUMMARIZATION
# -------------------------
def summarize_content(content, count=3):
    sentences = [s.strip() for s in re.split(r"[.!?]", content) if s.strip()]
    summary = ". ".join(sentences[:count])
    return summary + "." if summary else ""

# -------------------------
# FINAL EVALUATION
# -------------------------
def evaluate_credibility(content, url=None, article_date=None):
    reasons = []

    weights = {
        "source": 0.30,
        "language": 0.20,
        "emotion": 0.15,
        "time": 0.10,
        "metadata": 0.15,
        "history": 0.10
    }

    checks = [
        source_check(url),
        language_check(content),
        emotion_index(content),
        time_check(article_date),
        metadata_check(url),
        historical_behavior(url)
    ]

    total = 0
    for (score, reason), weight in zip(checks, weights.values()):
        total += score * weight
        if reason:
            reasons.append(reason)

    final_score = round(total * 10, 1)

    if url:
        domain = extract_domain(url)
        SOURCE_HISTORY.setdefault(domain, []).append(
            "low" if final_score < 5 else "high"
        )

    summary = summarize_content(content)

    return final_score, reasons, summary
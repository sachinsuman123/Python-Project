import requests
import json
from datetime import datetime


API_KEY = "87aa086a95a6780d173e315b321ebf73"  
BASE_URL = "https://gnews.io/api/v4/search"

DEFAULT_LANG = "en"
DEFAULT_COUNTRY = "us"
DEFAULT_MAX_RESULTS = 10


class Article:
    def __init__(self, title, description, url, source_name, published_at):
        self.title = title
        self.description = description
        self.url = url
        self.source_name = source_name
        self.published_at = published_at

    def to_text_block(self, index=None):
        """Return a formatted text block for saving/printing."""
        lines = []
        if index is not None:
            lines.append(f"Article {index}: {self.title}")
        else:
            lines.append(self.title)

        lines.append(f"Source      : {self.source_name}")
        lines.append(f"Published at: {self.published_at}")
        lines.append("")

        if self.description:
            lines.append("Summary:")
            lines.append(self.description)
            lines.append("")

        lines.append(f"Read more   : {self.url}")
        return "\n".join(lines)


def fetch_top_headlines(
    lang=DEFAULT_LANG,
    country=DEFAULT_COUNTRY,
    max_results=DEFAULT_MAX_RESULTS,
):

    params = {
    "q": "latest",     
    "lang": lang,
    "max": max_results,
    "apikey": API_KEY,
}


    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()

    data = json.loads(response.text)
    articles_data = data.get("articles", [])
    articles = []

    for item in articles_data:
        title = item.get("title", "").strip()
        description = item.get("description", "").strip()
        url = item.get("url", "").strip()
        published_at = item.get("publishedAt", "").strip()

        source = item.get("source", {}) or {}
        source_name = source.get("name", "").strip()

        article = Article(
            title=title,
            description=description,
            url=url,
            source_name=source_name,
            published_at=published_at,
        )
        articles.append(article)

    return articles


def save_articles_to_file(articles, filename=None):
    if filename is None:
        today_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"daily_news_{today_str}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        header_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"Daily News Report - {header_time}\n")
        f.write("=" * 70 + "\n\n")

        for index, article in enumerate(articles, start=1):
            f.write(article.to_text_block(index=index))
            f.write("\n" + "-" * 70 + "\n\n")

    return filename


def main():
    print("=" * 60)
    print("📰 DAILY NEWS READER 📰".center(60))
    print("=" * 60)

    try:
        articles = fetch_top_headlines()
    except RuntimeError as e:
        print("Configuration error:", e)
        return
    except requests.exceptions.HTTPError as e:
        print("HTTP error while fetching news:", e)
        return
    except requests.exceptions.RequestException as e:
        print("Network error while fetching news:", e)
        return

    if not articles:
        print("No articles were returned by the API.")
        return

    output_file = save_articles_to_file(articles)
    print(f"\nSaved {len(articles)} articles to: {output_file}\n")

    print("Top headlines:")
    for i, article in enumerate(articles, start=1):
        print(f"{i}. {article.title} [{article.source_name}]")


if __name__ == "__main__":
    main()

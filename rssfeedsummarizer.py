from openai import OpenAI
from bs4 import BeautifulSoup
import requests
import feedparser
import argparse
import sys

client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

def summarize_url(link):
  headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:118.0) Gecko/20100101 Firefox/118.0"
  }

  page = requests.get(link, headers=headers).text
  soup = BeautifulSoup(page, "html.parser")
  paragraphs = soup.find_all("p")
  page_text = ''
  for line in paragraphs:
    page_text += line.text

  query = 'Summarize the text in 50 words or less: ' + page_text

  completion = client.chat.completions.create(
    model="ibm/granite-4-h-tiny",
    messages=[
          {"role": "system", "content": "You are a helpful assistant."},
          {"role": "user", "content": query}
    ],
    temperature=0.7,
  )
  print(completion.choices[0].message.content)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Summarize RSS feed entries using local LM Studio.")
    parser.add_argument("--url", "-u",
                        default="https://www.theverge.com/rss/index.xml",
                        help="RSS feed URL (default: The Verge).")
    parser.add_argument("--num", "-n",
                        type=int,
                        default=10,
                        help="Number of feed entries to process (default: 10).")
    args = parser.parse_args()

    if args.num <= 0:
        print("Error: --num must be a positive integer.", file=sys.stderr)
        sys.exit(1)

    rss_url = args.url
    max_entries = args.num

    feed = feedparser.parse(rss_url)

    if getattr(feed, "status", 200) == 200:
        for entry in feed.entries[:max_entries]:
            print("Title:", entry.get("title", "No title"))
            summarize_url(entry.get("link", ""))
            print("\n")
    else:
        print("Failed to get RSS feed. Status code:", getattr(feed, "status", "unknown"))
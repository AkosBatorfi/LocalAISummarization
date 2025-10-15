from openai import OpenAI
from bs4 import BeautifulSoup
import requests
import feedparser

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


rss_url = 'https://www.theverge.com/rss/index.xml'
feed = feedparser.parse(rss_url)

if feed.status == 200:
    for entry in feed.entries[:10]:
        print("Title:",entry.title)
        summarize_url(entry.link)
        print("\n")
else:
    print("Failed to get RSS feed. Status code:", feed.status)




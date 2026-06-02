from bs4 import BeautifulSoup
import requests

def scrape_web_page(topic:str):
    url = f"https://en.wikipedia.org/wiki/{topic}"
    headers = {"User-Agent": "Mozilla/5.0"}
    soup = BeautifulSoup(requests.get(url, headers=headers).content, "html.parser")
    
    links = []
    for a in soup.select("p a[href^='/wiki/']"):
        links.append(a.text)
    
    print(links)
    return links[:16]


print(scrape_web_page("Donald_Trump"))
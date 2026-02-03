import requests
from bs4 import BeautifulSoup
import datetime
import logging

logger = logging.getLogger(__name__)

def fetch_html(url):
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return None

def parse_clean_energy_wire(html):
    """
    Parser for cleanenergywire.org/news
    """
    if not html: return []
    
    soup = BeautifulSoup(html, 'lxml')
    items = []
    
    # Target specific container. This is a heuristic based on generic Drupal/cleanenergywire structures.
    # Looking for article teasers.
    articles = soup.find_all('div', class_='views-row')
    
    for art in articles:
        try:
            title_tag = art.find('h3') or art.find('h2')
            if not title_tag: continue
            
            link_tag = title_tag.find('a')
            if not link_tag: continue
            
            title = link_tag.get_text(strip=True)
            url = "https://www.cleanenergywire.org" + link_tag['href'] if link_tag['href'].startswith('/') else link_tag['href']
            
            summary_tag = art.find('div', class_='field-name-body') or art.find('p')
            summary = summary_tag.get_text(strip=True) if summary_tag else ""
            
            # Date
            date_tag = art.find('span', class_='date-display-single')
            # Fallback to current time if no date found, we filter later anyway
            pub_date = datetime.datetime.now(datetime.timezone.utc) 
            
            items.append({
                'title': title,
                'url': url,
                'summary': summary,
                'published_at': pub_date,
                'source': 'Clean Energy Wire'
            })
            
        except Exception as e:
            continue
            
    return items

def scrape_fallback(url, domain):
    html = fetch_html(url)
    if 'cleanenergywire.org' in domain or 'cleanenergywire.org' in url:
        return parse_clean_energy_wire(html)
    
    # Generic fallback could be added here
    return []

import urllib.request
import json
import time
import os
import random
from datetime import datetime

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_dir = os.path.join(base_dir, "Scraped_Data")

if not os.path.exists(data_dir):
    os.makedirs(data_dir)

def fetch_hn_stories():
    print(f"[{datetime.now().isoformat()}] Fetching HackerNews Top Stories...")
    try:
        url = "https://hacker-news.firebaseio.com/v0/topstories.json"
        req = urllib.request.Request(url, headers={'User-Agent': 'PabloGustav-Agent/1.0'})
        with urllib.request.urlopen(req) as response:
            story_ids = json.loads(response.read().decode())[:50] # Top 50
            
        stories = []
        for sid in story_ids:
            s_url = f"https://hacker-news.firebaseio.com/v0/item/{sid}.json"
            s_req = urllib.request.Request(s_url, headers={'User-Agent': 'PabloGustav-Agent/1.0'})
            with urllib.request.urlopen(s_req) as s_response:
                stories.append(json.loads(s_response.read().decode()))
            time.sleep(1) # Polite crawling
            
        with open(os.path.join(data_dir, f"hn_dump_{int(time.time())}.json"), "w") as f:
            json.dump(stories, f, indent=4)
        print(f"Saved {len(stories)} stories from HN.")
    except Exception as e:
        print(f"Error fetching HN: {e}")

def fetch_reddit_posts(subreddit):
    print(f"[{datetime.now().isoformat()}] Fetching Reddit r/{subreddit}...")
    try:
        url = f"https://www.reddit.com/r/{subreddit}/top.json?t=week&limit=50"
        # Reddit requires a custom User-Agent to prevent 429 Too Many Requests
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            
        posts = [child['data'] for child in data.get('data', {}).get('children', [])]
        with open(os.path.join(data_dir, f"reddit_{subreddit}_{int(time.time())}.json"), "w") as f:
            json.dump(posts, f, indent=4)
        print(f"Saved {len(posts)} posts from r/{subreddit}.")
    except Exception as e:
        print(f"Error fetching Reddit: {e}")

def start_scraping_loop():
    print("🚀 PABLO OVERNIGHT SCRAPER INITIATED 🚀")
    print(f"Output Directory: {data_dir}")
    subreddits = ["SaaS", "IndieGaming", "gamedesign", "artificial", "MachineLearning", "webdev"]
    
    while True:
        try:
            fetch_hn_stories()
            
            target_sub = random.choice(subreddits)
            fetch_reddit_posts(target_sub)
            
            # Sleep for 15-20 minutes before next huge batch to avoid IP bans
            sleep_time = random.randint(900, 1200)
            print(f"Sleeping for {sleep_time} seconds before next scraping phase...")
            time.sleep(sleep_time)
            
        except KeyboardInterrupt:
            print("Scraper manually terminated.")
            break
        except Exception as e:
            print(f"Critical Loop Error: {e}")
            time.sleep(300)

if __name__ == "__main__":
    start_scraping_loop()

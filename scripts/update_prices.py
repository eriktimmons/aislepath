import json, os, datetime, requests
from bs4 import BeautifulSoup
from google import genai

with open("prices.json", "r") as f:
    data = json.load(f)

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

AD_SOURCES = {
    "hyvee": "https://www.hy-vee.com/discover/ideas-and-how-tos/weekly-ad",
    "fareway": "https://www.fareway.com/stores/093/ad/weekly",
    "aldi": "https://aldiad.com/",
}

for store_key, url in AD_SOURCES.items():
    try:
        html = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"}).text
        text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)[:15000]
        prompt = (
            "Extract grocery items and their sale prices from this weekly ad text. "
            "Return ONLY a JSON object mapping lowercase generic item names "
            '(e.g. "ground beef", "butter", "canned corn") to '
            '{"price": float, "unit": "lb|ea|can|loaf|gal|dz", "type": "weekly_ad"}.\n\n'
            + text
        )
        resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        raw = resp.text.strip().removeprefix("```json").removesuffix("```").strip()
        weekly_items = json.loads(raw)
        data["stores"][store_key]["prices"].update(weekly_items)
    except Exception as e:
        print(f"Skipping {store_key}: {e}")

data["last_updated"] = datetime.date.today().isoformat()

with open("prices.json", "w") as f:
    json.dump(data, f, indent=2)

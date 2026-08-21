# RE:WEAR

More outfits. Less spending. Smarter shopping.

## The problem

Most people underuse the clothes they already own, then keep buying more. This leads to cluttered wardrobes, repeated purchases, and clothing that gets replaced long before its actual lifespan is up.

RE:WEAR helps people see what they already own, get more combinations out of it, and think twice before buying something they don't really need.

## What it does

**Digital wardrobe** — Upload photos of your clothes. Gemini identifies each item and logs its category, color, style, pattern, and formality, building a structured wardrobe automatically.

**Outfit generation** — The app creates outfit combinations using only items already in the wardrobe. Each outfit comes with a name, an occasion, and a short explanation of why it works.

**Should I buy this?** — Upload a photo of something you're considering buying, along with the price. The app compares it against your existing wardrobe and returns a BUY / DON'T BUY verdict, reasoning, similar items you already own, and an estimated amount saved if you skip the purchase.

**Dashboard** — Tracks wardrobe size, outfits created, and a rough wardrobe utilization score based on how many items actually get used in generated outfits.

## Why it matters

RE:WEAR is built around one idea: use what you own before buying something new. That lines up with UN Sustainable Development Goal 12 (Responsible Consumption and Production) — not by telling people to stop shopping, but by making it easier to shop less and use more.

## Tech stack

- **Streamlit** — front end
- **Gemini API** (`google-genai`) — image analysis, outfit generation, purchase evaluation
- **Pandas** — wardrobe data handling
- **Plotly** — dashboard charts
- **Pillow** — image handling
- **python-dotenv** — API key management

## Project structure

```
app.py                  Streamlit UI: dashboard, wardrobe page, buy-check page
gemini_services.py      Gemini API calls and prompt logic
requirements.txt        Dependencies
.env                    Holds GEMINI_API_KEY (not committed)
```

## Setup

```
pip install -r requirements.txt
```

Add a `.env` file with your API key:

```
GEMINI_API_KEY=your_key_here
```

Run it:

```
streamlit run app.py
```

## Current status

Working prototype. Wardrobe and outfit data live in Streamlit session state, so they reset when the app restarts. No accounts, no database, no persistent storage yet.

## Future upgrades

- User accounts and persistent wardrobe storage
- Second-hand and sustainable brand recommendations for genuine wardrobe gaps
- Natural-language outfit requests ("something for a date tonight")
- Monthly consumption insights (money saved, purchases avoided, most-used items)
- Mobile app
- Seasonal and travel wardrobe planning
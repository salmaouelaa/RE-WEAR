import os
import json
from typing import List, Dict, Any

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ---------------------------------------------------------
# 1. LOAD GEMINI API KEY
# ---------------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY was not found. "
        "Please create a .env file and add your Gemini API key."
    )

client = genai.Client(api_key=API_KEY)


# ---------------------------------------------------------
# 2. GEMINI MODEL
# ---------------------------------------------------------

MODEL_NAME = "gemini-3.6-flash"


# ---------------------------------------------------------
# 3. HELPER: EXTRACT JSON FROM GEMINI RESPONSE
# ---------------------------------------------------------

def clean_json_response(text: str) -> Any:
    """
    Converts Gemini's response into Python JSON.

    Sometimes an LLM returns:
        ```json
        {...}
        ```

    instead of pure JSON.
    This function removes those markdown fences.
    """

    text = text.strip()

    if text.startswith("```json"):
        text = text[7:]

    elif text.startswith("```"):
        text = text[3:]

    if text.endswith("```"):
        text = text[:-3]

    text = text.strip()

    return json.loads(text)


# ---------------------------------------------------------
# 4. ANALYZE CLOTHING IMAGES
# ---------------------------------------------------------

def analyze_wardrobe(images) -> List[Dict[str, Any]]:
    """
    Sends clothing images to Gemini Vision.

    Gemini identifies the clothing items and returns
    structured information about them.
    """

    prompt = """
You are an AI fashion wardrobe analyzer.

Analyze all the uploaded images.

Identify every clearly visible clothing or fashion item.

For each item return:

- category
- color
- style
- pattern
- formality
- description

Important rules:

1. Only identify items that are actually visible.
2. Do not invent items.
3. If multiple images contain the same item, avoid duplicates.
4. Keep descriptions concise.
5. Return ONLY valid JSON.
6. The output must be a JSON array.

Example:

[
  {
    "category": "shirt",
    "color": "white",
    "style": "oversized",
    "pattern": "plain",
    "formality": "casual",
    "description": "White oversized cotton shirt"
  }
]
"""

    contents = [prompt]

    # Add all uploaded images
    for image in images:
        image_bytes = image.getvalue()

        contents.append(
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=image.type
            )
        )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            temperature=0.2
        )
    )

    try:
        return clean_json_response(response.text)

    except json.JSONDecodeError:
        raise ValueError(
            "Gemini returned an unexpected response. "
            "Please try uploading clearer clothing images."
        )


# ---------------------------------------------------------
# 5. GENERATE OUTFITS
# ---------------------------------------------------------

def generate_outfits(wardrobe: List[Dict[str, Any]],
                     number_of_outfits: int = 6) -> List[Dict[str, Any]]:
    """
    Takes the user's existing wardrobe and asks Gemini
    to create outfits using ONLY those items.
    """

    wardrobe_text = json.dumps(
        wardrobe,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
You are a sustainable fashion stylist.

Your mission is to help the user consume LESS by getting
more value from the clothes they already own.

Here is the user's wardrobe:

{wardrobe_text}

Generate {number_of_outfits} different outfits.

IMPORTANT RULES:

1. Use ONLY clothing items from the wardrobe.
2. Do NOT recommend buying anything.
3. Do NOT invent clothing items.
4. Try to reuse different pieces across outfits.
5. Make outfits genuinely wearable.
6. Make the outfits meaningfully different.
7. Consider different occasions.
8. Prioritize wardrobe versatility.

For every outfit return:

- name
- occasion
- items
- style
- explanation

Return ONLY valid JSON.

Example:

[
  {{
    "name": "Smart Casual",
    "occasion": "University",
    "items": [
      "White oversized shirt",
      "Blue jeans",
      "Black blazer",
      "White sneakers"
    ],
    "style": "Smart casual",
    "explanation": "The blazer adds structure while the jeans and sneakers keep the look relaxed."
  }}
]
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.8
        )
    )

    try:
        return clean_json_response(response.text)

    except json.JSONDecodeError:
        raise ValueError(
            "Gemini returned an unexpected outfit response."
        )


# ---------------------------------------------------------
# 6. SHOULD I BUY THIS?
# ---------------------------------------------------------

def should_buy(product_image,
               wardrobe: List[Dict[str, Any]],
               price: float) -> Dict[str, Any]:
    """
    Analyzes a product the user wants to buy and compares
    it with their existing wardrobe.
    """

    wardrobe_text = json.dumps(
        wardrobe,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
You are an AI sustainable consumption advisor.

The user is considering buying an item.

The price is:

{price} EURO

The user's existing wardrobe is:

{wardrobe_text}

Analyze the uploaded product image.

Determine:

1. What the product is.
2. Its color and style.
3. Whether the user already owns similar items.
4. Whether it adds something genuinely useful to the wardrobe.
5. Whether the user can create similar outfits using existing clothes.
6. Whether the purchase should be recommended.

Your philosophy is:

"Consume less, use more."

Return:

- verdict: BUY or DON'T BUY
- product
- reason
- similar_existing_items
- potential_outfits
- estimated_money_saved
- recommendation

Rules:

- Do not automatically tell the user to buy.
- If existing clothes can fulfill a similar purpose, prefer DON'T BUY.
- If the item genuinely fills a wardrobe gap, BUY can be recommended.
- Be honest and practical.

Return ONLY valid JSON.

Example:

{{
  "verdict": "DON'T BUY",
  "product": "Beige oversized blazer",
  "reason": "The user already owns a black blazer and beige cardigan that provide similar styling possibilities.",
  "similar_existing_items": [
    "Black blazer",
    "Beige cardigan"
  ],
  "potential_outfits": 6,
  "estimated_money_saved": 6500,
  "recommendation": "Try styling your existing blazer and cardigan first."
}}
"""

    product_bytes = product_image.getvalue()

    contents = [
        prompt,
        types.Part.from_bytes(
            data=product_bytes,
            mime_type=product_image.type
        )
    ]

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            temperature=0.4
        )
    )

    try:
        result = clean_json_response(response.text)

        # Make sure the saving corresponds to the price
        if result.get("verdict") == "DON'T BUY":
            result["estimated_money_saved"] = price
        else:
            result["estimated_money_saved"] = 0

        return result

    except json.JSONDecodeError:
        raise ValueError(
            "Gemini returned an unexpected purchase analysis."
        )
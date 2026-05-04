import json
import os
from openai import OpenAI
from agent.prompts import TRAVEL_AGENT_PROMPT


def load_data():
    with open("data/routes.json", "r") as f:
        return json.load(f)


def get_recommendation(source, destination, budget, days, food_pref,
                       travel_dates, hotels, restaurants, transport):
    data = load_data()

    transport_text = "\n".join([
        f"- {t['mode']} ({t['operator']}): {t['cost_inr']}, {t['duration']}"
        for t in transport
    ])

    hotel_text = "\n".join([
        f"- {h['name']} | Stars: {h['stars']} | "
        f"Breakfast: {h['breakfast']} | {h['address']}"
        for h in hotels
    ]) if hotels else "No hotels found — check MakeMyTrip or Booking.com"

    food_text = "\n".join([
        f"- {r['name']} | Cuisine: {r['cuisine']} | "
        f"Veg: {r['vegetarian']} | {r['address']}"
        for r in restaurants
    ]) if restaurants else "Check Zomato or Swiggy for food options"

    best_days = data["best_days"]
    best_days_text = (
        f"Prefer: {', '.join(best_days['prefer'])}\n"
        f"Avoid: {', '.join(best_days['avoid'])}\n"
        f"Tip: {best_days['crowd_tip']}\n"
        f"Pricing: {best_days['pricing_tip']}"
    )

    prompt = TRAVEL_AGENT_PROMPT.format(
        source=source,
        destination=destination,
        budget=budget,
        days=days,
        food_pref=food_pref,
        travel_dates=travel_dates,
        transport_data=transport_text,
        hotel_data=hotel_text,
        food_data=food_text,
        best_days_data=best_days_text
    )

    # Get API key — local secrets or Streamlit Cloud secrets
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets["OPENAI_API_KEY"]
        except Exception:
            pass

    if not api_key:
        return (
            "⚠️ API key not found. Please add OPENAI_API_KEY "
            "to your Streamlit secrets."
        )

    client = OpenAI(api_key=api_key)

    response = client.chat.completions.create(
        model="gpt-4o-mini",   # cheap, fast, smart — uses your credits
        max_tokens=1024,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a friendly Indian travel assistant. "
                    "Give practical, specific travel advice."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content
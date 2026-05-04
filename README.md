# 🛕 AI Travel Agent — India

An AI-powered travel planning assistant that helps you find the best ways to travel between any two cities in India. Built with Streamlit, powered by OpenAI GPT-4o-mini, and enriched with real-time hotel and restaurant data from OpenStreetMap.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pramodsola-travel-agent-india-app.streamlit.app)

---

## What It Does

- 🗺️ **Dynamic route mapping** between 65+ Indian cities with interactive Folium maps
- 🚌 **Transport options** — Bus, Train, Flight, and Cab with live booking links (RedBus, IRCTC, Google Flights, Ola)
- 🏨 **Real hotel search** near your destination via OpenStreetMap Overpass API — filtered by budget
- 🍽️ **Food stops on the route** — restaurants along the way filtered by food preference
- 📅 **Smart travel date picker** — calendar with weekday vs weekend crowd warnings
- 💰 **Variable budget calculator** — slider + typed input with per-person and total trip breakdown
- 👥 **Multi-adult support** — calculates total budget across all travellers
- 🤖 **AI recommendation** — GPT-4o-mini generates personalised travel advice based on all your preferences
- 📴 **Offline mode** — gracefully falls back to curated data when internet is unavailable

---

## Live Demo

Try the app here → **[AI Travel Agent India](https://pramodsola-travel-agent-india-app.streamlit.app)**

Use case example: Planning a pilgrimage from **Hyderabad → Tirupati** on a budget of ₹2,000 per person for 2 adults over 2 days.

---

## Project Structure

```
travel-agent-india/
├── app.py                        # Main Streamlit UI — layout, inputs, results display
├── agent/
│   ├── __init__.py
│   ├── travel_agent.py           # OpenAI GPT-4o-mini integration + recommendation logic
│   └── prompts.py                # Prompt templates for the AI travel assistant
├── tools/
│   ├── __init__.py
│   └── places.py                 # OpenStreetMap Overpass API — hotels, restaurants, coords
├── data/
│   └── routes.json               # 65 Indian cities + best travel days config
├── .streamlit/
│   └── secrets.toml              # API keys (local only — never pushed to GitHub)
├── .gitignore                    # Excludes secrets, cache, env files
└── requirements.txt              # Python dependencies
```

---

## Architecture

```
User (Browser)
      │
      ▼
┌─────────────────────────────────────────────────────────┐
│                  Streamlit UI (app.py)                   │
│  City dropdowns  │  Budget slider  │  Date picker        │
│  Adults input    │  Food pref      │  Trip duration      │
└────────┬────────────────┬──────────────────┬────────────┘
         │                │                  │
         ▼                ▼                  ▼
  Route Map          Places API          OpenAI API
  (Folium +          (tools/places.py)   (agent/travel_agent.py)
  OpenStreetMap)          │                  │
         │          ┌─────┴──────┐           │
         │          │            │           │
         │       Hotels      Restaurants     │
         │    (Overpass)    (Overpass)        │
         │                                   │
         └──────────────┬────────────────────┘
                        │
                        ▼
              Results displayed to user
              Transport • Hotels • Food
              Best Days • AI Recommendation
              Interactive Map with popups
```

---

## Tech Stack

| Component | Technology | Purpose |
|---|---|---|
| **Frontend** | Streamlit | Web UI — no HTML/JS needed |
| **Maps** | Folium + streamlit-folium | Interactive route and location maps |
| **AI Brain** | OpenAI GPT-4o-mini | Personalised travel recommendations |
| **Hotels & Food** | OpenStreetMap Overpass API | Real-time place search (free, no key needed) |
| **City Coordinates** | Built-in database + Nominatim | Instant coords for 65 cities |
| **Booking Links** | RedBus, IRCTC, Google Flights, Ola | Direct links to booking platforms |
| **Hosting** | Streamlit Community Cloud | Free deployment with secrets vault |
| **Version Control** | GitHub | Source code and CI |

---

## Cities Supported

65 Indian cities across all regions:

| Region | Cities |
|---|---|
| **South** | Hyderabad, Tirupati, Chennai, Bangalore, Kochi, Coimbatore, Madurai, Mysore, Mangalore, Vellore, Trichy, Salem, Pondicherry, Vijayawada, Visakhapatnam, Guntur, Nellore, Warangal |
| **West** | Mumbai, Pune, Ahmedabad, Surat, Vadodara, Nashik, Rajkot, Goa |
| **North** | Delhi, Jaipur, Lucknow, Agra, Varanasi, Amritsar, Chandigarh, Dehradun, Shimla, Manali, Meerut, Ludhiana, Kota, Jodhpur, Udaipur, Ajmer |
| **Central** | Bhopal, Indore, Nagpur, Raipur |
| **East** | Kolkata, Patna, Bhubaneswar, Ranchi, Durgapur, Asansol, Jamshedpur |
| **Northeast** | Guwahati, Shillong, Agartala, Imphal, Aizawl, Kohima, Itanagar, Gangtok |

---

## Features in Detail

### 🗺️ Dynamic Route Map
- Automatically plots source and destination on an interactive map
- Route line drawn between cities
- Map auto-zooms and centres based on distance
- Second map at bottom pins real hotels and restaurants with clickable popups

### 🏨 Hotel Search
- Searches OpenStreetMap for real hotels within 8km of destination
- Filters by budget (Budget / Mid-range / Premium)
- Popup on map click shows: name, stars, address, breakfast availability, phone, website
- Falls back to curated offline list if API unavailable

### 💰 Budget Calculator
- Slider (₹500 – ₹50,000) + typed number input — both stay in sync
- Colour-coded label: 🟢 Budget / 🟡 Mid-range / 🟠 Comfortable / 🔴 Premium
- Multiplies by number of adults to show total trip cost
- Exact budget passed to AI for precise recommendations

### 📅 Smart Date Picker
- Calendar popup — click to select any date up to 1 year ahead
- Instantly shows: ✅ Great day (Tue/Wed/Thu) or ⚠️ Weekend warning
- Selected day name and formatted date passed to AI

### 🤖 AI Recommendation
- Prompt includes: source, destination, exact budget, adults, duration, food preference, travel date
- Real hotel and restaurant data passed to AI for specific suggestions
- Response is personalised — not generic
- Results cached in session state — survive map interactions without re-running

---

## Running Locally

### Prerequisites

- Python 3.11+
- OpenAI API key from [platform.openai.com](https://platform.openai.com)

### Install

```bash
git clone https://github.com/pramodsola/travel-agent-india.git
cd travel-agent-india
pip install -r requirements.txt
```

### Configure API Key

Create `.streamlit/secrets.toml`:

```toml
OPENAI_API_KEY = "sk-proj-your-key-here"
```

### Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Deploying to Streamlit Cloud

1. Fork this repo or push to your GitHub account
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **"New app"**
4. Select repo, branch `main`, file `app.py`
5. Click **"Advanced settings"** → **Secrets** → paste:
```toml
OPENAI_API_KEY = "sk-proj-your-key-here"
```
6. Click **"Deploy!"**

App will be live in ~2 minutes at `https://your-username-travel-agent-india-app.streamlit.app`

---

## Offline Mode

The app works without internet with reduced functionality:

| Feature | Online | Offline |
|---|---|---|
| City dropdown (65 cities) | ✅ | ✅ |
| Route map | ✅ | ✅ (cached tiles) |
| Transport options | ✅ | ✅ |
| Best days info | ✅ | ✅ |
| AI recommendation | ✅ | ✅ |
| Real hotel search | ✅ | ❌ → curated fallback |
| Real restaurant search | ✅ | ❌ → curated fallback |

---

## Roadmap

- [ ] Email alerts for price drops and crowd level changes
- [ ] IRCTC train schedule integration via RapidAPI
- [ ] Multi-city trip planning (A → B → C)
- [ ] User accounts and saved trip history
- [ ] WhatsApp sharing of trip summary
- [ ] Weather forecast for travel dates
- [ ] Temple/tourist spot timings and entry fees

---

## Author

**Pramod Sola** — Sr. Data Engineer  
[LinkedIn](https://www.linkedin.com/in/pramodkumr/) · [GitHub](https://github.com/pramodsola)

---

## License

MIT License — free to use, modify and share.
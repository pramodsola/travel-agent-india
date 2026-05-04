import streamlit as st
import folium
from streamlit_folium import st_folium
import json
from datetime import date, timedelta
from tools.places import (
    get_city_coords,
    get_hotels,
    get_restaurants_on_route,
    get_transport_options
)
from agent.travel_agent import get_recommendation

st.set_page_config(
    page_title="AI Travel Agent — India",
    page_icon="🛕",
    layout="wide"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600&family=DM+Sans:wght@400;500&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'Playfair Display', serif; }
    .stButton > button {
        background: linear-gradient(135deg, #e07b39, #c0392b);
        color: white; border: none; border-radius: 8px;
        font-weight: 500; font-size: 16px;
        padding: 12px 24px; width: 100%; transition: opacity 0.2s;
    }
    .stButton > button:hover { opacity: 0.88; }
    .hotel-card {
        background: #fff8f3; border-left: 4px solid #e07b39;
        border-radius: 8px; padding: 14px 16px; margin-bottom: 10px;
    }
    .food-card {
        background: #f3fff8; border-left: 4px solid #27ae60;
        border-radius: 8px; padding: 14px 16px; margin-bottom: 10px;
    }
    .transport-card {
        background: #f3f6ff; border-left: 4px solid #2980b9;
        border-radius: 8px; padding: 14px 16px; margin-bottom: 10px;
    }
    .section-header {
        font-family: 'Playfair Display', serif; font-size: 20px;
        color: #2c2c2c; margin: 24px 0 12px 0;
        padding-bottom: 6px; border-bottom: 2px solid #e07b39;
    }
    .badge {
        display: inline-block; background: #e07b39; color: white;
        border-radius: 4px; padding: 2px 8px; font-size: 12px; margin-right: 6px;
    }
    .budget-breakdown {
        background: #f8f9fa; border-radius: 8px;
        padding: 10px 14px; margin-top: 8px;
        font-size: 13px; line-height: 1.8; border-left: 3px solid #e07b39;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("# 🛕 AI Travel Agent — India")
st.markdown("*Find the best way to travel between any two cities in India*")
st.markdown("---")

with open("data/routes.json") as f:
    data = json.load(f)

CITIES = sorted(data["cities"])

# ── Offline fallback ──────────────────────────────────────────────────────────
OFFLINE_HOTELS = {
    "Tirupati": [
        {"name": "TTD Guest House", "stars": "2", "address": "Near Tirumala Temple",
         "breakfast": "yes", "phone": "0877-2264444",
         "website": "https://www.tirumala.org",
         "lat": 13.6833, "lon": 79.3478, "type": "Guest House"},
        {"name": "Hotel Bliss", "stars": "3", "address": "Tilak Road, Tirupati",
         "breakfast": "yes", "phone": "0877-2225555", "website": "",
         "lat": 13.6317, "lon": 79.4224, "type": "Hotel"},
        {"name": "Marasa Sarovar Premiere", "stars": "5",
         "address": "Tirupati Bypass Road", "breakfast": "yes",
         "phone": "0877-6677777", "website": "https://www.sarovarhotels.com",
         "lat": 13.6422, "lon": 79.4156, "type": "Hotel"},
    ],
    "Hyderabad": [
        {"name": "Taj Falaknuma Palace", "stars": "5",
         "address": "Engine Bowli, Falaknuma", "breakfast": "yes",
         "phone": "040-66298585", "website": "https://www.tajhotels.com",
         "lat": 17.3294, "lon": 78.4680, "type": "Hotel"},
        {"name": "Hotel Golkonda", "stars": "4",
         "address": "Masab Tank, Hyderabad", "breakfast": "yes",
         "phone": "040-66660101", "website": "",
         "lat": 17.3963, "lon": 78.4585, "type": "Hotel"},
        {"name": "OYO Flagship Banjara Hills", "stars": "2",
         "address": "Banjara Hills", "breakfast": "no",
         "phone": "N/A", "website": "https://www.oyorooms.com",
         "lat": 17.4138, "lon": 78.4492, "type": "Hotel"},
    ],
    "Chennai": [
        {"name": "The Leela Palace", "stars": "5",
         "address": "Adyar Seaface", "breakfast": "yes",
         "phone": "044-33661234", "website": "https://www.theleela.com",
         "lat": 13.0002, "lon": 80.2565, "type": "Hotel"},
        {"name": "Hotel Saravana Bhavan", "stars": "2",
         "address": "Park Town", "breakfast": "yes",
         "phone": "044-28514941", "website": "",
         "lat": 13.0782, "lon": 80.2733, "type": "Hotel"},
    ],
    "Bangalore": [
        {"name": "The Oberoi Bengaluru", "stars": "5",
         "address": "MG Road", "breakfast": "yes",
         "phone": "080-25585858", "website": "https://www.oberoihotels.com",
         "lat": 12.9762, "lon": 77.6033, "type": "Hotel"},
        {"name": "Hotel Empire International", "stars": "3",
         "address": "Church Street", "breakfast": "no",
         "phone": "080-41238888", "website": "",
         "lat": 12.9745, "lon": 77.6094, "type": "Hotel"},
    ],
    "Mumbai": [
        {"name": "Taj Mahal Palace", "stars": "5",
         "address": "Apollo Bunder, Colaba", "breakfast": "yes",
         "phone": "022-66651234", "website": "https://www.tajhotels.com",
         "lat": 18.9217, "lon": 72.8332, "type": "Hotel"},
        {"name": "Hotel Suba Palace", "stars": "3",
         "address": "Battery Street, Colaba", "breakfast": "yes",
         "phone": "022-22026636", "website": "",
         "lat": 18.9258, "lon": 72.8317, "type": "Hotel"},
    ],
    "Delhi": [
        {"name": "The Imperial New Delhi", "stars": "5",
         "address": "Janpath, New Delhi", "breakfast": "yes",
         "phone": "011-23341234", "website": "https://www.theimperialindia.com",
         "lat": 28.6213, "lon": 77.2178, "type": "Hotel"},
        {"name": "Hotel Broadway", "stars": "3",
         "address": "Asaf Ali Road", "breakfast": "yes",
         "phone": "011-43663600", "website": "",
         "lat": 28.6378, "lon": 77.2384, "type": "Hotel"},
    ],
}

OFFLINE_RESTAURANTS = {
    ("Hyderabad", "Tirupati"): [
        {"name": "Minerva Coffee Shop", "cuisine": "South Indian",
         "address": "Nalgonda", "vegetarian": "yes",
         "opening_hours": "6am-10pm", "phone": "N/A",
         "lat": 17.0575, "lon": 79.2671},
        {"name": "Hotel Sidhartha", "cuisine": "Andhra",
         "address": "Ongole", "vegetarian": "no",
         "opening_hours": "7am-11pm", "phone": "N/A",
         "lat": 15.5057, "lon": 80.0499},
        {"name": "Sri Venkateshwara Bhavan", "cuisine": "Vegetarian",
         "address": "Nellore", "vegetarian": "yes",
         "opening_hours": "6am-9pm", "phone": "N/A",
         "lat": 14.4426, "lon": 79.9865},
    ],
}


def get_offline_hotels(city):
    return OFFLINE_HOTELS.get(city, [])


def get_offline_restaurants(source, destination):
    return (OFFLINE_RESTAURANTS.get((source, destination)) or
            OFFLINE_RESTAURANTS.get((destination, source)) or [])


def check_internet():
    try:
        import requests
        requests.get("https://overpass-api.de", timeout=3)
        return True
    except Exception:
        return False


def budget_label(amount):
    if amount < 1000:
        return "🟢 Budget trip", "#27ae60"
    elif amount < 3000:
        return "🟡 Mid-range trip", "#f39c12"
    elif amount < 7000:
        return "🟠 Comfortable trip", "#e07b39"
    else:
        return "🔴 Premium trip", "#c0392b"


# ── Session state init ────────────────────────────────────────────────────────
for key, default in {
    "results_ready": False,
    "hotels": [], "restaurants": [],
    "transport": [], "recommendation": "",
    "result_source": "", "result_destination": "",
    "result_budget": 2000, "result_adults": 1,
    "dst_lat": 13.6288, "dst_lon": 79.4192,
    "budget_val": 2000,   # ← single source of truth for budget
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ── Layout ────────────────────────────────────────────────────────────────────
left, right = st.columns([1, 1.2])

with left:
    st.markdown('<div class="section-header">✏️ Your Preferences</div>',
                unsafe_allow_html=True)

    source = st.selectbox(
        "🏠 From (type to search)", CITIES,
        index=CITIES.index("Hyderabad") if "Hyderabad" in CITIES else 0,
    )
    destination = st.selectbox(
        "📍 To (type to search)", CITIES,
        index=CITIES.index("Tirupati") if "Tirupati" in CITIES else 1,
    )
    if source == destination:
        st.warning("⚠️ Source and destination cannot be the same!")

    adults = st.number_input(
        "👥 Number of Adults Travelling",
        min_value=1, max_value=20, value=1, step=1
    )

    # ── Budget — perfectly synced slider + number input ───────────────────────
    st.markdown("**💰 Budget per person (₹)**")

    b1, b2 = st.columns([3, 1])
    with b1:
        # Slider reads AND writes session state directly
        new_slider = st.slider(
            "slider", min_value=500, max_value=50000,
            value=st.session_state.budget_val,
            step=500, label_visibility="collapsed"
        )
    with b2:
        new_input = st.number_input(
            "input", min_value=500, max_value=50000,
            value=st.session_state.budget_val,
            step=500, label_visibility="collapsed"
        )

    # Whichever changed — update session state
    if new_slider != st.session_state.budget_val:
        st.session_state.budget_val = new_slider
        st.rerun()
    if new_input != st.session_state.budget_val:
        st.session_state.budget_val = int(new_input)
        st.rerun()

    budget_per_person = st.session_state.budget_val
    total_budget = budget_per_person * adults
    label, color = budget_label(budget_per_person)

    st.markdown(f"""
    <div class="budget-breakdown">
        💰 Per person: <strong>₹{budget_per_person:,}</strong> &nbsp;
        <span style="background:{color}20;color:{color};border:1px solid {color};
        border-radius:12px;padding:2px 8px;font-size:12px">{label}</span><br>
        👥 Adults: <strong>{adults}</strong><br>
        🧾 Total trip budget: <strong style="color:{color}">₹{total_budget:,}</strong>
    </div>
    """, unsafe_allow_html=True)

    budget_str = (
        f"₹{budget_per_person:,} per person, {adults} adult(s), "
        f"total ₹{total_budget:,} ({label})"
    )

    days = st.selectbox("🗓️ Trip Duration",
        ["1 day", "2 days", "3 days", "4-5 days", "1 week"])
    food_pref = st.selectbox("🍽️ Food Preference",
        ["Vegetarian", "Non-Vegetarian", "Any"])

    st.markdown("**📅 Travel Date**")
    travel_date = st.date_input(
        "Travel date",
        value=date.today() + timedelta(days=3),
        min_value=date.today(),
        max_value=date.today() + timedelta(days=365),
        label_visibility="collapsed"
    )
    day_name = travel_date.strftime("%A")
    formatted_date = travel_date.strftime("%d %B %Y")
    if day_name in ["Tuesday", "Wednesday", "Thursday"]:
        st.success(f"✅ {day_name}, {formatted_date} — Great day to travel!")
    elif day_name in ["Saturday", "Sunday"]:
        st.error(f"⚠️ {day_name}, {formatted_date} — Weekend! Expect crowds.")
    else:
        st.info(f"📅 {day_name}, {formatted_date} — Decent travel day.")
    travel_dates = f"{day_name}, {formatted_date}"

    search = st.button("🔍 Find Best Options", use_container_width=True)

with right:
    st.markdown('<div class="section-header">🗺️ Route Map</div>',
                unsafe_allow_html=True)

    src_lat, src_lon = get_city_coords(source)
    dst_lat, dst_lon = get_city_coords(destination)

    if src_lat and dst_lat:
        st.session_state.dst_lat = dst_lat
        st.session_state.dst_lon = dst_lon
        mid_lat = (src_lat + dst_lat) / 2
        mid_lon = (src_lon + dst_lon) / 2
        zoom = 6 if abs(src_lat - dst_lat) > 3 else 7
        m = folium.Map(location=[mid_lat, mid_lon],
                       zoom_start=zoom, tiles="OpenStreetMap")
        folium.Marker([src_lat, src_lon], popup=source,
            tooltip=f"🏠 {source}",
            icon=folium.Icon(color="blue", icon="home", prefix="fa")).add_to(m)
        folium.Marker([dst_lat, dst_lon], popup=destination,
            tooltip=f"📍 {destination}",
            icon=folium.Icon(color="red", icon="flag", prefix="fa")).add_to(m)
        folium.PolyLine([[src_lat, src_lon], [dst_lat, dst_lon]],
            color="#e07b39", weight=3, dash_array="6", opacity=0.8).add_to(m)
    else:
        m = folium.Map(location=[20.5937, 78.9629],
                       zoom_start=5, tiles="OpenStreetMap")

    # key= prevents folium component from re-mounting on every rerun
    st_folium(m, width=680, height=420,
              returned_objects=[], key="route_map")

# ── Search ────────────────────────────────────────────────────────────────────
if search and source != destination:

    with st.spinner(f"🔍 Searching hotels in {destination}..."):
        hotels = get_hotels(destination, budget_str)
        if not hotels:
            hotels = get_offline_hotels(destination)

    with st.spinner("🍽️ Finding food stops on route..."):
        restaurants = get_restaurants_on_route(source, destination, food_pref)
        if not restaurants:
            restaurants = get_offline_restaurants(source, destination)

    transport = get_transport_options(source, destination)

    with st.spinner(f"🧠 AI planning trip for {adults} adult(s)..."):
        try:
            recommendation = get_recommendation(
                source, destination, budget_str, days,
                food_pref, travel_dates, hotels, restaurants, transport
            )
        except Exception as e:
            recommendation = (
                f"⚠️ AI unavailable: {e}. "
                "Make sure Ollama is running — open a terminal and run: "
                "<code>ollama serve</code>"
            )

    st.session_state.hotels         = hotels
    st.session_state.restaurants    = restaurants
    st.session_state.transport      = transport
    st.session_state.recommendation = recommendation
    st.session_state.results_ready  = True
    st.session_state.result_source  = source
    st.session_state.result_destination = destination
    st.session_state.result_budget  = budget_per_person
    st.session_state.result_adults  = adults

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.results_ready:
    hotels         = st.session_state.hotels
    restaurants    = st.session_state.restaurants
    transport      = st.session_state.transport
    recommendation = st.session_state.recommendation
    res_src        = st.session_state.result_source
    res_dst        = st.session_state.result_destination
    res_budget     = st.session_state.result_budget
    res_adults     = st.session_state.result_adults
    res_total      = res_budget * res_adults

    st.markdown("---")
    st.markdown(
        f"### 📋 {res_src} → {res_dst} &nbsp;|&nbsp; "
        f"👥 {res_adults} adult(s) &nbsp;|&nbsp; "
        f"💰 ₹{res_budget:,}/person &nbsp;|&nbsp; "
        f"🧾 Total ₹{res_total:,}"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="section-header">🚌 Transport</div>',
                    unsafe_allow_html=True)
        for t in transport:
            st.markdown(f"""
            <div class="transport-card">
                <strong>{t['mode']}</strong><br>
                <span style="color:#555;font-size:13px">{t['operator']}</span><br>
                <span class="badge">{t['cost_inr']}</span>
                <span style="font-size:11px;color:#888">per person</span><br>
                <span style="font-size:12px">{t['notes']}</span><br>
                <a href="{t['booking_url']}" target="_blank"
                   style="font-size:12px;color:#2980b9">🔗 Book Now</a>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-header">🏨 Hotels</div>',
                    unsafe_allow_html=True)
        if hotels:
            for h in hotels[:5]:
                stars = "⭐" * int(h["stars"]) if str(h["stars"]).isdigit() else ""
                breakfast = "🍳 Breakfast incl." if h["breakfast"] == "yes" else ""
                website_link = (
                    f'<a href="{h["website"]}" target="_blank" '
                    f'style="font-size:12px;color:#e07b39">🔗 Website</a>'
                    if h.get("website") else ""
                )
                phone_link = (
                    f'<a href="tel:{h["phone"]}" '
                    f'style="font-size:12px;color:#2980b9">📞 {h["phone"]}</a>'
                    if h.get("phone") and h["phone"] != "N/A" else ""
                )
                st.markdown(f"""
                <div class="hotel-card">
                    <strong>{h['name']}</strong> {stars}<br>
                    <span style="color:#555;font-size:13px">{h['address']}</span><br>
                    <span style="font-size:12px;color:#27ae60">{breakfast}</span><br>
                    {phone_link} &nbsp; {website_link}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info(f"No hotels found for {res_dst}. Try:")
            st.markdown("[🔗 MakeMyTrip](https://www.makemytrip.com/hotels/)")
            st.markdown("[🔗 Booking.com](https://www.booking.com/)")
            st.markdown("[🔗 OYO Rooms](https://www.oyorooms.com/)")

    with col3:
        st.markdown('<div class="section-header">🍽️ Food Stops</div>',
                    unsafe_allow_html=True)
        if restaurants:
            for r in restaurants[:5]:
                veg = "🟢 Veg friendly" if r["vegetarian"] == "yes" else ""
                st.markdown(f"""
                <div class="food-card">
                    <strong>{r['name']}</strong><br>
                    <span style="color:#555;font-size:13px">{r['cuisine']}</span><br>
                    <span style="font-size:12px">{r['address']}</span><br>
                    <span style="font-size:12px;color:#27ae60">{veg}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No food stops found. Try:")
            st.markdown("[🔗 Zomato](https://www.zomato.com/)")
            st.markdown("[🔗 Swiggy](https://www.swiggy.com/)")

    st.markdown("---")
    bd = data["best_days"]
    st.markdown('<div class="section-header">📅 Best Days to Travel</div>',
                unsafe_allow_html=True)
    d1, d2, d3, d4 = st.columns(4)
    with d1: st.success(f"✅ Best: {', '.join(bd['prefer'])}")
    with d2: st.error("❌ Avoid: Weekends & Holidays")
    with d3: st.info(f"👥 {bd['crowd_tip']}")
    with d4: st.warning(f"💰 {bd['pricing_tip']}")

    st.markdown("---")
    st.markdown('<div class="section-header">🤖 AI Recommendation</div>',
                unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:#fff8f3;border-radius:12px;padding:20px;
                border:1px solid #e07b39;font-size:15px;line-height:1.7">
        {recommendation}
    </div>
    """, unsafe_allow_html=True)

    if hotels or restaurants:
        st.markdown("---")
        st.markdown('<div class="section-header">📍 Hotels & Food on Map</div>',
                    unsafe_allow_html=True)
        st.caption("🖱️ Click any marker to see name, phone & website")

        m2 = folium.Map(
            location=[st.session_state.dst_lat, st.session_state.dst_lon],
            zoom_start=13, tiles="OpenStreetMap"
        )
        for h in hotels:
            if h.get("lat") and h.get("lon"):
                stars_html = "⭐" * int(h["stars"]) if str(h["stars"]).isdigit() else ""
                website_html = (
                    f'<a href="{h["website"]}" target="_blank">🔗 Visit Website</a><br>'
                    if h.get("website") else ""
                )
                phone_html = (
                    f'📞 <a href="tel:{h["phone"]}">{h["phone"]}</a><br>'
                    if h.get("phone") and h["phone"] != "N/A" else ""
                )
                breakfast_html = (
                    "🍳 Breakfast included<br>"
                    if h.get("breakfast") == "yes" else ""
                )
                popup_html = f"""
                <div style="font-family:sans-serif;min-width:180px;font-size:13px">
                    <strong style="font-size:14px">🏨 {h['name']}</strong><br>
                    {stars_html}<br>
                    <span style="color:#666">{h['address']}</span><br>
                    <hr style="margin:6px 0">
                    {breakfast_html}{phone_html}{website_html}
                </div>"""
                folium.Marker(
                    [h["lat"], h["lon"]],
                    popup=folium.Popup(popup_html, max_width=250),
                    tooltip=f"🏨 {h['name']}",
                    icon=folium.Icon(color="orange", icon="bed", prefix="fa")
                ).add_to(m2)

        for r in restaurants:
            if r.get("lat") and r.get("lon"):
                veg_html = "🟢 Vegetarian friendly<br>" if r.get("vegetarian") == "yes" else ""
                phone_html = (
                    f'📞 <a href="tel:{r["phone"]}">{r["phone"]}</a><br>'
                    if r.get("phone") and r["phone"] != "N/A" else ""
                )
                popup_html = f"""
                <div style="font-family:sans-serif;min-width:160px;font-size:13px">
                    <strong style="font-size:14px">🍽️ {r['name']}</strong><br>
                    <span style="color:#666">{r['cuisine']}</span><br>
                    <span style="color:#888">{r['address']}</span><br>
                    <hr style="margin:6px 0">
                    {veg_html}🕐 {r.get('opening_hours','N/A')}<br>{phone_html}
                </div>"""
                folium.Marker(
                    [r["lat"], r["lon"]],
                    popup=folium.Popup(popup_html, max_width=220),
                    tooltip=f"🍽️ {r['name']}",
                    icon=folium.Icon(color="green", icon="cutlery", prefix="fa")
                ).add_to(m2)

        st_folium(m2, width=1200, height=450,
                  returned_objects=[], key="detail_map")
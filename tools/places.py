import requests
import math

# 406 fix — Overpass needs exact Accept header
HEADERS = {
    "User-Agent": "TravelAgentIndia/1.0",
    "Accept": "*/*",  # ← this fixes the 406 error
}

CITY_COORDS = {
    "Agra": (27.1767, 78.0081), "Ahmedabad": (23.0225, 72.5714),
    "Ajmer": (26.4499, 74.6399), "Allahabad": (25.4358, 81.8463),
    "Amritsar": (31.6340, 74.8723), "Aurangabad": (19.8762, 75.3433),
    "Bangalore": (12.9716, 77.5946), "Bhopal": (23.2599, 77.4126),
    "Bhubaneswar": (20.2961, 85.8245), "Chandigarh": (30.7333, 76.7794),
    "Chennai": (13.0827, 80.2707), "Coimbatore": (11.0168, 76.9558),
    "Dehradun": (30.3165, 78.0322), "Delhi": (28.6139, 77.2090),
    "Guwahati": (26.1445, 91.7362), "Guntur": (16.3067, 80.4365),
    "Hubli": (15.3647, 75.1240), "Hyderabad": (17.3850, 78.4867),
    "Indore": (22.7196, 75.8577), "Jaipur": (26.9124, 75.7873),
    "Jodhpur": (26.2389, 73.0243), "Kanpur": (26.4499, 80.3319),
    "Kochi": (9.9312, 76.2673), "Kolkata": (22.5726, 88.3639),
    "Lucknow": (26.8467, 80.9462), "Madurai": (9.9252, 78.1198),
    "Mangalore": (12.9141, 74.8560), "Mumbai": (19.0760, 72.8777),
    "Mysore": (12.2958, 76.6394), "Nagpur": (21.1458, 79.0882),
    "Nellore": (14.4426, 79.9865), "Patna": (25.5941, 85.1376),
    "Pondicherry": (11.9416, 79.8083), "Pune": (18.5204, 73.8567),
    "Raipur": (21.2514, 81.6296), "Ranchi": (23.3441, 85.3096),
    "Salem": (11.6643, 78.1460), "Surat": (21.1702, 72.8311),
    "Tirupati": (13.6288, 79.4192), "Trichy": (10.7905, 78.7047),
    "Udaipur": (24.5854, 73.7125), "Vadodara": (22.3072, 73.1812),
    "Varanasi": (25.3176, 82.9739), "Vellore": (12.9165, 79.1325),
    "Vijayawada": (16.5062, 80.6480), "Visakhapatnam": (17.6868, 83.2185),
    "Warangal": (17.9784, 79.5941), "Shimla": (31.1048, 77.1734),
    "Manali": (32.2396, 77.1887), "Goa": (15.2993, 74.1240),
    "Kota": (25.2138, 75.8648), "Nashik": (19.9975, 73.7898),
    "Rajkot": (22.3039, 70.8022), "Ludhiana": (30.9010, 75.8573),
    "Meerut": (28.9845, 77.7064), "Agartala": (23.8315, 91.2868),
    "Imphal": (24.8170, 93.9368), "Shillong": (25.5788, 91.8933),
    "Aizawl": (23.7307, 92.7173), "Kohima": (25.6701, 94.1077),
    "Itanagar": (27.0844, 93.6053), "Gangtok": (27.3389, 88.6065),
    "Durgapur": (23.5204, 87.3119), "Asansol": (23.6889, 86.9661),
    "Jamshedpur": (22.8046, 86.2029),
}

OVERPASS_URL = "https://overpass-api.de/api/interpreter"


def get_city_coords(city: str):
    if city in CITY_COORDS:
        return CITY_COORDS[city]
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {"q": f"{city}, India", "format": "json", "limit": 1}
        r = requests.get(url, headers={"User-Agent": "TravelAgentIndia/1.0"},
                         params=params, timeout=6)
        if r.status_code == 200 and r.json():
            result = r.json()[0]
            return float(result["lat"]), float(result["lon"])
    except Exception as e:
        print(f"Coords error: {e}")
    return None, None


def run_overpass_query(query: str):
    """Run Overpass query using POST with correct headers."""
    try:
        r = requests.post(
            OVERPASS_URL,
            data=query,                        # ← raw string body
            headers={
                "User-Agent": "TravelAgentIndia/1.0",
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "*/*",               # ← fixes 406
            },
            timeout=25
        )
        print(f"Overpass status: {r.status_code}")
        if r.status_code == 200:
            elements = r.json().get("elements", [])
            print(f"Overpass returned {len(elements)} elements")
            return elements
        else:
            print(f"Overpass error: {r.text[:300]}")
    except Exception as e:
        print(f"Overpass error: {e}")
    return []


def get_hotels(city: str, budget: str):
    lat, lon = get_city_coords(city)
    if not lat:
        return []
    print(f"Searching hotels near {city} at {lat},{lon}")
    query = f"""data=[out:json][timeout:25];
(
  node["tourism"="hotel"](around:8000,{lat},{lon});
  way["tourism"="hotel"](around:8000,{lat},{lon});
  node["tourism"="guest_house"](around:8000,{lat},{lon});
  way["tourism"="guest_house"](around:8000,{lat},{lon});
  node["tourism"="hostel"](around:8000,{lat},{lon});
  node["amenity"="hotel"](around:8000,{lat},{lon});
);
out center 30;"""
    elements = run_overpass_query(query)
    hotels = []
    seen = set()
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name", "").strip()
        if not name or name in seen:
            continue
        seen.add(name)
        el_lat = el.get("lat") or el.get("center", {}).get("lat")
        el_lon = el.get("lon") or el.get("center", {}).get("lon")
        stars = tags.get("stars", "")
        hotels.append({
            "name": name,
            "stars": stars if stars else "N/A",
            "phone": tags.get("phone", tags.get("contact:phone", "N/A")),
            "website": tags.get("website", tags.get("contact:website", "")),
            "address": tags.get("addr:street",
                       tags.get("addr:full",
                       tags.get("addr:city", "Near city centre"))),
            "breakfast": tags.get("breakfast", "N/A"),
            "lat": el_lat,
            "lon": el_lon,
            "type": tags.get("tourism", "hotel").replace("_", " ").title()
        })
    print(f"Hotels found for {city}: {len(hotels)}")
    return hotels[:10]


def get_restaurants_on_route(source: str, destination: str, food_pref: str):
    src_lat, src_lon = get_city_coords(source)
    dst_lat, dst_lon = get_city_coords(destination)
    if not src_lat or not dst_lat:
        return []
    mid_lat = (src_lat + dst_lat) / 2
    mid_lon = (src_lon + dst_lon) / 2
    dist_km = math.sqrt((src_lat-dst_lat)**2 + (src_lon-dst_lon)**2) * 111
    radius = max(min(int(dist_km * 500), 80000), 20000)
    print(f"Searching restaurants between {source} and {destination}, radius={radius}m")
    if food_pref == "Vegetarian":
        query = f"""data=[out:json][timeout:25];
(
  node["amenity"="restaurant"]["diet:vegetarian"="yes"](around:{radius},{mid_lat},{mid_lon});
  node["amenity"="restaurant"]["cuisine"~"south_indian|vegetarian|indian",i](around:{radius},{mid_lat},{mid_lon});
  node["amenity"="restaurant"]["name"](around:{radius},{mid_lat},{mid_lon});
);
out center 20;"""
    else:
        query = f"""data=[out:json][timeout:25];
(
  node["amenity"="restaurant"]["name"](around:{radius},{mid_lat},{mid_lon});
  node["amenity"="fast_food"]["name"](around:{radius},{mid_lat},{mid_lon});
);
out center 20;"""
    elements = run_overpass_query(query)
    restaurants = []
    seen = set()
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name", "").strip()
        if not name or name in seen:
            continue
        seen.add(name)
        el_lat = el.get("lat") or el.get("center", {}).get("lat")
        el_lon = el.get("lon") or el.get("center", {}).get("lon")
        restaurants.append({
            "name": name,
            "cuisine": tags.get("cuisine", "Indian").replace(";", ", ").title(),
            "address": tags.get("addr:city",
                       tags.get("addr:street", "On route")),
            "opening_hours": tags.get("opening_hours", "N/A"),
            "phone": tags.get("phone", "N/A"),
            "vegetarian": tags.get("diet:vegetarian", "N/A"),
            "lat": el_lat,
            "lon": el_lon,
        })
    print(f"Restaurants found: {len(restaurants)}")
    return restaurants[:8]


def get_transport_options(source: str, destination: str):
    src_slug = source.lower().replace(" ", "-")
    dst_slug = destination.lower().replace(" ", "-")
    return [
        {
            "mode": "🚌 Bus",
            "operator": "APSRTC / TSRTC / KSRTC / RedBus",
            "cost_inr": "₹300 - ₹1200",
            "duration": "Varies by distance",
            "notes": "Volvo AC, Sleeper, Non-AC options available",
            "booking_url": f"https://www.redbus.in/bus-tickets/{src_slug}-to-{dst_slug}"
        },
        {
            "mode": "🚆 Train",
            "operator": "Indian Railways (IRCTC)",
            "cost_inr": "₹150 - ₹2500",
            "duration": "Varies by route",
            "notes": "SL, 3A, 2A, 1A classes — book 120 days in advance",
            "booking_url": "https://www.irctc.co.in/nget/train-search"
        },
        {
            "mode": "✈️ Flight",
            "operator": "IndiGo / Air India / SpiceJet",
            "cost_inr": "₹2000 - ₹9000",
            "duration": "1-2 hours",
            "notes": "Fastest option — prices vary by booking date",
            "booking_url": "https://www.google.com/flights"
        },
        {
            "mode": "🚗 Cab / Self Drive",
            "operator": "Ola Outstation / Uber / Savaari",
            "cost_inr": "₹2000 - ₹7000",
            "duration": "Varies by distance",
            "notes": "Door-to-door — most flexible, no fixed schedule",
            "booking_url": f"https://www.olacabs.com/outstation/{src_slug}-to-{dst_slug}"
        }
    ]
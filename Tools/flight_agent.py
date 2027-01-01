import os
import re
import requests
import airportsdata
import pycountry
from dotenv import load_dotenv

load_dotenv()

# os.environ["ssl_cert_file"] = os.getenv("SSL_CERT_FILE")
# os.environ["requests_ca_bundle"] = os.getenv("REQUESTS_CA_BUNDLE")

Api_key = os.getenv("AVIATIONSTACK_API_KEY")

Default_origin = os.getenv("DEFAULT_ORIGIN_IATA", "BOM")

base_url = "https://api.aviationstack.com/v1/flights"

airports = airportsdata.load("IATA")

countryAliases = {
  "india": "IN",
  "bharat": "IN",

  "usa": "US",
  "us": "US",
  "america": "US",
  "united states": "US",

  "uk": "GB",
  "britain": "GB",
  "england": "GB",
  "united kingdom": "GB",

  "uae": "AE",
  "dubai": "AE",
  "united arab emirates": "AE",

  "australia": "AU",
  "canada": "CA",
  "singapore": "SG",
  "malaysia": "MY",
  "thailand": "TH",
  "japan": "JP",
  "china": "CN",

  "germany": "DE",
  "france": "FR",
  "italy": "IT",
  "spain": "ES",

  "turkey": "TR",
  "turkiye": "TR",
  "south korea": "KR",
  "korea": "KR",
  "indonesia": "ID",
  "new zealand": "NZ"
};



COUNTRY_AIRPORTS = {
    # Asia
    "IN": ["DEL", "BOM", "BLR", "MAA", "HYD", "CCU", "COK", "GOI"],
    "AE": ["DXB", "AUH", "SHJ"],
    "SG": ["SIN"],
    "MY": ["KUL", "PEN", "BKI"],
    "TH": ["BKK", "DMK", "HKT", "CNX"],
    "ID": ["CGK", "DPS", "SUB"],
    "JP": ["HND", "NRT", "KIX", "NGO", "FUK"],
    "CN": ["PEK", "PVG", "CAN", "SZX", "CTU"],
    "KR": ["ICN", "GMP", "PUS"],
    "HK": ["HKG"],
    "TR": ["IST", "SAW", "AYT"],
    "SA": ["JED", "RUH", "DMM", "MED"],
    "QA": ["DOH"],
    "OM": ["MCT"],
    "KW": ["KWI"],
    "BH": ["BAH"],
    "LK": ["CMB"],
    "NP": ["KTM"],
    "BD": ["DAC"],
    "PK": ["KHI", "LHE", "ISB"],
    "MV": ["MLE"],
    "PH": ["MNL", "CEB"],
    "VN": ["HAN", "SGN", "DAD"],

    # Europe
    "GB": ["LHR", "LGW", "MAN", "STN", "EDI"],
    "FR": ["CDG", "ORY", "NCE", "LYS"],
    "DE": ["FRA", "MUC", "BER", "DUS"],
    "IT": ["FCO", "MXP", "VCE", "NAP"],
    "ES": ["MAD", "BCN", "AGP", "PMI"],
    "NL": ["AMS"],
    "CH": ["ZRH", "GVA"],
    "BE": ["BRU"],
    "AT": ["VIE"],
    "GR": ["ATH"],
    "PT": ["LIS", "OPO"],
    "IE": ["DUB"],
    "SE": ["ARN"],
    "NO": ["OSL"],
    "DK": ["CPH"],
    "FI": ["HEL"],
    "PL": ["WAW", "KRK"],
    "CZ": ["PRG"],
    "HU": ["BUD"],
    "RU": ["SVO", "DME", "LED"],

    # North America
    "US": ["JFK", "LAX", "ORD", "DFW", "ATL", "SFO", "MIA", "SEA"],
    "CA": ["YYZ", "YVR", "YUL", "YYC", "YOW"],
    "MX": ["MEX", "CUN", "GDL"],

    # South America
    "BR": ["GRU", "GIG", "BSB"],
    "AR": ["EZE", "AEP"],
    "CL": ["SCL"],
    "CO": ["BOG", "MDE"],
    "PE": ["LIM"],

    # Africa
    "ZA": ["JNB", "CPT", "DUR"],
    "EG": ["CAI", "HRG"],
    "KE": ["NBO", "MBA"],
    "NG": ["LOS", "ABV"],
    "MA": ["CMN", "RAK"],
    "ET": ["ADD"],
    "TZ": ["DAR", "JRO"],

    # Oceania
    "AU": ["SYD", "MEL", "BNE", "PER", "ADL"],
    "NZ": ["AKL", "CHC", "WLG"],
    "FJ": ["NAN"]
}



CITY_AIRPORTS = {
    # India
    "mumbai": "BOM",
    "delhi": "DEL",
    "new delhi": "DEL",
    "bengaluru": "BLR",
    "bangalore": "BLR",
    "chennai": "MAA",
    "hyderabad": "HYD",
    "kolkata": "CCU",
    "pune": "PNQ",
    "goa": "GOI",
    "kochi": "COK",
    "ahmedabad": "AMD",
    "jaipur": "JAI",
    "lucknow": "LKO",
    "varanasi": "VNS",

    # UAE
    "dubai": "DXB",
    "abu dhabi": "AUH",
    "sharjah": "SHJ",

    # United Kingdom
    "london": "LHR",
    "manchester": "MAN",
    "birmingham": "BHX",
    "edinburgh": "EDI",
    "glasgow": "GLA",

    # USA
    "new york": "JFK",
    "los angeles": "LAX",
    "chicago": "ORD",
    "san francisco": "SFO",
    "san francisco bay area": "SFO",
    "miami": "MIA",
    "dallas": "DFW",
    "atlanta": "ATL",
    "seattle": "SEA",
    "boston": "BOS",
    "las vegas": "LAS",

    # Canada
    "toronto": "YYZ",
    "vancouver": "YVR",
    "montreal": "YUL",
    "calgary": "YYC",

    # Europe
    "paris": "CDG",
    "berlin": "BER",
    "frankfurt": "FRA",
    "munich": "MUC",
    "rome": "FCO",
    "milan": "MXP",
    "venice": "VCE",
    "madrid": "MAD",
    "barcelona": "BCN",
    "amsterdam": "AMS",
    "zurich": "ZRH",
    "geneva": "GVA",
    "vienna": "VIE",
    "athens": "ATH",
    "lisbon": "LIS",
    "dublin": "DUB",
    "stockholm": "ARN",
    "oslo": "OSL",
    "copenhagen": "CPH",
    "helsinki": "HEL",
    "prague": "PRG",
    "budapest": "BUD",
    "istanbul": "IST",

    # Asia
    "singapore": "SIN",
    "kuala lumpur": "KUL",
    "bangkok": "BKK",
    "phuket": "HKT",
    "tokyo": "HND",
    "osaka": "KIX",
    "beijing": "PEK",
    "shanghai": "PVG",
    "hong kong": "HKG",
    "seoul": "ICN",
    "jakarta": "CGK",
    "bali": "DPS",
    "manila": "MNL",
    "hanoi": "HAN",
    "ho chi minh city": "SGN",
    "colombo": "CMB",
    "kathmandu": "KTM",
    "male": "MLE",
    "riyadh": "RUH",
    "doha": "DOH",
    "muscat": "MCT",

    # Australia and New Zealand
    "sydney": "SYD",
    "melbourne": "MEL",
    "brisbane": "BNE",
    "perth": "PER",
    "adelaide": "ADL",
    "auckland": "AKL",
    "christchurch": "CHC",

    # Africa
    "johannesburg": "JNB",
    "cape town": "CPT",
    "cairo": "CAI",
    "nairobi": "NBO",
    "lagos": "LOS",
    "casablanca": "CMN",

    # South America
    "sao paulo": "GRU",
    "rio de janeiro": "GIG",
    "buenos aires": "EZE",
    "santiago": "SCL",
    "bogota": "BOG",
    "lima": "LIM"
}



# -----------------------------------------
# 1. CLEAN TEXT
# -----------------------------------------

STOP_WORDS = {
    "please", "kindly", "find", "show", "me",
    "search", "get", "give", "want", "need",
    "airport", "airports", "flight", "flights",
    "for", "in", "of", "the", "to", "from"
}


def clean_text(text):

    text = text.lower().strip()

    # Remove special characters and extra spaces
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    # Remove stop words
    words = text.split()

    cleaned_words = [
        word for word in words
        if word not in STOP_WORDS
    ]

    return " ".join(cleaned_words)


# -----------------------------------------
# 2. COUNTRY NAME TO COUNTRY CODE
# -----------------------------------------

def country_name_to_code(country):

    country = re.sub(
        r"\s+", " ",
        country.lower().strip()
    )

    # Check aliases first
    if country in countryAliases:
        return countryAliases[country]

    # Check ISO country code
    if len(country) == 2:
        try:
            return pycountry.countries.get(
                alpha_2=country.upper()
            ).alpha_2
        except AttributeError:
            return None

    # Check standard country names
    try:
        result = pycountry.countries.lookup(country)
        return result.alpha_2

    except LookupError:
        return None


# -----------------------------------------
# 3. AIRPORTS COUNTRY MATCHES
# -----------------------------------------

def airports_country_matches(country):

    country_code = country_name_to_code(country)

    if not country_code:
        return {
            "success": False,
            "message": "Invalid country name or code",
            "airports": []
        }

    matched_airports = []

    for iata_code, airport in airports.items():

        if airport.get("country") == country_code:

            matched_airports.append({
                "airport_name": airport.get("name"),
                "city": airport.get("city"),
                "iata_code": iata_code,
                "icao_code": airport.get("icao"),
                "country_code": country_code
            })

    return {
        "success": True,
        "country_code": country_code,
        "total_airports": len(matched_airports),
        "airports": matched_airports
    }


# -----------------------------------------
# 4. GET BEST AIRPORTS FOR COUNTRY
# -----------------------------------------

def get_best_airports_for_country(country):

    country_code = country_name_to_code(country)

    if not country_code:
        return {
            "success": False,
            "message": "Invalid country name or code",
            "airports": []
        }

    # Get preferred airport codes
    best_codes = COUNTRY_AIRPORTS.get(
        country_code, []
    )

    if not best_codes:
        return {
            "success": False,
            "country_code": country_code,
            "message": "No curated major airports available",
            "airports": []
        }

    best_airports = []

    for code in best_codes:

        airport = airports.get(code)

        if airport:

            best_airports.append({
                "airport_name": airport.get("name"),
                "city": airport.get("city"),
                "iata_code": code,
                "icao_code": airport.get("icao"),
                "country_code": country_code
            })

    return {
        "success": True,
        "country_code": country_code,
        "total_airports": len(best_airports),
        "airports": best_airports
    }


# This finds location names inside a natural-language query, including airport names and IATA codes. 
# It returns the matched text and its resolved airport code.

def resolve_location_to_iata(location):
    """
    Convert a country, city, airport name, or IATA code
    into an IATA airport code.
    """

    if not location or not isinstance(location, str):
        return {
            "success": False,
            "message": "Please provide a valid location.",
            "iata_code": None
        }

    location = re.sub(r"\s+", " ", location.lower().strip())

    # --------------------------------
    # 1. Check if input is an IATA code
    # --------------------------------
    if len(location) == 3 and location.upper() in airports:
        airport = airports[location.upper()]

        return {
            "success": True,
            "input": location,
            "iata_code": location.upper(),
            "airport_name": airport.get("name"),
            "city": airport.get("city"),
            "country_code": airport.get("country"),
            "matched_by": "iata_code"
        }

    # --------------------------------
    # 2. Check city name
    # --------------------------------
    if location in CITY_AIRPORTS:
        iata_code = CITY_AIRPORTS[location]
        airport = airports.get(iata_code)

        if airport:
            return {
                "success": True,
                "input": location,
                "iata_code": iata_code,
                "airport_name": airport.get("name"),
                "city": airport.get("city"),
                "country_code": airport.get("country"),
                "matched_by": "city"
            }

    # --------------------------------
    # 3. Check country name or code
    # --------------------------------
    country_code = country_name_to_code(location)

    if country_code:
        best_airports = get_best_airports_for_country(country_code)

        if best_airports["success"]:
            airport = best_airports["airports"][0]

            return {
                "success": True,
                "input": location,
                "iata_code": airport["iata_code"],
                "airport_name": airport["airport_name"],
                "city": airport["city"],
                "country_code": country_code,
                "matched_by": "country"
            }

    # --------------------------------
    # 4. Search airport name or city
    # --------------------------------
    cleaned_location = clean_text(location)

    for iata_code, airport in airports.items():

        airport_name = clean_text(airport.get("name", ""))
        city_name = clean_text(airport.get("city", ""))

        if (
            cleaned_location == airport_name
            or cleaned_location == city_name
        ):
            return {
                "success": True,
                "input": location,
                "iata_code": iata_code,
                "airport_name": airport.get("name"),
                "city": airport.get("city"),
                "country_code": airport.get("country"),
                "matched_by": "airport_name_or_city"
            }

    # --------------------------------
    # 5. No match found
    # --------------------------------
    return {
        "success": False,
        "input": location,
        "message": "Location not found. Please try another city, country, or airport name.",
        "iata_code": None
    }


def find_location_mentions(query):
    if not query or not isinstance(query, str):
        return []

    query_lower = query.lower()

    candidates = set()

    # City names and aliases
    candidates.update(CITY_AIRPORTS.keys())

    # Country names and aliases
    candidates.update(countryAliases.keys())

    # Country codes
    candidates.update(countryAliases.values())

    # Airport names, cities and IATA codes
    for iata, airport in airports.items():
        if airport.get("name"):
            candidates.add(airport["name"].lower())

        if airport.get("city"):
            candidates.add(airport["city"].lower())

        candidates.add(iata.lower())

    # Match longer names first to avoid partial matches
    candidates = sorted(candidates, key=len, reverse=True)

    mentions = []
    occupied_positions = []

    for candidate in candidates:
        pattern = r"(?<![a-z0-9])" + re.escape(candidate) + r"(?![a-z0-9])"

        for match in re.finditer(pattern, query_lower):

            start, end = match.span()

            # Skip overlapping matches
            if any(start < old_end and end > old_start
                   for old_start, old_end in occupied_positions):
                continue

            result = resolve_location_to_iata(candidate)

            if result["success"]:
                mentions.append({
                    "mention": query[start:end],
                    "start": start,
                    "end": end,
                    "iata_code": result["iata_code"],
                    "city": result.get("city"),
                    "country_code": result.get("country_code"),
                    "matched_by": result.get("matched_by")
                })

                occupied_positions.append((start, end))

    return sorted(mentions, key=lambda item: item["start"])


# This extracts departure and arrival locations from queries such as:
# - Flights from Mumbai to Dubai.
# - I need a flight from India to London.
# - Find flights between Delhi and Singapore.
# - Mumbai to New York flights.

def parse_route(query):

    mentions = find_location_mentions(query)
    query_lower = query.lower()

    def get_location(start, end):
        return [
            m for m in mentions
            if m["start"] >= start and m["end"] <= end
        ]

    def make_route(departure, arrival):
        if not departure or not arrival:
            return {
                "success": False,
                "message": "Please specify both departure and arrival locations.",
                "depiata": None,
                "arriata": None
            }

        dep = departure[-1]
        arr = arrival[0]

        if dep["iata_code"] == arr["iata_code"]:
            return {
                "success": False,
                "message": "Departure and arrival airports cannot be the same.",
                "depiata": None,
                "arriata": None
            }

        return {
            "success": True,
            "depiata": dep["iata_code"],
            "arriata": arr["iata_code"],
            "departure": dep["mention"],
            "arrival": arr["mention"]
        }

    # Pattern 1: from Mumbai to Dubai
    match = re.search(
        r"\bfrom\b(.+?)\bto\b(.+?)(?=\b(?:on|at|during|under|including)\b|$)",
        query_lower
    )

    if match:
        departure = get_location(*match.span(1))
        arrival = get_location(*match.span(2))

        return make_route(departure, arrival)

    # Pattern 2: to Dubai from Mumbai
    match = re.search(
        r"\bto\b(.+?)\bfrom\b(.+?)(?=\b(?:on|at|during|under|including)\b|$)",
        query_lower
    )

    if match:
        arrival = get_location(*match.span(1))
        departure = get_location(*match.span(2))

        return make_route(departure, arrival)

    # Pattern 3: between Mumbai and Dubai
    match = re.search(
        r"\bbetween\b(.+?)\band\b(.+?)(?=\b(?:on|at|during|under|including)\b|$)",
        query_lower
    )

    if match:
        departure = get_location(*match.span(1))
        arrival = get_location(*match.span(2))

        return make_route(departure, arrival)

    # Do not guess a route from random detected locations
    return {
        "success": False,
        "message": "Please specify a route, e.g. 'from Mumbai to Dubai'.",
        "depiata": None,
        "arriata": None
    }

# Aviationstack returns nested JSON. 
# This function extracts the useful information and formats it into a simpler dictionary for your frontend or LLM.

def format_flight(flight):

    departure = flight.get("departure") or {}
    arrival = flight.get("arrival") or {}
    airline = flight.get("airline") or {}
    flight_info = flight.get("flight") or {}
    aircraft = flight.get("aircraft") or {}

    return {
        "airline": airline.get("name"),
        "airline_iata": airline.get("iata"),

        "flight_number": flight_info.get("iata"),
        "flight_status": flight.get("flight_status"),

        "departure": {
            "airport": departure.get("airport"),
            "iata": departure.get("iata"),
            "terminal": departure.get("terminal"),
            "gate": departure.get("gate"),
            "scheduled": departure.get("scheduled"),
            "estimated": departure.get("estimated"),
            "actual": departure.get("actual"),
            "timezone": departure.get("timezone")
        },

        "arrival": {
            "airport": arrival.get("airport"),
            "iata": arrival.get("iata"),
            "terminal": arrival.get("terminal"),
            "gate": arrival.get("gate"),
            "scheduled": arrival.get("scheduled"),
            "estimated": arrival.get("estimated"),
            "actual": arrival.get("actual"),
            "timezone": arrival.get("timezone")
        },

        "aircraft": aircraft.get("registration")
    }

def search_flight(query: str, limit: int = 10):

    if not Api_key:
        return {
            "success": False,
            "message": "Aviationstack API key is missing.",
            "flights": []
        }

    route = parse_route(query)

    if not route["success"]:
        return {
            "success": False,
            "message": route["message"],
            "flights": []
        }

    depiata = route["depiata"]
    arriata = route["arriata"]

    limit = max(1, min(int(limit), 10))

    params = {
        "access_key": Api_key,
        "dep_iata": depiata,
        "arr_iata": arriata,
        "limit": limit
    }

    try:
        response = requests.get(
            base_url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        if data.get("error"):
            return {
                "success": False,
                "message": data["error"].get("message", "API error"),
                "flights": []
            }

        raw_flights = data.get("data", [])

        flights = []

        for flight in raw_flights:

            departure = flight.get("departure") or {}
            arrival = flight.get("arrival") or {}

            if (
                departure.get("iata") != depiata
                or arrival.get("iata") != arriata
            ):
                continue

            flights.append(format_flight(flight))

            if len(flights) >= limit:
                break

        return {
            "success": True,
            "departure_iata": depiata,
            "arrival_iata": arriata,
            "total_flights": len(flights),
            "flights": flights
        }

    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "message": str(error),
            "flights": []
        }

    except (ValueError, TypeError):
        return {
            "success": False,
            "message": "Invalid API response.",
            "flights": []
        }


if __name__ == "__main__":
    print(search_flight("plan a 7 days trip from Mumbai to Italy in 1 january 2027"))
    print("\n" + "-" * 50 + "\n")
    print(search_flight("all country flight info"))
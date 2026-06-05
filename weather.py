# main.py
# -*- coding: utf-8 -*-
"""
This script fetches and displays a comprehensive report of weather, 
astronomical, and tidal data for a specified location using the
OpenWeatherMap API.

To use this script, you need to install the required libraries:
pip install pyowm astral
"""


import os
import datetime
import random
from pyowm.owm import OWM
from astral import LocationInfo
from astral.sun import sun, azimuth, elevation
from astral import moon

# Toggle debug output
DEBUG = False  # Set to True to enable debug prints

def debug_print(*args, **kwargs):
    if DEBUG:
        print(*args, **kwargs)

def get_planetary_data(api_key, city_name, country_code):
    """
    Retrieves and displays weather, astronomical, and tidal data.

    Args:
        api_key (str): Your OpenWeatherMap API key.
        city_name (str): The name of the city.
        country_code (str): The two-letter country code.

    Returns:
        str: A formatted string containing the data report.
    """
    try:
        debug_print("Creating OWM object...")
        owm = OWM(api_key)
        debug_print("Getting weather manager...")
        mgr = owm.weather_manager()
        debug_print(f"Getting weather for {city_name},{country_code}...")
        observation = mgr.weather_at_place(f"{city_name},{country_code}")
        weather = observation.weather

        debug_print("Looking up city coordinates...")
        reg = owm.city_id_registry()
        list_of_locations = reg.locations_for(city_name, country=country_code)
        if not list_of_locations:
            debug_print(f"Error: Could not find location for {city_name}, {country_code}")
            return f"Error: Could not find location for {city_name}, {country_code}"
        city_location = list_of_locations[0]
        lat, lon = city_location.lat, city_location.lon
        debug_print(f"Coordinates: lat={lat}, lon={lon}")

        # -- Weather Data (from OpenWeatherMap One Call API) --
        debug_print("Getting One Call weather data...")
        one_call = mgr.one_call(lat=lat, lon=lon)

        # -- Astronomical Data --
        utc_offset_seconds = weather.utc_offset
        debug_print(f"UTC offset (seconds): {utc_offset_seconds}")
        tz_info = datetime.timezone(datetime.timedelta(seconds=utc_offset_seconds))
        location = LocationInfo(
            name=city_location.name,
            region=city_location.country,
            timezone=tz_info,
            latitude=lat,
            longitude=lon
        )
        debug_print(f"LocationInfo: {location}")

        today = datetime.date.today()
        now_local = datetime.datetime.now(tz_info)
        debug_print(f"Local datetime: {now_local}")

        s = sun(location.observer, date=today, tzinfo=location.timezone)
        daylight_hours = s['sunset'] - s['sunrise']
        debug_print(f"Sunrise: {s['sunrise']}, Sunset: {s['sunset']}, Daylight hours: {daylight_hours}")

        sun_az = azimuth(location.observer, now_local)
        sun_el = elevation(location.observer, now_local)
        debug_print(f"Sun azimuth: {sun_az}, elevation: {sun_el}")

        moon_phase_value = moon.phase(today)
        debug_print(f"Moon phase value: {moon_phase_value}")

        # -- Tidal Data (Placeholder) --
        debug_print("Generating simulated tidal data...")
        tide_times = {
            "High": [f"{random.randint(0, 5):02d}:{random.randint(0, 59):02d}", f"{random.randint(12, 17):02d}:{random.randint(0, 59):02d}"],
            "Low": [f"{random.randint(6, 11):02d}:{random.randint(0, 59):02d}", f"{random.randint(18, 23):02d}:{random.randint(0, 59):02d}"]
        }
        debug_print(f"Tide times: {tide_times}")

        # -- Upcoming Events --
        debug_print("Getting upcoming events...")
        events = get_upcoming_events(today)

        # -- Formatting the Output --
        debug_print("Formatting the output report...")
        report = f"""
        Planetary Data Report for {location.name}, {location.region}
        --------------------------------------------------
        Date and Time: {now_local.strftime('%Y-%m-%d %H:%M:%S %Z')}

        Weather (Source: OpenWeatherMap)
        ------------------
        Temperature: {one_call.current.temperature('celsius')['temp']:.1f}°C
        Humidity: {one_call.current.humidity}%
        Pressure: {one_call.current.pressure['press']} hPa
        Wind: {one_call.current.wind()['speed']} m/s at {one_call.current.wind().get('deg', 'N/A')}°
        UV Index: {one_call.current.uvi:.2f} ({get_uvi_risk(one_call.current.uvi)})
        Chance of Precip: {one_call.forecast_daily[0].precipitation_probability * 100:.0f}%
        Visibility: {one_call.current.visibility_distance} meters
        Status: {one_call.current.detailed_status}

        Sun & Daylight
        ------------------
        Sunrise: {s['sunrise'].strftime('%H:%M:%S')}
        Sunset: {s['sunset'].strftime('%H:%M:%S')}
        Day Length: {str(daylight_hours)}
        Sun Position: Azimuth {sun_az:.2f}°, Elevation {sun_el:.2f}°

        Astronomical Data
        ------------------
        Moon Phase: {get_moon_phase_description(moon_phase_value)}

        Tidal Data (Simulated)
        ------------------
        High Tides: {', '.join(tide_times['High'])}
        Low Tides: {', '.join(tide_times['Low'])}
        
        Upcoming Events
        ------------------
        {events}
        """
        debug_print("Report generated successfully.")
        return report
    except Exception as e:
        print(f"Exception occurred: {e}")
        return f"An error occurred: {e}"

def get_moon_phase_description(phase_value):
    """Converts a moon phase numerical value to a descriptive string."""
    if phase_value < 1:
        return "New Moon"
    elif phase_value < 6.9:
        return "Waxing Crescent"
    elif phase_value < 7.9:
        return "First Quarter"
    elif phase_value < 13.8:
        return "Waxing Gibbous"
    elif phase_value < 14.8:
        return "Full Moon"
    elif phase_value < 20.7:
        return "Waning Gibbous"
    elif phase_value < 21.7:
        return "Last Quarter"
    else:
        return "Waning Crescent"

def get_uvi_risk(uvi):
    """Returns the UV risk category based on the index."""
    if uvi < 3: return "Low"
    if uvi < 6: return "Moderate"
    if uvi < 8: return "High"
    if uvi < 11: return "Very High"
    return "Extreme"

def get_upcoming_events(current_date):
    """Provides a list of upcoming holidays and astronomical events."""
    events = {
        datetime.date(2025, 9, 1): "Labor Day (US Federal Holiday)",
        datetime.date(2025, 9, 7): "Total Lunar Eclipse (Blood Moon)",
        datetime.date(2025, 9, 21): "Saturn at Opposition (best time to view)",
        datetime.date(2025, 9, 22): "September Equinox",
        datetime.date(2025, 10, 13): "Columbus Day (US Federal Holiday)",
    }
    
    upcoming_events_str = ""
    for event_date, description in sorted(events.items()):
        if event_date >= current_date:
            days_until = (event_date - current_date).days
            upcoming_events_str += f"- {event_date.strftime('%b %d')}: {description} (in {days_until} days)\n"
    
    return upcoming_events_str.strip() if upcoming_events_str else "No major upcoming events in the near future."


if __name__ == "__main__":
    # --- CONFIGURATION ---
    # Confession from the management: I originally hardcoded my OpenWeatherMap
    # key right here, in plaintext, in a PUBLIC repo, where approximately the
    # entire internet was free to admire it. It sat there cheerfully for ages
    # until a security sweep found it and I experienced the very specific shame
    # of a man who has leaked his own credentials to forecast the weather in a
    # town he already lives in. So now it loads from the environment, the old
    # key is being rotated into early retirement, and I am choosing to believe
    # this was the architecture I intended all along.
    API_KEY = os.environ.get("OWM_API_KEY")
    if not API_KEY:
        raise SystemExit("Set OWM_API_KEY to your OpenWeatherMap API key, e.g. export OWM_API_KEY=xxxx")
    CITY = "South Portland"
    COUNTRY = "US"

    data_report = get_planetary_data(API_KEY, CITY, COUNTRY)
    print(data_report)

import json
import re
import ssl
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPConnection, HTTPException
from math import exp, isfinite, sqrt, tau
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import certifi
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.utils import escape_markup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


AI_SYSTEM_PROMPT = (
    "You are STARCORE's offline assistant. Give clear, concise answers in plain text. "
    "You can answer general questions and explain topics. You have no access to "
    "live data, the phone's files, or STARCORE's other screens. Say when you are unsure."
)


def ask_local_ai(history, question):
    messages = [{"role": "system", "content": AI_SYSTEM_PROMPT}]
    for previous_question, previous_answer in history:
        messages.extend((
            {"role": "user", "content": previous_question},
            {"role": "assistant", "content": previous_answer},
        ))
    messages.append({"role": "user", "content": question})
    payload = {
        "messages": messages,
        "max_tokens": 384,
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    # Connect directly to the phone's loopback address, without proxies or redirects.
    connection = HTTPConnection("127.0.0.1", 8080, timeout=120)
    try:
        connection.request(
            "POST", "/v1/chat/completions",
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with connection.getresponse() as response:
            if response.status == 503:
                raise ValueError("The model is still loading or busy. Wait a moment, then tap Send again.")
            if response.status != 200:
                raise ValueError(f"The local server returned HTTP {response.status}. Check Termux, then retry.")
            try:
                answer = json.loads(response.read())["choices"][0]["message"]["content"]
            except (ValueError, KeyError, IndexError, TypeError) as error:
                raise ValueError("The local server sent an unreadable reply. Try again.") from error
    finally:
        connection.close()

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("The model sent an empty reply. Try a shorter question.")
    return answer.strip()


FORECAST_API = "https://api.open-meteo.com/v1/forecast?"
CURRENT_FIELDS = {
    "current": "temperature_2m,weather_code,wind_speed_10m",
    "temperature_unit": "celsius",
    "wind_speed_unit": "mph",
}
WATCH_LOCATIONS = (
    ("Selkirk", 55.547756, -2.8406708, "Europe/London"),
    ("New York", 40.71, -74.01, "America/New_York"),
    ("Miami", 25.76, -80.19, "America/New_York"),
    ("São Paulo", -23.55, -46.63, "America/Sao_Paulo"),
    ("Cape Town", -33.92, 18.42, "Africa/Johannesburg"),
    ("Tokyo", 35.68, 139.69, "Asia/Tokyo"),
    ("Sydney", -33.87, 151.21, "Australia/Sydney"),
)

WEATHER_URL = FORECAST_API + urlencode({
    **CURRENT_FIELDS,
    "latitude": WATCH_LOCATIONS[0][1],
    "longitude": WATCH_LOCATIONS[0][2],
    "daily": (
        "weather_code,temperature_2m_min,temperature_2m_max,"
        "precipitation_probability_max"
    ),
    "timezone": WATCH_LOCATIONS[0][3],
    "forecast_days": 3,
})

GLOBAL_WATCH_URL = FORECAST_API + urlencode({
    **CURRENT_FIELDS,
    "latitude": ",".join(str(lat) for _, lat, _, _ in WATCH_LOCATIONS),
    "longitude": ",".join(str(lon) for _, _, lon, _ in WATCH_LOCATIONS),
    "timezone": ",".join(zone for _, _, _, zone in WATCH_LOCATIONS),
    "forecast_days": 1,
})


USGS_DAY_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson"


POLAR_URL = "https://www.ogimet.com/ultimos_synops.php?estado=Anta&fmt=txt&lang=en"
POLAR_STATIONS = (
    ("89664", "McMurdo"),
    ("89009", "Amundsen–Scott South Pole"),
    ("89606", "Vostok"),
)
SYNOP_REPORT = re.compile(
    r"^[ \t]*(\d{12})[ \t]+\S+[ \t]+(\d{5})[ \t]+AAXX[ \t]+"
    r"[0-9/]{5}[ \t]+\2[ \t]+([^\r\n]+"
    r"(?:\r?\n[ \t]+(?!\d{12}\b)[\d/][\d/ \t=]*)*)",
    re.MULTILINE,
)

WEATHER_CODES = {
    0: "Clear", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Freezing fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    56: "Light freezing drizzle", 57: "Heavy freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Light freezing rain", 67: "Heavy freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light rain showers", 81: "Rain showers", 82: "Heavy rain showers",
    85: "Light snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}


def fetch_source(url):
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    with urlopen(url, timeout=10, context=context) as response:
        return response.read()


def fetch_conditions(url):
    return json.loads(fetch_source(url))


def fetch_polar_monitor():
    bulletin = fetch_source(POLAR_URL).decode("utf-8", errors="replace")
    return format_polar_report(bulletin, datetime.now(timezone.utc))


def format_polar_report(bulletin, now):
    if "latest synop reports from antarctica" not in bulletin.lower():
        raise ValueError("Unexpected Antarctic SYNOP feed")

    station_ids = dict(POLAR_STATIONS)
    readings = {}
    for timestamp, station_id, message in SYNOP_REPORT.findall(bulletin):
        if station_id not in station_ids:
            continue
        observed_at = datetime.strptime(timestamp, "%Y%m%d%H%M").replace(tzinfo=timezone.utc)
        if observed_at > now + timedelta(minutes=5):
            continue
        groups = message.split("=", 1)[0].split()
        # Section 1 places air temperature after visibility and wind, with
        # an extra wind group when the two-digit wind speed overflows.
        temperature_index = 2
        if len(groups) > 2 and groups[1].endswith("99") and re.fullmatch(r"00\d{3}", groups[2]):
            temperature_index = 3
        temperature = None
        if len(groups) > temperature_index and re.fullmatch(r"1[01]\d{3}", groups[temperature_index]):
            group = groups[temperature_index]
            temperature = int(group[2:]) / 10
            if group[1] == "1":
                temperature = -temperature
        if station_id not in readings or observed_at > readings[station_id][0]:
            readings[station_id] = observed_at, temperature

    sections = []
    for station_id, name in POLAR_STATIONS:
        if station_id not in readings:
            sections.append(f"[b]{name}[/b]\nNo recent station report in the feed.")
            continue

        observed_at, temperature = readings[station_id]
        observed = observed_at.strftime("%d %b %Y · %H:%M UTC")
        air_temperature = (
            "Air temperature unavailable" if temperature is None
            else f"{temperature:.1f} °C"
        )
        age_note = " · older than 24 hours" if now - observed_at > timedelta(hours=24) else ""
        sections.append(f"[b]{name}[/b]\n{air_temperature}\n{observed}{age_note}")

    return "\n\n".join(sections)


def fetch_weather():
    return format_weather(fetch_conditions(WEATHER_URL))


def format_watch_weather(data):
    if not isinstance(data, list) or len(data) != len(WATCH_LOCATIONS):
        raise ValueError("Unexpected multi-location forecast response")
    sections = []
    for (name, _, _, _), report in zip(WATCH_LOCATIONS, data):
        try:
            local_time, conditions = format_current(report["current"])
        except (KeyError, TypeError, ValueError, OverflowError):
            sections.append(f"[b]{name}[/b] · Weather unavailable")
        else:
            sections.append(f"[b]{name}[/b] · {local_time} local time\n{conditions}")
    return "\n\n".join(sections)


def format_watch_earthquakes(data, now):
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise ValueError("Unexpected earthquake feed")
    features = data.get("features")
    if not isinstance(features, list):
        raise ValueError("Earthquake feed has no event list")

    events = {}
    for feature in features:
        if not isinstance(feature, dict):
            continue
        props = feature.get("properties")
        if not isinstance(props, dict):
            continue
        if props.get("type", "earthquake") != "earthquake":
            continue
        magnitude = props.get("mag")
        when_ms = props.get("time")
        if not isinstance(magnitude, (int, float)) or not 4.5 <= magnitude <= 12:
            continue
        if not isinstance(when_ms, int) or isinstance(when_ms, bool):
            continue
        try:
            when = datetime.fromtimestamp(when_ms / 1000, tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            continue
        if not now - timedelta(hours=24) <= when <= now:
            continue

        location = props.get("place")
        location = " ".join(location.split())[:180] if isinstance(location, str) else ""
        location = location or "Location not supplied"
        event_id = feature.get("id")
        key = event_id if isinstance(event_id, str) and event_id else (when, location, magnitude)
        events[key] = (when, magnitude, location)

    if not events:
        return ("No qualifying earthquake entries could be displayed."
                if features else "No magnitude 4.5+ events reported in this feed for the past day.")

    latest = sorted(events.values(), key=lambda event: event[0], reverse=True)
    rows = [f"Showing {min(len(latest), 8)} of {len(latest)} reported events, newest first."]
    for when, magnitude, location in latest[:8]:
        date_label = when.strftime("%d %b %H:%M UTC")
        rows.append(f"[b]M {magnitude:.1f}[/b] · {escape_markup(location)}\n{date_label}")
    return "\n\n".join(rows)


def fetch_global_watch():
    sources = (
        ("World earthquakes · past 24 h (USGS)",
         lambda: format_watch_earthquakes(fetch_conditions(USGS_DAY_URL), datetime.now(timezone.utc)),
         "Earthquake feed unavailable. Tap Refresh to retry."),
        ("Weather snapshots · selected cities (Open-Meteo)",
         lambda: format_watch_weather(fetch_conditions(GLOBAL_WATCH_URL)),
         "Weather feed unavailable. Tap Refresh to retry."),
        ("Antarctica · station reports (Ogimet)",
         fetch_polar_monitor,
         "Antarctic feed unavailable. Tap Refresh to retry."),
    )
    report = []
    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        pending = [pool.submit(fetch) for _, fetch, _ in sources]
        for (heading, _, unavailable), result in zip(sources, pending):
            try:
                body = result.result()
            except (OSError, HTTPException, ValueError, KeyError, TypeError, OverflowError):
                body = unavailable
            report.append(f"[b]{heading}[/b]\n{body}")

    checked_at = datetime.now(timezone.utc).strftime("%d %b %Y · %H:%M UTC")
    return f"Checked {checked_at}\n\n" + "\n\n".join(report)

def format_current(current):
    local_time = datetime.fromisoformat(current["time"]).strftime("%H:%M")
    condition = WEATHER_CODES.get(current["weather_code"], "Conditions unavailable")
    temperature = weather_value(current["temperature_2m"], "°C")
    wind = weather_value(current["wind_speed_10m"], " mph")
    return local_time, f"{condition} · {temperature}\nWind {wind}"


def format_weather(data):
    daily = data["daily"]
    local_time, conditions = format_current(data["current"])
    sections = [f"[b]Current conditions · {local_time} local time[/b]\n{conditions}"]

    if not daily["time"]:
        raise ValueError("Missing daily forecast")

    for day, code, low, high, precipitation in zip(
        daily["time"], daily["weather_code"], daily["temperature_2m_min"],
        daily["temperature_2m_max"], daily["precipitation_probability_max"],
        strict=True,
    ):
        day_label = date.fromisoformat(day).strftime("%a %d %b")
        condition = WEATHER_CODES.get(code, "Conditions unavailable")
        sections.append(
            f"[b]{day_label}[/b] · {condition}\n"
            f"Low {weather_value(low, '°C')} · High {weather_value(high, '°C')}\n"
            f"Peak chance of precipitation {weather_value(precipitation, '%')}"
        )

    return "\n\n".join(sections)


def weather_value(value, unit):
    return "Unavailable" if value is None else f"{value:.0f}{unit}"


def run_atlas_report(altitude_km, run_number):
    # Simplified two-body Earth orbital mechanics.
    earth_radius_km = 6371.0
    earth_mu = 398600.0  # km^3/s^2

    orbit_radius_km = earth_radius_km + altitude_km

    speed_km_s = sqrt(earth_mu / orbit_radius_km)
    escape_km_s = sqrt(2.0 * earth_mu / orbit_radius_km)
    period_min = tau * orbit_radius_km / speed_km_s / 60.0

    gravity_ms2 = (
        earth_mu / (orbit_radius_km ** 2)
    ) * 1000.0

    checked_at = datetime.now(timezone.utc).strftime(
        "%d %b %Y · %H:%M:%S UTC"
    )

    return (
        "[b]ATLAS AEROSPACE — ORBIT REPORT[/b]\n"
        f"Altitude: {altitude_km:,.2f} km\n"
        f"Orbital radius: {orbit_radius_km:,.2f} km\n\n"
        "[b]ORBITAL MECHANICS[/b]\n"
        f"Circular orbital speed: {speed_km_s:.3f} km/s\n"
        f"Orbital period: {period_min:,.2f} minutes\n"
        f"Escape velocity: {escape_km_s:.3f} km/s\n"
        f"Gravitational acceleration: {gravity_ms2:.4f} m/s²\n\n"
        "[b]MISSION NOTES[/b]\n"
        "Ideal circular orbit around a spherical Earth.\n"
        "Air resistance and orbital perturbations are ignored.\n"
        "Escape velocity is the ideal local escape speed.\n\n"
        f"Run {run_number} completed · {checked_at}"
    )



def run_elliptical_orbit_report(perigee_km, apogee_km):
    # Ideal two-body elliptical orbit around Earth.
    earth_radius_km = 6371.0
    earth_mu = 398600.0

    rp = earth_radius_km + perigee_km
    ra = earth_radius_km + apogee_km
    semi_major_axis = (rp + ra) / 2.0

    speed_perigee = sqrt(
        earth_mu * (2.0 / rp - 1.0 / semi_major_axis)
    )
    speed_apogee = sqrt(
        earth_mu * (2.0 / ra - 1.0 / semi_major_axis)
    )

    period_minutes = (
        tau * sqrt(semi_major_axis ** 3 / earth_mu) / 60.0
    )

    eccentricity = (ra - rp) / (ra + rp)

    return (
        "[b]ATLAS — ELLIPTICAL ORBIT REPORT[/b]\n"
        f"Perigee altitude: {perigee_km:,.1f} km\n"
        f"Apogee altitude: {apogee_km:,.1f} km\n"
        f"Semi-major axis: {semi_major_axis:,.1f} km\n"
        f"Orbital eccentricity: {eccentricity:.5f}\n\n"
        "[b]ORBITAL VELOCITIES[/b]\n"
        f"Perigee speed: {speed_perigee:.3f} km/s\n"
        f"Apogee speed: {speed_apogee:.3f} km/s\n"
        f"Orbital period: {period_minutes:,.2f} minutes\n\n"
        "Ideal two-body model. Atmospheric drag and orbital "
        "perturbations are ignored."
    )


def run_hohmann_transfer_report(start_altitude_km, target_altitude_km, isp_seconds=300.0):
    """Ideal two-body Hohmann transfer around Earth."""
    earth_radius_km = 6371.0
    earth_mu = 398600.0
    g0 = 9.80665

    values = (start_altitude_km, target_altitude_km, isp_seconds)
    if not all(isfinite(value) for value in values):
        raise ValueError("All inputs must be finite numbers.")

    if not (160 <= start_altitude_km <= 100000):
        raise ValueError("Starting altitude must be 160–100,000 km.")

    if not (160 <= target_altitude_km <= 100000):
        raise ValueError("Target altitude must be 160–100,000 km.")

    if start_altitude_km == target_altitude_km:
        raise ValueError("Choose two different orbital altitudes.")

    if not (100 <= isp_seconds <= 1000):
        raise ValueError("Specific impulse must be 100–1,000 seconds.")

    r1 = earth_radius_km + start_altitude_km
    r2 = earth_radius_km + target_altitude_km
    semi_major_axis = (r1 + r2) / 2.0

    initial_speed = sqrt(earth_mu / r1)
    target_speed = sqrt(earth_mu / r2)

    transfer_departure = sqrt(
        earth_mu * (2.0 / r1 - 1.0 / semi_major_axis)
    )
    transfer_arrival = sqrt(
        earth_mu * (2.0 / r2 - 1.0 / semi_major_axis)
    )

    departure_delta_v = abs(transfer_departure - initial_speed)
    arrival_delta_v = abs(target_speed - transfer_arrival)
    total_delta_v = departure_delta_v + arrival_delta_v

    transfer_minutes = (
        3.141592653589793
        * sqrt(semi_major_axis ** 3 / earth_mu)
        / 60.0
    )

    propellant_fraction = 1.0 - exp(
        -(total_delta_v * 1000.0) / (isp_seconds * g0)
    )

    return (
        "[b]ATLAS — HOHMANN TRANSFER REPORT[/b]\n"
        f"Starting orbit: {start_altitude_km:,.1f} km\n"
        f"Target orbit: {target_altitude_km:,.1f} km\n\n"
        "[b]MISSION DELTA-V[/b]\n"
        f"Departure: {departure_delta_v * 1000.0:.1f} m/s\n"
        f"Arrival: {arrival_delta_v * 1000.0:.1f} m/s\n"
        f"Total: {total_delta_v * 1000.0:.1f} m/s\n\n"
        f"Transfer time: {transfer_minutes:,.2f} minutes\n"
        f"Engine specific impulse: {isp_seconds:.0f} seconds\n"
        f"Ideal propellant fraction: {propellant_fraction * 100.0:.2f}%\n\n"
        "Ideal two-body Hohmann transfer. Atmospheric drag, "
        "gravity losses, finite engine burns and perturbations "
        "are ignored. Propellant fraction is an ideal mass fraction, "
        "not a vehicle-specific fuel estimate."
    )


def fetch_nvidia_lab():
    return """STARCORE NVIDIA AI LABORATORY

1. CUDA GPU COMPUTING
NVIDIA's platform for parallel computing and GPU acceleration.

2. NVIDIA JETSON EDGE AI
Compact computing platforms for robotics and real-world AI applications.

3. ISAAC ROBOTICS
Tools and technologies for robotics simulation and development.

4. AI SUPERCOMPUTING
Large-scale computing systems used to train and run advanced AI models.

5. LOCAL AI MODEL ACCELERATION
How compatible NVIDIA GPUs can accelerate local AI models.

STARCORE EDUCATIONAL MISSION
Learn the technology using free educational resources.

TECHNICAL STATUS
This is an educational laboratory. It does not execute CUDA
or access NVIDIA GPU hardware on this Android device.
"""


class ConditionsScreen(Screen):

    def __init__(self, name, heading, fetch_report, failure_message, go_back,
                 source="Forecast data by Open-Meteo (open-meteo.com)",
                 loading="Loading weather data…", action_label="Refresh",
                 back_label="Back to dashboard"):
        super().__init__(name=name)
        self.fetch_report = fetch_report
        self.failure_message = failure_message
        self.loading = loading
        self.action_label = action_label
        panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
        panel.add_widget(Label(
            text=heading, font_size="22sp", bold=True,
            color=(0, 0.875, 1, 1), size_hint_y=None, height=dp(48),
        ))

        self.report = Label(
            text="", markup=True, font_size="17sp",
            halign="left", valign="top", size_hint_y=None,
        )
        self.report.bind(
            width=lambda label, width: setattr(label, "text_size", (width, None)),
            texture_size=lambda label, size: setattr(label, "height", size[1]),
        )
        self.scroll = ScrollView(do_scroll_x=False)
        self.scroll.add_widget(self.report)
        panel.add_widget(self.scroll)

        panel.add_widget(Label(
            text=source,
            font_size="13sp", size_hint_y=None, height=dp(24),
        ))
        self.action = Button(text=action_label, size_hint_y=None, height=dp(48))
        self.action.bind(on_release=self.refresh)
        panel.add_widget(self.action)

        back = Button(text=back_label, size_hint_y=None, height=dp(48))
        back.bind(on_release=go_back)
        panel.add_widget(back)
        self.add_widget(panel)

    def on_pre_enter(self, *_):
        self.refresh()

    def refresh(self, *_):
        if self.action.disabled:
            return
        self.report.text = self.loading
        self.scroll.scroll_y = 1
        self.action.disabled = True
        Thread(target=self.request_report, daemon=True).start()

    def request_report(self):
        try:
            report = self.fetch_report()
            action = self.action_label
        except (OSError, HTTPException, ValueError, KeyError, TypeError):
            report = self.failure_message
            action = "Retry"
        Clock.schedule_once(lambda _: self.show_result(report, action))

    def show_result(self, report, action):
        self.report.text = report
        self.scroll.scroll_y = 1
        self.action.text = action
        self.action.disabled = False


class AtlasScreen(ConditionsScreen):

    def __init__(self, go_back):
        super().__init__(
            name="atlas",
            heading="ATLAS AEROSPACE",
            fetch_report=None,
            failure_message="",
            go_back=go_back,
            source="Offline educational estimate",
            action_label="Run Atlas",
            back_label="Back",
        )
        self.run_count = 0
        controls = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
        controls.add_widget(Label(text="Altitude (km)", font_size="16sp"))
        self.altitude = TextInput(
            text="400", multiline=False, input_type="number", font_size="18sp",
        )
        self.altitude.bind(on_text_validate=self.refresh)
        controls.add_widget(self.altitude)
        panel = self.scroll.parent
        panel.add_widget(controls, index=panel.children.index(self.scroll) + 1)
        orbit_box = BoxLayout(
            orientation="vertical", spacing=dp(6),
            size_hint_y=None, height=dp(184)
        )

        orbit_box.add_widget(Label(
            text="ELLIPTICAL ORBIT LABORATORY",
            size_hint_y=None, height=dp(30),
            font_size="16sp", bold=True
        ))

        orbit_row = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(42))
        self.perigee_input = TextInput(
            text="400", hint_text="Perigee km",
            multiline=False, input_type="number", font_size="16sp"
        )
        self.apogee_input = TextInput(
            text="2000", hint_text="Apogee km",
            multiline=False, input_type="number", font_size="16sp"
        )
        orbit_row.add_widget(self.perigee_input)
        orbit_row.add_widget(self.apogee_input)
        orbit_box.add_widget(orbit_row)

        preset_row = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(42))
        iss_button = Button(text="ISS · 400 km")
        iss_button.bind(on_release=lambda *_: self.set_orbit_preset(400))
        geo_button = Button(text="GEO · 35,786 km")
        geo_button.bind(on_release=lambda *_: self.set_orbit_preset(35786))
        preset_row.add_widget(iss_button)
        preset_row.add_widget(geo_button)
        orbit_box.add_widget(preset_row)

        elliptical_button = Button(
            text="Run Elliptical Orbit",
            size_hint_y=None, height=dp(42)
        )
        elliptical_button.bind(on_release=self.run_elliptical_orbit)
        orbit_box.add_widget(elliptical_button)

        panel.add_widget(
            orbit_box,
            index=panel.children.index(self.scroll) + 2
        )

        transfer_box = BoxLayout(
            orientation="vertical",
            spacing=dp(6),
            size_hint_y=None,
            height=dp(164)
        )
        transfer_box.add_widget(Label(
            text="HOHMANN TRANSFER LABORATORY",
            size_hint_y=None,
            height=dp(28),
            font_size="16sp",
            bold=True
        ))

        transfer_row = BoxLayout(
            spacing=dp(6),
            size_hint_y=None,
            height=dp(42)
        )
        self.transfer_start = TextInput(
            text="400",
            hint_text="Start km",
            multiline=False,
            input_type="number",
            font_size="15sp"
        )
        self.transfer_target = TextInput(
            text="35786",
            hint_text="Target km",
            multiline=False,
            input_type="number",
            font_size="15sp"
        )
        self.transfer_isp = TextInput(
            text="300",
            hint_text="Isp seconds",
            multiline=False,
            input_type="number",
            font_size="15sp"
        )
        transfer_row.add_widget(self.transfer_start)
        transfer_row.add_widget(self.transfer_target)
        transfer_row.add_widget(self.transfer_isp)
        transfer_box.add_widget(transfer_row)

        transfer_button = Button(
            text="Calculate Hohmann Transfer",
            size_hint_y=None,
            height=dp(42)
        )
        transfer_button.bind(on_release=self.run_hohmann_transfer)
        transfer_box.add_widget(transfer_button)

        panel.add_widget(
            transfer_box,
            index=panel.children.index(self.scroll) + 3
        )

        interplanetary_button = Button(
            text="ATLAS 4.0 - INTERPLANETARY MISSIONS",
            size_hint_y=None,
            height=dp(52)
        )
        interplanetary_button.bind(
            on_release=self.open_interplanetary
        )
        panel.add_widget(
            interplanetary_button,
            index=panel.children.index(self.scroll) + 4
        )



    def on_pre_enter(self, *_):
        if self.run_count == 0:
            self.report.text = "Enter an altitude in kilometres, then tap Run Atlas."

    def refresh(self, *_):
        self.altitude.focus = False
        try:
            altitude_km = float(self.altitude.text.strip().replace(",", "."))
        except ValueError:
            altitude_km = float("nan")
        if not isfinite(altitude_km) or not 160 <= altitude_km <= 100_000:
            self.show_result(
                "Enter an altitude from 160 to 100,000 km, then tap Run Atlas.",
                self.action_label,
            )
            return
        self.run_count += 1
        self.show_result(run_atlas_report(altitude_km, self.run_count), self.action_label)



    def set_orbit_preset(self, altitude_km):
        self.altitude.text = str(altitude_km)
        self.refresh()

    def run_elliptical_orbit(self, *_):
        try:
            perigee = float(self.perigee_input.text.strip().replace(",", "."))
            apogee = float(self.apogee_input.text.strip().replace(",", "."))
        except ValueError:
            self.show_result(
                "Enter valid numerical perigee and apogee altitudes.",
                self.action_label
            )
            return

        if not (
            isfinite(perigee) and isfinite(apogee)
            and 160 <= perigee < apogee <= 100000
        ):
            self.show_result(
                "Perigee must be at least 160 km. "
                "Apogee must be higher than perigee and no more than 100,000 km.",
                self.action_label
            )
            return

        self.run_count += 1
        report = run_elliptical_orbit_report(perigee, apogee)
        self.show_result(report, self.action_label)

    def run_hohmann_transfer(self, *_):
        try:
            start = float(self.transfer_start.text.strip().replace(",", "."))
            target = float(self.transfer_target.text.strip().replace(",", "."))
            isp = float(self.transfer_isp.text.strip().replace(",", "."))
            report = run_hohmann_transfer_report(start, target, isp)
        except (ValueError, OverflowError) as error:
            self.show_result(
                f"Check the transfer inputs: {error}",
                self.action_label
            )
            return

        self.run_count += 1
        self.show_result(report, self.action_label)


    def open_interplanetary(self, *_):
        self.manager.current = "atlas_interplanetary"




def run_interplanetary_transfer_report(destination):
    """Ideal heliocentric Hohmann transfer from Earth's circular orbit."""

    planets = {
        "mercury": 0.387098,
        "venus": 0.723332,
        "mars": 1.523679,
        "jupiter": 5.2044,
        "saturn": 9.5826,
    }

    name = destination.strip().lower()

    if name not in planets:
        raise ValueError(
            "Choose Mercury, Venus, Mars, Jupiter or Saturn."
        )

    au_km = 149597870.7
    mu_sun = 1.32712440018e11
    seconds_per_day = 86400.0

    earth_radius = au_km
    target_radius = planets[name] * au_km

    transfer_axis = (earth_radius + target_radius) / 2.0

    earth_speed = sqrt(mu_sun / earth_radius)
    target_speed = sqrt(mu_sun / target_radius)

    transfer_departure = sqrt(
        mu_sun * (2.0 / earth_radius - 1.0 / transfer_axis)
    )

    transfer_arrival = sqrt(
        mu_sun * (2.0 / target_radius - 1.0 / transfer_axis)
    )

    departure_dv = abs(transfer_departure - earth_speed)
    arrival_dv = abs(target_speed - transfer_arrival)

    transfer_seconds = (tau / 2.0) * sqrt(
        transfer_axis ** 3 / mu_sun
    )

    transfer_days = transfer_seconds / seconds_per_day
    total_dv = departure_dv + arrival_dv

    direction = "outbound" if target_radius > earth_radius else "inbound"

    return (
        f"INTERPLANETARY HOHMANN TRANSFER\n"
        f"Destination: {name.title()}\n"
        f"Transfer direction: {direction}\n\n"
        f"EARTH ORBIT\n"
        f"Earth orbital speed: {earth_speed:.3f} km/s\n"
        f"Transfer departure speed: {transfer_departure:.3f} km/s\n"
        f"Departure delta-v: {departure_dv:.3f} km/s\n\n"
        f"DESTINATION ORBIT\n"
        f"Planet orbital speed: {target_speed:.3f} km/s\n"
        f"Transfer arrival speed: {transfer_arrival:.3f} km/s\n"
        f"Arrival delta-v: {arrival_dv:.3f} km/s\n\n"
        f"MISSION SUMMARY\n"
        f"Total heliocentric delta-v: {total_dv:.3f} km/s\n"
        f"Transfer time: {transfer_days:.2f} days\n"
        f"Transfer time: {transfer_days / 365.25:.3f} years\n"
        f"Transfer orbit semi-major axis: "
        f"{transfer_axis / au_km:.4f} AU\n\n"
        f"SCIENTIFIC LIMITATIONS\n"
        f"Ideal circular planetary orbits and impulsive burns.\n"
        f"Delta-v values are relative to solar orbital motion.\n"
        f"Does not include Earth launch, planetary capture,\n"
        f"inclination changes, eccentricity or gravity losses.\n"
        f"Transfer time is not a launch-window prediction."
    )


class AtlasInterplanetaryScreen(Screen):

    def __init__(self, go_back):
        super().__init__(name="atlas_interplanetary")
        self.go_back = go_back

        panel = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        heading = Label(
            text="[b]ATLAS 4.0 - INTERPLANETARY MISSION LAB[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(55)
        )
        panel.add_widget(heading)

        scroll = ScrollView()

        content = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(5),
            size_hint_y=None
        )
        content.bind(minimum_height=content.setter("height"))

        introduction = Label(
            text=(
                "SOLAR SYSTEM TRANSFER SIMULATOR\n"
                "Calculate ideal Hohmann transfers from Earth "
                "to other planets.\n"
                "Select a destination or compare several missions."
            ),
            size_hint_y=None,
            height=dp(105),
            halign="left",
            valign="middle"
        )
        introduction.bind(
            width=lambda instance, value: setattr(
                instance, "text_size", (value, None)
            )
        )
        content.add_widget(introduction)

        destinations = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]

        grid = GridLayout(
            cols=2,
            spacing=dp(7),
            size_hint_y=None
        )
        grid.bind(minimum_height=grid.setter("height"))

        for destination in destinations:
            button = Button(
                text=destination.upper(),
                size_hint_y=None,
                height=dp(50)
            )
            button.bind(
                on_release=lambda instance, name=destination:
                self.show_destination(name)
            )
            grid.add_widget(button)

        content.add_widget(grid)

        compare = Button(
            text="COMPARE PLANETARY MISSIONS",
            size_hint_y=None,
            height=dp(52)
        )
        compare.bind(on_release=self.compare_missions)
        content.add_widget(compare)

        self.output = TextInput(
            text="Select a destination to calculate its transfer.",
            readonly=True,
            multiline=True,
            size_hint_y=None,
            height=dp(330),
            font_size=dp(14)
        )
        content.add_widget(self.output)

        scroll.add_widget(content)
        panel.add_widget(scroll)

        back = Button(
            text="BACK TO ATLAS",
            size_hint_y=None,
            height=dp(50)
        )
        back.bind(on_release=go_back)
        panel.add_widget(back)

        self.add_widget(panel)

    def show_destination(self, destination):
        try:
            self.output.text = run_interplanetary_transfer_report(
                destination
            )
        except (ValueError, OverflowError) as error:
            self.output.text = str(error)

    def compare_missions(self, *_):
        results = []
        for destination in ("Venus", "Mars", "Jupiter", "Saturn"):
            report = run_interplanetary_transfer_report(destination)
            lines = report.splitlines()
            summary = [
                line for line in lines
                if "Total heliocentric delta-v:" in line
                or "Transfer time:" in line
            ]
            results.append(
                destination.upper() + "\n" + "\n".join(summary)
            )

        self.output.text = (
            "EARTH DEPARTURE - PLANET COMPARISON\n\n"
            + "\n\n".join(results)
            + "\n\nIdealised solar-orbit calculations only."
        )



class AssistantScreen(Screen):

    def __init__(self, go_back):
        super().__init__(name="assistant")
        self.history = []
        panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
        panel.add_widget(Label(
            text="AI ASSISTANT", font_size="22sp", bold=True,
            color=(0, 0.875, 1, 1), size_hint_y=None, height=dp(44),
        ))

        self.transcript = GridLayout(cols=1, spacing=dp(16), size_hint_y=None)
        self.transcript.bind(minimum_height=self.transcript.setter("height"))
        self.scroll = ScrollView(do_scroll_x=False)
        self.scroll.add_widget(self.transcript)
        panel.add_widget(self.scroll)

        navigation = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        back = Button(text="Dashboard")
        back.bind(on_release=go_back)
        self.clear_button = Button(text="New chat")
        self.clear_button.bind(on_release=self.clear_chat)
        navigation.add_widget(back)
        navigation.add_widget(self.clear_button)
        panel.add_widget(navigation)

        composer = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        self.question = TextInput(
            hint_text="Ask STARCORE…", multiline=False, font_size="17sp",
        )
        self.question.bind(on_text_validate=self.send_question)
        self.send_button = Button(text="Send", size_hint_x=None, width=dp(76))
        self.send_button.bind(on_release=self.send_question)
        composer.add_widget(self.question)
        composer.add_widget(self.send_button)
        panel.add_widget(composer)
        self.add_widget(panel)
        self.show_chat()

    def on_pre_enter(self, *_):
        self.previous_softinput_mode = Window.softinput_mode
        Window.softinput_mode = "pan"

    def on_pre_leave(self, *_):
        self.question.focus = False
        Window.softinput_mode = self.previous_softinput_mode

    def show_chat(self, status=""):
        lines = []
        for question, answer in self.history:
            lines.extend((f"You\n{question}", f"STARCORE\n{answer}"))
        if status:
            lines.append(status)
        if not lines:
            lines.append("Start llama-server in Termux, then ask a question here. Replies run on this phone.")
        self.transcript.clear_widgets()
        for line in lines:
            label = Label(
                text=line, font_size="17sp", halign="left", valign="top", size_hint_y=None,
            )
            label.bind(
                width=lambda widget, width: setattr(widget, "text_size", (width, None)),
                texture_size=lambda widget, size: setattr(widget, "height", size[1]),
            )
            self.transcript.add_widget(label)
        self.scroll.scroll_y = 0 if self.history or status else 1

    def clear_chat(self, *_):
        self.history.clear()
        self.question.text = ""
        self.show_chat()

    def send_question(self, *_):
        question = self.question.text.strip()
        if not question or self.send_button.disabled:
            return
        self.question.focus = False
        if len(question) > 1200:
            self.show_chat("Please shorten your question to 1,200 characters or fewer.")
            return
        self.question.disabled = True
        self.send_button.disabled = True
        self.clear_button.disabled = True
        self.show_chat(f"You\n{question}\n\nSTARCORE is thinking…")
        Thread(target=self.request_answer, args=(self.history[-2:], question), daemon=True).start()

    def request_answer(self, history, question):
        answer = None
        status = ""
        try:
            answer = ask_local_ai(history, question)
        except TimeoutError:
            status = "The local model took too long. Try a shorter question."
        except (OSError, HTTPException):
            status = "Can’t reach the AI. Start llama-server in Termux on port 8080, then tap Send."
        except ValueError as error:
            status = str(error)
        Clock.schedule_once(lambda _: self.finish_question(question, answer, status))

    def finish_question(self, question, answer, status):
        if answer is not None:
            self.history.append((question, answer))
            self.history = self.history[-6:]
            self.question.text = ""
        self.question.disabled = False
        self.send_button.disabled = False
        self.clear_button.disabled = False
        self.show_chat(status)


from future_developments import make_future_developments_screen, make_space_hub_screen
from nuclear_fission import make_fission_screen
from modules.mars_lab import (
    MARS_FACTS,
    QUIZ,
    mars_weight,
    mars_travel_time,
    oxygen_requirement,
    solar_power,
    impact_energy,
)
from modules.robotics_lab import RoboticsLabScreen
from modules.robotics_arm import RoboticsArmScreen
from modules.mobile_robot import MobileRobotScreen
from modules.time_dilation_lab import TimeDilationLab
from modules.new_horizons_lab import NewHorizonsLabScreen


class MarsLabScreen(Screen):

    def __init__(self, go_back):
        super().__init__(name="mars_lab")

        panel = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8),
        )

        panel.add_widget(Label(
            text="MARS RESEARCH LABORATORY",
            font_size="21sp",
            bold=True,
            color=(0, 0.875, 1, 1),
            size_hint_y=None,
            height=dp(48),
        ))

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter("height"))

        facts = "\n".join(
            f"[b]{key}:[/b] {value}"
            for key, value in MARS_FACTS.items()
        )

        research = Label(
            text=f"[b]MARS RESEARCH DATABASE[/b]\n\n{facts}",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        research.bind(
            width=lambda widget, width:
                setattr(widget, "text_size", (width, None)),
            texture_size=lambda widget, size:
                setattr(widget, "height", size[1]),
        )
        content.add_widget(research)

        content.add_widget(Label(
            text="[b]RESEARCH CALCULATORS[/b]",
            markup=True,
            size_hint_y=None,
            height=dp(38),
        ))

        self.fields = {}

        field_data = [
            ("earth_weight", "Earth weight (kg)", "70"),
            ("distance", "Distance (km)", "1000000"),
            ("speed", "Speed (km/s)", "10"),
            ("crew", "Crew size", "4"),
            ("days", "Mission days", "30"),
            ("area", "Solar area (m2)", "20"),
            ("efficiency", "Efficiency", "0.22"),
            ("dust", "Dust factor", "0.75"),
            ("mass", "Impact mass (kg)", "1000"),
            ("velocity", "Impact speed (km/s)", "15"),
            ("quiz_answer", "Quiz answer (1-4)", "1"),
        ]

        for key, label_text, default in field_data:
            row = BoxLayout(
                size_hint_y=None,
                height=dp(46),
                spacing=dp(6),
            )

            row.add_widget(Label(
                text=label_text,
                font_size="13sp",
                size_hint_x=0.48,
            ))

            field = TextInput(
                text=default,
                multiline=False,
                input_type="number",
                font_size="16sp",
            )

            row.add_widget(field)
            content.add_widget(row)
            self.fields[key] = field

        self.result = Label(
            text="Select a calculator to begin.",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        self.result.bind(
            width=lambda widget, width:
                setattr(widget, "text_size", (width, None)),
            texture_size=lambda widget, size:
                setattr(widget, "height", size[1]),
        )
        content.add_widget(self.result)

        buttons = [
            ("MARS GRAVITY", self.calculate_weight),
            ("TRAVEL TIME", self.calculate_travel),
            ("OXYGEN", self.calculate_oxygen),
            ("SOLAR POWER", self.calculate_solar),
            ("IMPACT PHYSICS", self.calculate_impact),
            ("KNOWLEDGE TEST", self.knowledge_test),
        ]

        grid = GridLayout(
            cols=2,
            spacing=dp(7),
            size_hint_y=None,
        )
        grid.bind(minimum_height=grid.setter("height"))

        for title, callback in buttons:
            button = Button(
                text=title,
                size_hint_y=None,
                height=dp(52),
            )
            button.bind(on_release=callback)
            grid.add_widget(button)

        content.add_widget(grid)

        scroll.add_widget(content)
        panel.add_widget(scroll)

        back = Button(
            text="BACK TO STARCORE",
            size_hint_y=None,
            height=dp(50),
        )
        back.bind(on_release=go_back)
        panel.add_widget(back)

        self.add_widget(panel)

        self.quiz_index = 0
        self.quiz_score = 0
        self.quiz_active = False

    def value(self, key):
        return float(self.fields[key].text.strip())

    def show_result(self, message):
        self.result.text = message

    def calculate_weight(self, *_):
        try:
            result = mars_weight(self.value("earth_weight"))
            self.show_result(
                f"[b]MARS GRAVITY RESULT[/b]\n"
                f"Equivalent scale reading: {result:.2f} kg\n"
                "Your mass does not change."
            )
        except (ValueError, OverflowError) as error:
            self.show_result(str(error))

    def calculate_travel(self, *_):
        try:
            result = mars_travel_time(
                self.value("distance"),
                self.value("speed"),
            )
            self.show_result(
                f"[b]TRAVEL ESTIMATE[/b]\n"
                f"{result:.2f} days\n"
                "Simplified constant-speed calculation."
            )
        except (ValueError, OverflowError) as error:
            self.show_result(str(error))

    def calculate_oxygen(self, *_):
        try:
            result = oxygen_requirement(
                int(self.value("crew")),
                self.value("days"),
            )
            self.show_result(
                f"[b]HABITAT OXYGEN ESTIMATE[/b]\n"
                f"{result:,.0f} litres"
            )
        except (ValueError, OverflowError) as error:
            self.show_result(str(error))

    def calculate_solar(self, *_):
        try:
            result = solar_power(
                self.value("area"),
                self.value("efficiency"),
                self.value("dust"),
            )
            self.show_result(
                f"[b]MARS SOLAR POWER[/b]\n"
                f"Estimated output: {result:,.2f} watts"
            )
        except (ValueError, OverflowError) as error:
            self.show_result(str(error))

    def calculate_impact(self, *_):
        try:
            result = impact_energy(
                self.value("mass"),
                self.value("velocity"),
            )
            self.show_result(
                f"[b]IMPACT ENERGY[/b]\n"
                f"{result:.3e} joules\n"
                "Hypothetical physics simulation."
            )
        except (ValueError, OverflowError) as error:
            self.show_result(str(error))

    def knowledge_test(self, *_):
        if not self.quiz_active:
            self.quiz_active = True
            self.quiz_index = 0
            self.quiz_score = 0
            self.show_question()
            return

        try:
            answer = int(self.value("quiz_answer"))
            if answer not in (1, 2, 3, 4):
                raise ValueError("Enter an answer from 1 to 4.")

            question, choices, correct = QUIZ[self.quiz_index]

            if answer == correct:
                self.quiz_score += 1
                feedback = "Correct!"
            else:
                feedback = (
                    f"Incorrect. Answer: "
                    f"{choices[correct - 1]}"
                )

            self.quiz_index += 1

            if self.quiz_index >= len(QUIZ):
                self.quiz_active = False
                self.show_result(
                    f"[b]TEST COMPLETE[/b]\n"
                    f"{feedback}\n"
                    f"FINAL SCORE: {self.quiz_score}/{len(QUIZ)}"
                )
            else:
                self.show_question(feedback)

        except (ValueError, OverflowError) as error:
            self.show_result(str(error))

    def show_question(self, feedback=""):
        question, choices, _ = QUIZ[self.quiz_index]

        options = "\n".join(
            f"{index}. {choice}"
            for index, choice in enumerate(choices, 1)
        )

        self.show_result(
            f"[b]MARS KNOWLEDGE TEST[/b]\n"
            f"Question {self.quiz_index + 1}/{len(QUIZ)}\n"
            f"{feedback}\n\n"
            f"{question}\n\n{options}\n\n"
            "Enter your answer above and tap KNOWLEDGE TEST."
        )



class StarcoreAndroid(App):

    def build(self):
        self.title = "STARCORE"
        self.atlas_return_screen = "dashboard"
        screens = ScreenManager()
        dashboard = Screen(name="dashboard")
        root = BoxLayout(orientation="vertical", padding=15, spacing=12)

        with root.canvas.before:
            Color(0.015, 0.035, 0.09, 1)
            self.background = Rectangle(pos=root.pos, size=root.size)

        root.bind(pos=self.update_background, size=self.update_background)

        root.add_widget(Label(
            text="[b]STARCORE[/b]\n[color=00DFFF]AI SYSTEM[/color]",
            markup=True, font_size=30, size_hint_y=None, height=110,
        ))

        self.status = Label(
            text="SYSTEM STATUS: ONLINE", color=(0, 1, 0.7, 1),
            font_size=18, size_hint_y=None, height=55,
        )
        root.add_widget(self.status)

        scroll = ScrollView(do_scroll_x=False)
        grid = GridLayout(cols=2, spacing=12, padding=5, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        buttons = [
            ("MARS LAB", "Mars Research Laboratory selected"),
            ("AI ASSISTANT", "AI Assistant selected"),
            ("GLOBAL WATCH", "Global Watch module selected"),
            ("WEATHER", "Weather Intelligence selected"),
            ("SPACE HUB", "Space Hub selected"),
            ("ATLAS", "ATLAS Aerospace selected"),
            ("NUCLEAR FISSION", "Nuclear Fission selected"),
            ("ROBOTICS LAB", "Robotics laboratory selected"),
            ("ROBOTIC ARMS", "Robotic Arms simulator selected"),
            ("MOBILE ROBOT", "Autonomous mobile robot selected"),
            ("POLAR MONITOR", "Polar monitoring selected"),
            ("NVIDIA AI LAB", "NVIDIA AI Laboratory selected"),
            ("TIME DILATION", "Time Dilation Laboratory selected"),
        ("NEW HORIZONS", "New Horizons Mission Laboratory selected"),
            ("FUTURE\nDEVELOPMENTS", "Future Developments selected"),
            ("TEST STARCORE", "STARCORE interface is working!"),
        ]

        for name, message in buttons:
            button = Button(
                text=name, font_size=16, bold=True, halign="center",
                background_normal="", background_color=(0, 0.45, 0.65, 1),
                color=(1, 1, 1, 1), size_hint_y=None, height=110,
            )
            button.bind(
                on_release=lambda _, title=name, msg=message: self.open_module(title, msg)
            )
            grid.add_widget(button)

        scroll.add_widget(grid)
        root.add_widget(scroll)
        root.add_widget(Label(
            text="STARCORE DEVELOPMENT BUILD  |  v0.1",
            font_size=12, size_hint_y=None, height=35,
        ))
        dashboard.add_widget(root)
        screens.add_widget(dashboard)

        details = Screen(name="details")
        panel = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(12))
        self.detail_title = Label(
            font_size="22sp", bold=True, color=(0, 0.875, 1, 1),
            size_hint_y=None, height=dp(56),
        )
        panel.add_widget(self.detail_title)

        self.detail_message = Label(font_size="18sp", halign="center", valign="middle")
        self.detail_message.bind(size=self.detail_message.setter("text_size"))
        panel.add_widget(self.detail_message)

        back = Button(text="Back to dashboard", size_hint_y=None, height=dp(56))
        back.bind(on_release=self.show_dashboard)
        panel.add_widget(back)

        details.add_widget(panel)
        screens.add_widget(details)
        screens.add_widget(AssistantScreen(go_back=self.show_dashboard))
        screens.add_widget(ConditionsScreen(
            name="weather",
            heading="WEATHER · SELKIRK",
            fetch_report=fetch_weather,
            failure_message="Couldn’t load the Selkirk forecast. Check your connection and tap Retry.",
            go_back=self.show_dashboard,
        ))
        screens.add_widget(ConditionsScreen(
            name="global_watch",
            heading="GLOBAL WATCH",
            fetch_report=fetch_global_watch,
            failure_message="Couldn’t load Global Watch. Check your connection and tap Retry.",
            go_back=self.show_dashboard,
            source="On-demand data · not an emergency alert service",
            loading="Checking Global Watch…",
        ))
        screens.add_widget(ConditionsScreen(
            name="polar_monitor",
            heading="POLAR MONITOR",
            fetch_report=fetch_polar_monitor,
            failure_message="Couldn’t load station observations. Tap Retry to try again.",
            go_back=self.show_dashboard,
            source="Station observations via Ogimet (ogimet.com)",
            loading="Loading station observations…",
        ))
        screens.add_widget(
    MarsLabScreen(go_back=self.show_dashboard)
        )
        screens.add_widget(ConditionsScreen(
            name="nvidia_lab",
            heading="NVIDIA AI LABORATORY",
            fetch_report=fetch_nvidia_lab,
            failure_message="Could not load the NVIDIA laboratory.",
            go_back=self.show_dashboard,
            source="STARCORE educational module · no paid hardware required",
            loading="Loading NVIDIA AI Laboratory…",
        ))
        screens.add_widget(RoboticsLabScreen(go_back=self.show_dashboard))
        screens.add_widget(RoboticsArmScreen(go_back=self.show_dashboard))
        screens.add_widget(MobileRobotScreen(go_back=self.show_dashboard))
        screens.add_widget(TimeDilationLab(go_back=self.show_dashboard))
        screens.add_widget(NewHorizonsLabScreen(go_back=self.show_dashboard))
        screens.add_widget(AtlasScreen(go_back=self.show_atlas_menu))
        screens.add_widget(
            AtlasInterplanetaryScreen(
                go_back=lambda *_: setattr(self.root, "current", "atlas")
            )
        )
        screens.add_widget(make_fission_screen(go_back=self.show_dashboard))
        screens.add_widget(make_future_developments_screen(go_back=self.show_dashboard))
        screens.add_widget(make_space_hub_screen(
            go_back=self.show_dashboard, open_atlas=self.open_atlas,
        ))
        return screens

    def update_background(self, instance, value):
        self.background.pos = instance.pos
        self.background.size = instance.size

    def open_module(self, title, message):
        self.status.text = message
        if title == "ATLAS":
            self.open_atlas()
            return
        screens = {
            "MARS LAB": "mars_lab",
            "AI ASSISTANT": "assistant",
            "WEATHER": "weather",
            "GLOBAL WATCH": "global_watch",
            "POLAR MONITOR": "polar_monitor",
            "NVIDIA AI LAB": "nvidia_lab",
            "TIME DILATION": "time_dilation",
            "NEW HORIZONS": "new_horizons_lab",
            "SPACE HUB": "space_hub",
            "NUCLEAR FISSION": "nuclear_fission",
            "ROBOTICS LAB": "robotics_lab",
            "ROBOTIC ARMS": "robotics_arm",
            "MOBILE ROBOT": "mobile_robot",
            "FUTURE\nDEVELOPMENTS": "future_developments",
        }
        if title in screens:
            self.root.current = screens[title]
            return

        self.detail_title.text = title
        self.detail_message.text = message
        self.root.current = "details"

    def show_dashboard(self, button):
        self.root.current = "dashboard"

    def open_atlas(self, *_):
        self.atlas_return_screen = self.root.current
        self.root.current = "atlas"

    def show_atlas_menu(self, *_):
        self.root.current = self.atlas_return_screen


if __name__ == "__main__":
    StarcoreAndroid().run()

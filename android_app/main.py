import json
import ssl
from datetime import date, datetime
from http.client import HTTPException
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import certifi
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView


WEATHER_URL = "https://api.open-meteo.com/v1/forecast?" + urlencode({
    "latitude": 55.547756,
    "longitude": -2.8406708,
    "current": "temperature_2m,weather_code,wind_speed_10m",
    "daily": (
        "weather_code,temperature_2m_min,temperature_2m_max,"
        "precipitation_probability_max"
    ),
    "timezone": "Europe/London",
    "forecast_days": 3,
    "temperature_unit": "celsius",
    "wind_speed_unit": "mph",
})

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


def fetch_weather():
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    with urlopen(WEATHER_URL, timeout=10, context=context) as response:
        return format_weather(json.load(response))


def format_weather(data):
    current = data["current"]
    daily = data["daily"]
    local_time = datetime.fromisoformat(current["time"]).strftime("%H:%M")
    condition = WEATHER_CODES.get(current["weather_code"], "Conditions unavailable")
    sections = [
        f"[b]Current conditions · {local_time} local time[/b]\n"
        f"{condition} · {weather_value(current['temperature_2m'], '°C')}\n"
        f"Wind {weather_value(current['wind_speed_10m'], ' mph')}",
    ]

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


class StarcoreAndroid(App):

    def build(self):
        self.title = "STARCORE"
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
            ("AI ASSISTANT", "Assistant interface ready"),
            ("GLOBAL WATCH", "Global Watch module selected"),
            ("WEATHER", "Weather Intelligence selected"),
            ("ATLAS", "ATLAS Aerospace selected"),
            ("POLAR MONITOR", "Polar monitoring selected"),
            ("TEST STARCORE", "STARCORE interface is working!"),
        ]

        for name, message in buttons:
            button = Button(
                text=name, font_size=16, bold=True,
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
        screens.add_widget(self.build_weather_screen())
        return screens

    def build_weather_screen(self):
        screen = Screen(name="weather")
        panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
        panel.add_widget(Label(
            text="WEATHER · SELKIRK", font_size="22sp", bold=True,
            color=(0, 0.875, 1, 1), size_hint_y=None, height=dp(48),
        ))

        self.weather_report = Label(
            text="", markup=True, font_size="17sp",
            halign="left", valign="top", size_hint_y=None,
        )
        self.weather_report.bind(
            width=lambda label, width: setattr(label, "text_size", (width, None)),
            texture_size=lambda label, size: setattr(label, "height", size[1]),
        )
        scroll = ScrollView(do_scroll_x=False)
        scroll.add_widget(self.weather_report)
        panel.add_widget(scroll)

        panel.add_widget(Label(
            text="Forecast data by Open-Meteo (open-meteo.com)",
            font_size="13sp",
            size_hint_y=None, height=dp(24),
        ))
        self.weather_action = Button(text="Refresh", size_hint_y=None, height=dp(48))
        self.weather_action.bind(on_release=self.load_weather)
        panel.add_widget(self.weather_action)

        back = Button(text="Back to dashboard", size_hint_y=None, height=dp(48))
        back.bind(on_release=self.show_dashboard)
        panel.add_widget(back)
        screen.add_widget(panel)
        return screen

    def load_weather(self, *_):
        if self.weather_action.disabled:
            return
        self.weather_report.text = "Loading forecast…"
        self.weather_report.parent.scroll_y = 1
        self.weather_action.disabled = True
        Thread(target=self.request_weather, daemon=True).start()

    def request_weather(self):
        try:
            report = fetch_weather()
            action = "Refresh"
        except (OSError, HTTPException, ValueError, KeyError, TypeError):
            report = "Couldn’t load the Selkirk forecast. Check your internet connection and tap Retry."
            action = "Retry"
        Clock.schedule_once(lambda _: self.show_weather_result(report, action))

    def show_weather_result(self, report, action):
        self.weather_report.text = report
        self.weather_report.parent.scroll_y = 1
        self.weather_action.text = action
        self.weather_action.disabled = False

    def update_background(self, instance, value):
        self.background.pos = instance.pos
        self.background.size = instance.size

    def open_module(self, title, message):
        self.status.text = message
        if title == "WEATHER":
            self.root.current = "weather"
            self.load_weather()
            return

        self.detail_title.text = title
        self.detail_message.text = message
        self.root.current = "details"

    def show_dashboard(self, button):
        self.root.current = "dashboard"


if __name__ == "__main__":
    StarcoreAndroid().run()

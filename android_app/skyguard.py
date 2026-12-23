"""STARCORE SKYGUARD: live geomagnetic monitoring."""

import json
import ssl
import certifi
from datetime import datetime, timezone
from urllib.request import urlopen

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.utils import escape_markup

Kp_URL = "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json"


def fetch_kp():
    context = ssl.create_default_context(cafile=certifi.where())
    with urlopen(Kp_URL, timeout=15, context=context) as response:
        data = json.loads(response.read().decode("utf-8"))

    if not isinstance(data, list) or not data:
        raise ValueError("NOAA returned an empty or unexpected Kp feed.")

    rows = []
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            value = float(item.get("kp_index", item.get("Kp")))
            stamp = str(item.get("time_tag", ""))
            if 0 <= value <= 9 and stamp:
                rows.append((stamp, value))
        except (TypeError, ValueError):
            continue

    if not rows:
        raise ValueError("No valid Kp observations were found.")

    return rows[-1]


def storm_description(kp):
    if kp >= 9:
        return "G5 · Extreme geomagnetic storm"
    if kp >= 8:
        return "G4 · Severe geomagnetic storm"
    if kp >= 7:
        return "G3 · Strong geomagnetic storm"
    if kp >= 6:
        return "G2 · Moderate geomagnetic storm"
    if kp >= 5:
        return "G1 · Minor geomagnetic storm"
    return "Below NOAA G1 storm threshold"


def make_skyguard_screen(go_back):
    screen = Screen(name="skyguard_monitor")
    panel = BoxLayout(
        orientation="vertical",
        padding=dp(14),
        spacing=dp(9),
    )

    title = Label(
        text="[b]STARCORE SKYGUARD[/b]",
        markup=True,
        font_size="23sp",
        color=(0, 0.85, 1, 1),
        size_hint_y=None,
        height=dp(42),
    )
    panel.add_widget(title)

    subtitle = Label(
        text="Solar and geomagnetic monitoring",
        font_size="14sp",
        size_hint_y=None,
        height=dp(28),
    )
    panel.add_widget(subtitle)

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(
        orientation="vertical",
        spacing=dp(12),
        size_hint_y=None,
        padding=dp(8),
    )
    content.bind(minimum_height=content.setter("height"))

    status = Label(
        text="Ready to retrieve live NOAA observations.",
        markup=True,
        size_hint_y=None,
        height=dp(65),
        halign="left",
        valign="middle",
    )
    status.bind(size=lambda obj, size: setattr(obj, "text_size", size))
    content.add_widget(status)

    kp_label = Label(
        text="Planetary Kp: awaiting data",
        font_size="21sp",
        size_hint_y=None,
        height=dp(55),
        color=(0, 0.85, 1, 1),
    )
    content.add_widget(kp_label)

    storm_label = Label(
        text="Storm classification: not yet available",
        font_size="16sp",
        size_hint_y=None,
        height=dp(65),
    )
    content.add_widget(storm_label)

    explanation = Label(
        text=(
            "Kp measures disturbances in Earth's magnetic field. "
            "NOAA classifies G1 storms from Kp 5, G2 from 6, "
            "G3 from 7, G4 from 8 and G5 from 9.\n\n"
            "A low Kp reading does not rule out all aurora. "
            "A high reading does not guarantee that aurora "
            "will be visible from Scotland."
        ),
        size_hint_y=None,
        height=dp(150),
        halign="left",
        valign="top",
    )
    explanation.bind(
        size=lambda obj, size: setattr(obj, "text_size", size)
    )
    content.add_widget(explanation)

    source = Label(
        text="Source: NOAA Space Weather Prediction Center",
        size_hint_y=None,
        height=dp(35),
    )
    content.add_widget(source)

    checked = Label(
        text="Last checked: not yet checked",
        size_hint_y=None,
        height=dp(35),
    )
    content.add_widget(checked)

    scroll.add_widget(content)
    panel.add_widget(scroll)

    refresh = Button(
        text="Refresh NOAA data",
        size_hint_y=None,
        height=dp(48),
    )
    panel.add_widget(refresh)

    back = Button(
        text="Back to Space Hub",
        size_hint_y=None,
        height=dp(48),
    )
    back.bind(on_release=go_back)
    panel.add_widget(back)

    screen.add_widget(panel)

    def show_result(result):
        stamp, kp = result
        kp_label.text = f"Planetary Kp: {kp:.1f}"
        storm_label.text = storm_description(kp)
        status.text = "[b]Live NOAA observation received[/b]"
        checked.text = f"NOAA observation: {stamp}"
        refresh.disabled = False

    def show_error(error):
        status.text = (
            "[b]NOAA data unavailable[/b]\n"
            + escape_markup(str(error))
        )
        refresh.disabled = False

    def update(_button):
        refresh.disabled = True
        status.text = "Connecting to NOAA..."
        from threading import Thread

        def worker():
            try:
                result = fetch_kp()
                Clock.schedule_once(
                    lambda dt: show_result(result), 0
                )
            except Exception as error:
                message = str(error)
                Clock.schedule_once(
                    lambda dt, message=message: show_error(message), 0
                )

        Thread(target=worker, daemon=True).start()

    refresh.bind(on_release=update)
    return screen

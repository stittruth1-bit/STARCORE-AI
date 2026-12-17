"""Offline roadmap for the STARCORE Android app."""

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.utils import escape_markup


ROADMAP = (
    ("Android and offline AI", (
        ("Local Qwen assistant", "Simpler Termux and llama.cpp setup, model health checks, "
         "and controls for reply length and speed on Android."),
        ("Mini Stargate", "Bring the Brain, Stargate Core, Memory, Vision, Voice, "
         "Command Centre and Space Lab together in the Android app."),
        ("NVIDIA and quantum computing", "Explore CUDA and Jetson where separate hardware "
         "is available, Android acceleration on the phone, and quantum computing demos."),
        ("ULTRON series", "Continue the naming sequence from ULTRON5. Later ideas cover "
         "module coordination, asteroid awareness and scientific discovery."),
        ("Doomsday Vault", "Explore offline backups and recovery copies for STARCORE, "
         "inspired by Norway’s Svalbard Global Seed Vault."),
    )),
    ("Earth and Global Watch", (
        ("Global Watch alerts", "Bring Android notifications and alert history to "
         "regional and worldwide weather, rainfall, river levels and earthquakes."),
        ("Antarctica Observatory", "Compare Vostok, South Pole and McMurdo against "
         "seasonal norms, and explore sea ice, ocean conditions and polar heat."),
        ("Ring of Fire", "Map public earthquake observations and put regional activity "
         "in context with the Tectonic Observatory."),
        ("Flood Diffuser Network", "Explore Ruth’s idea for floor and ground drainage "
         "in flood-prone areas through an educational rainfall and runoff model."),
        ("Evacuation planning", "Use fictional regional and mass evacuation scenarios "
         "to explore transport capacity and bottlenecks."),
        ("UK Energy Intelligence", "Explore public information on the UK power mix, "
         "carbon intensity in southern Scotland and official energy notices."),
    )),
    ("Space Academy and ATLAS", (
        ("Space Academy", "Build an Android-first 3D command centre with a virtual Earth "
         "observatory, ISS and Artemis activities, an AI guide and optional VR."),
        ("AZALEA and Space Intelligence", "Explore public Earth-observation and space-weather "
         "data, ISS and Starlink passes, and satellite orbits."),
        ("ATLAS9 Cryogenics", "Learn how spacecraft and scientific instruments operate "
         "at very low temperatures."),
        ("ATLAS learning missions", "Expand the orbit calculator into lessons on "
         "satellites, lunar missions and asteroid observation."),
        ("Antimatter and particle physics", "Create educational lessons on CERN, "
         "particle physics and speculative space propulsion."),
    )),
    ("Energy, transport and materials", (
        ("Fusion Power Station", "Explore China’s fusion magnet research, "
         "superconductors and magnetic confinement through classroom-style simulations."),
        ("Nuclear fission and waste", "Extend the civil fission lesson with a Chornobyl "
         "Reactor 4 case study covering confinement, storage and disposal."),
        ("Power for space", "Explore Carbon-14 battery concepts and the orbital solar ring idea."),
        ("Wireless home power", "Compare household wireless charging concepts "
         "through lessons on efficiency and range."),
        ("Electric aircraft and monorail", "Add range, energy and passenger-capacity "
         "examples for battery aircraft and electric public transport."),
        ("Terafab and circular materials", "Explore semiconductor manufacturing and "
         "ways to reuse and recycle acrylic offcuts and Perspex panels."),
    )),
    ("Accessibility, smart home and robotics", (
        ("iLENS vision assistance", "Explore affordable vision aids for children and "
         "people on low incomes, alongside a long-term smart contact lens concept."),
        ("Neuralink and brain–computer interfaces", "Create an educational simulation "
         "with lessons on signals, accessibility, privacy and ethics."),
        ("Smart home", "Explore Heatmiser NeoHub and neoPlug, timed sockets, lighting "
         "and curtains, Crestron and Lutron, and TV remote or voice control."),
        ("Humanoid robotics", "Explore simulated movement, voice interaction and "
         "music-linked lighting."),
    )),
    ("New ideas to explore", (
        ("Selkirk field dashboard", "Put rainfall, river trends and Bannerfield-to-Selkirk "
         "bus information in one local view."),
        ("Offline field notebook", "Save observations, mission notes and favourite "
         "reports locally for use without a signal."),
        ("Practice alerts", "Run a clearly marked demo of a flood or earthquake "
         "notification and show where its sample data came from."),
        ("Phone performance dashboard", "See which local model is loaded and compare "
         "startup time, tokens per second and memory use."),
        ("Space Academy missions", "Add guided challenges such as predicting an ISS pass "
         "or choosing a circular orbit in ATLAS."),
    )),
)


def _wrapped_label(text, font_size, color, bold=False, markup=False):
    label = Label(
        text=text, font_size=font_size, color=color, bold=bold, markup=markup,
        size_hint_y=None, halign="left", valign="top",
    )
    label.bind(
        width=lambda widget, width: setattr(widget, "text_size", (width, None)),
        texture_size=lambda widget, size: setattr(widget, "height", size[1] + dp(4)),
    )
    label.text_size = (label.width, None)
    return label


def make_future_developments_screen(go_back):
    screen = Screen(name="future_developments")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Future Developments", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Ideas, research and planned upgrades", "15sp", body))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    for heading, ideas in ROADMAP:
        content.add_widget(_wrapped_label(heading, "18sp", accent, bold=True))
        for title, description in ideas:
            item = f"[b]{escape_markup(title)}[/b]\n{escape_markup(description)}"
            content.add_widget(_wrapped_label(item, "16sp", body, markup=True))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(text="Back to dashboard", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen

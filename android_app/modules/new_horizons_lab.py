from math import isfinite
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


AU_KM = 149597870.7
LIGHT_SPEED_KM_S = 299792.458


def signal_delay_seconds(distance_au):
    """One-way radio signal delay from a distance measured in AU."""
    if not isfinite(distance_au) or distance_au < 0:
        raise ValueError("Distance must be a finite, non-negative number.")
    distance_km = distance_au * AU_KM
    return distance_km / LIGHT_SPEED_KM_S


def mission_distance_delay(distance_au):
    """Return one-way and round-trip signal delay in seconds."""
    one_way = signal_delay_seconds(distance_au)
    return one_way, one_way * 2


def seconds_to_readable(seconds):
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:.2f} minutes"
    hours = minutes / 60
    return f"{hours:.2f} hours"


class NewHorizonsLabScreen(Screen):
    def __init__(self, go_back):
        super().__init__(name="new_horizons_lab")

        panel = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8),
        )

        panel.add_widget(Label(
            text="STARCORE NEW HORIZONS MISSION LAB",
            font_size="20sp",
            bold=True,
            color=(0, 0.875, 1, 1),
            size_hint_y=None,
            height=dp(52),
        ))

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter("height"))

        self.add_section(
            content,
            "MISSION OVERVIEW",
            "NASA's New Horizons spacecraft launched in 2006. "
            "It completed the first close flyby of Pluto in July 2015 "
            "and explored the Kuiper Belt object Arrokoth in 2019. "
            "The mission transformed our understanding of distant "
            "icy worlds.",
        )

        self.add_section(
            content,
            "MISSION TIMELINE",
            "2006 — Launch from Earth.\n"
            "2007 — Jupiter gravity assist, increasing spacecraft speed.\n"
            "2015 — Historic Pluto system flyby.\n"
            "2019 — Close exploration of Arrokoth.\n"
            "Beyond 2019 — Continued exploration of the Kuiper Belt "
            "and outer Solar System.",
        )

        self.add_section(
            content,
            "PLUTO AND ITS MOONS",
            "Pluto is a dwarf planet with a complex surface, mountains "
            "of water ice and extensive nitrogen-ice plains.\n\n"
            "Its five known moons are Charon, Styx, Nix, Kerberos "
            "and Hydra. Charon is so large relative to Pluto that "
            "the pair orbit a shared centre of mass outside Pluto.",
        )

        self.add_section(
            content,
            "SPACECRAFT SCIENCE INSTRUMENTS",
            "LORRI — High-resolution black-and-white imaging.\n"
            "Ralph — Visible and infrared colour mapping.\n"
            "Alice — Ultraviolet spectrometer for atmospheric studies.\n"
            "REX — Radio science and atmospheric measurements.\n"
            "SWAP — Solar wind measurements.\n"
            "PEPSSI — Energetic particle measurements.\n"
            "SDC — Student Dust Counter, measuring dust impacts.",
        )

        self.add_section(
            content,
            "THE KUIPER BELT",
            "The Kuiper Belt is a region beyond Neptune containing "
            "small icy bodies and dwarf planets. Arrokoth, visited "
            "by New Horizons in 2019, is a contact-binary object "
            "that preserves clues about the early Solar System.",
        )

        self.add_section(
            content,
            "RADIO COMMUNICATION EXPERIMENT",
            "Radio messages travel at the speed of light. As a "
            "spacecraft moves farther away, commands and replies "
            "take longer. Enter a distance in astronomical units "
            "(AU) to estimate the signal delay.",
        )

        self.distance_input = TextInput(
            text="50",
            hint_text="Distance in AU",
            multiline=False,
            input_type="number",
            size_hint_y=None,
            height=dp(48),
        )
        content.add_widget(self.distance_input)

        run_button = Button(
            text="CALCULATE SIGNAL DELAY",
            size_hint_y=None,
            height=dp(52),
        )
        run_button.bind(on_release=self.calculate_delay)
        content.add_widget(run_button)

        self.result = Label(
            text="Enter a distance and run the experiment.",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        self.result.bind(
            width=lambda w, width: setattr(w, "text_size", (width, None)),
            texture_size=lambda w, size: setattr(w, "height", size[1] + dp(8)),
        )
        content.add_widget(self.result)

        self.add_section(
            content,
            "HOW TO INTERPRET THE RESULT",
            "One-way delay is the time for a signal to travel from "
            "Earth to the spacecraft. Round-trip delay is the "
            "approximate time for a signal to travel there and "
            "for a reply to return, assuming the same distance "
            "in both directions. Real mission geometry changes "
            "over time.",
        )

        self.add_section(
            content,
            "MISSION ENGINEERING",
            "New Horizons uses carefully planned trajectories, "
            "autonomous spacecraft systems and limited communication "
            "windows. Its scientific observations are stored onboard "
            "and transmitted to Earth over time. This laboratory is "
            "an educational model, not mission-control software.",
        )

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

    def calculate_delay(self, instance):
        try:
            distance = float(self.distance_input.text.strip())
            one_way, round_trip = mission_distance_delay(distance)

            self.result.text = (
                f"[b]DISTANCE:[/b] {distance:,.2f} AU\n"
                f"[b]ONE-WAY SIGNAL:[/b] "
                f"{seconds_to_readable(one_way)}\n"
                f"[b]ROUND-TRIP SIGNAL:[/b] "
                f"{seconds_to_readable(round_trip)}\n\n"
                "The spacecraft cannot receive a command instantly. "
                "The delay is caused by the finite speed of light."
            )
        except (ValueError, OverflowError):
            self.result.text = (
                "[b]INVALID DISTANCE[/b]\n"
                "Enter a valid, non-negative distance in AU."
            )

    @staticmethod
    def add_section(parent, heading, body):
        label = Label(
            text=f"[b]{heading}[/b]\n{body}",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        label.bind(
            width=lambda w, width: setattr(w, "text_size", (width, None)),
            texture_size=lambda w, size: setattr(w, "height", size[1] + dp(12)),
        )
        parent.add_widget(label)

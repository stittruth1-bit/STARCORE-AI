from math import isfinite, sqrt

from kivy.metrics import dp
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget


class RelativityClock:
    """A simple educational clock model."""

    @staticmethod
    def moving_clock_time(reference_years, speed_fraction):
        gamma = 1.0 / sqrt(1.0 - speed_fraction ** 2)
        return reference_years / gamma, gamma

    @staticmethod
    def gravitational_clock_rate(radius_in_rs):
        # Static clock outside a non-rotating Schwarzschild black hole.
        return sqrt(1.0 - 1.0 / radius_in_rs)


class Spacecraft:
    def __init__(self, speed_fraction):
        self.speed_fraction = speed_fraction

    def journey_time(self, earth_years):
        return RelativityClock.moving_clock_time(
            earth_years, self.speed_fraction
        )


class BlackHole:
    def __init__(self, radius_in_rs):
        self.radius_in_rs = radius_in_rs

    def clock_rate(self):
        return RelativityClock.gravitational_clock_rate(
            self.radius_in_rs
        )


class RelativityScene(Widget):
    """A simple visual scene showing Earth, a spacecraft and a black hole."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self.draw_scene, size=self.draw_scene)
        self.draw_scene()

    def draw_scene(self, *_):
        self.canvas.clear()
        x, y = self.pos
        w, h = self.size

        with self.canvas:
            Color(0.015, 0.025, 0.09, 1)
            Rectangle(pos=(x, y), size=(w, h))

            # Stars
            Color(0.8, 0.88, 1, 1)
            for sx, sy in (
                (0.08, 0.78), (0.18, 0.28), (0.35, 0.82),
                (0.48, 0.22), (0.62, 0.78), (0.82, 0.25),
                (0.92, 0.75), (0.72, 0.48)
            ):
                Ellipse(
                    pos=(x + w * sx, y + h * sy),
                    size=(dp(2), dp(2))
                )

            # Earth
            Color(0.1, 0.55, 0.95, 1)
            Ellipse(
                pos=(x + w * 0.08, y + h * 0.28),
                size=(dp(42), dp(42))
            )
            Color(0.25, 0.8, 0.55, 1)
            Ellipse(
                pos=(x + w * 0.095, y + h * 0.32),
                size=(dp(13), dp(9))
            )

            # Spacecraft
            ship_x = x + w * 0.43
            ship_y = y + h * 0.48
            Color(0.9, 0.95, 1, 1)
            Line(
                points=[
                    ship_x - dp(15), ship_y - dp(7),
                    ship_x + dp(17), ship_y,
                    ship_x - dp(15), ship_y + dp(7),
                    ship_x - dp(9), ship_y,
                    ship_x - dp(15), ship_y - dp(7)
                ],
                close=True,
                width=1.5
            )

            # Black-hole accretion ring and event horizon
            hole_x = x + w * 0.76
            hole_y = y + h * 0.5
            Color(1, 0.48, 0.12, 0.9)
            Line(
                ellipse=(
                    hole_x - dp(35), hole_y - dp(13),
                    dp(70), dp(26)
                ),
                width=2
            )
            Color(0, 0, 0, 1)
            Ellipse(
                pos=(hole_x - dp(19), hole_y - dp(19)),
                size=(dp(38), dp(38))
            )
            Color(0.35, 0.55, 1, 0.8)
            Line(
                circle=(hole_x, hole_y, dp(23)),
                width=1
            )


class TimeDilationLab(Screen):
    def __init__(self, go_back):
        super().__init__(name="time_dilation")

        panel = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        panel.add_widget(Label(
            text="STARCORE TIME DILATION LAB",
            font_size="20sp",
            bold=True,
            color=(0, 0.875, 1, 1),
            size_hint_y=None,
            height=dp(48)
        ))

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None
        )
        content.bind(minimum_height=content.setter("height"))

        content.add_widget(RelativityScene(
            size_hint_y=None,
            height=dp(190)
        ))

        self.add_section(
            content,
            "THE IDEA",
            "Time is not experienced at exactly the same rate by "
            "every observer. Relative motion and gravity can change "
            "how much time passes on different clocks. Each clock "
            "measures its own proper time."
        )

        self.add_section(
            content,
            "EXPERIMENT 1 — THE SPACESHIP",
            "Set the spacecraft speed as a fraction of light speed. "
            "Compare the time elapsed on Earth with the time elapsed "
            "on the moving spacecraft."
        )

        self.fields = {}
        for key, caption, default in (
            ("speed", "Ship speed (fraction of c)", "0.80"),
            ("years", "Earth elapsed time (years)", "10"),
            ("radius", "Clock distance (multiples of Rs)", "3"),
        ):
            row = BoxLayout(
                orientation="horizontal",
                spacing=dp(8),
                size_hint_y=None,
                height=dp(48)
            )
            row.add_widget(Label(
                text=caption,
                font_size="13sp",
                size_hint_x=0.62
            ))
            field = TextInput(
                text=default,
                multiline=False,
                input_type="number",
                font_size="17sp",
                size_hint_x=0.38
            )
            row.add_widget(field)
            content.add_widget(row)
            self.fields[key] = field

        run_button = Button(
            text="RUN TIME DILATION EXPERIMENT",
            size_hint_y=None,
            height=dp(52)
        )
        run_button.bind(on_release=self.run_experiment)
        content.add_widget(run_button)

        self.result = Label(
            text="Change the values and run the experiment.",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None
        )
        self.result.bind(
            width=lambda w, width: setattr(w, "text_size", (width, None)),
            texture_size=lambda w, size: setattr(
                w, "height", size[1] + dp(12)
            )
        )
        content.add_widget(self.result)

        self.add_section(
            content,
            "EXPERIMENT 2 — THE BLACK HOLE",
            "Rs means Schwarzschild radius: the radius of the event "
            "horizon in this simplified model. The gravitational "
            "calculation compares a clock held stationary outside "
            "a non-rotating black hole with a distant reference clock."
        )

        self.add_section(
            content,
            "IMPORTANT PHYSICS",
            "The closer stationary clock ticks more slowly relative "
            "to the distant reference. Holding position close to the "
            "horizon would require enormous acceleration. This is "
            "not a free-fall simulation and does not describe what "
            "a falling astronaut sees."
        )

        scroll.add_widget(content)
        panel.add_widget(scroll)

        back = Button(
            text="BACK TO STARCORE",
            size_hint_y=None,
            height=dp(50)
        )
        back.bind(on_release=go_back)
        panel.add_widget(back)

        self.add_widget(panel)

    @staticmethod
    def add_section(parent, heading, body):
        label = Label(
            text=f"[b]{heading}[/b]\n{body}",
            markup=True,
            halign="left",
            valign="top",
            size_hint_y=None
        )
        label.bind(
            width=lambda w, width: setattr(w, "text_size", (width, None)),
            texture_size=lambda w, size: setattr(
                w, "height", size[1] + dp(8)
            )
        )
        parent.add_widget(label)

    def run_experiment(self, *_):
        try:
            speed = float(self.fields["speed"].text.strip())
            years = float(self.fields["years"].text.strip())
            radius = float(self.fields["radius"].text.strip())

            if not all(isfinite(v) for v in (speed, years, radius)):
                raise ValueError("Please enter finite numbers.")

            if not 0 <= speed < 1:
                raise ValueError("Ship speed must be from 0 up to, but not including, 1.0.")

            if not 0 < years <= 1000:
                raise ValueError("Earth time must be greater than 0 and no more than 1000 years.")

            if not 1 < radius <= 1000:
                raise ValueError("Clock radius must be greater than 1 Rs and no more than 1000 Rs.")

        except ValueError as error:
            self.result.text = f"[b]CHECK INPUT[/b]\n{error}"
            return

        ship = Spacecraft(speed)
        ship_years, gamma = ship.journey_time(years)

        black_hole = BlackHole(radius)
        gravity_rate = black_hole.clock_rate()
        gravity_hours = 10 * gravity_rate

        self.result.text = (
            "[b]EXPERIMENT RESULTS[/b]\n\n"
            "[b]SPACESHIP — SPECIAL RELATIVITY[/b]\n"
            f"Earth reference time: {years:.3f} years\n"
            f"Ship speed: {speed:.3f} times light speed\n"
            f"Lorentz factor (gamma): {gamma:.4f}\n"
            f"Time elapsed on ship: {ship_years:.3f} years\n"
            f"Difference: {years - ship_years:.3f} years\n\n"
            "[b]BLACK HOLE — GRAVITATIONAL TIME DILATION[/b]\n"
            f"Clock radius: {radius:.3f} Rs\n"
            f"Local clock rate: {gravity_rate:.4f}\n"
            "For every 10 hours on the distant reference clock:\n"
            f"Stationary local clock: {gravity_hours:.3f} hours\n"
            f"Difference: {10 - gravity_hours:.3f} hours\n\n"
            "[b]WHAT THIS MEANS[/b]\n"
            "The moving spacecraft clock accumulates less time "
            "than the Earth-frame interval in this idealised "
            "constant-speed comparison. The stationary clock "
            "deeper in the black hole's gravitational field also "
            "accumulates less time than the distant reference.\n\n"
            "These are simplified educational models, not a "
            "navigation or spacecraft-control system."
        )

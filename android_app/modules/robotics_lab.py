from math import isfinite

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


class RoboticsLabScreen(Screen):

    def __init__(self, go_back):
        super().__init__(name="robotics_lab")

        panel = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8),
        )

        panel.add_widget(Label(
            text="STARCORE ROBOTICS LAB",
            font_size="21sp",
            bold=True,
            color=(0, 0.875, 1, 1),
            size_hint_y=None,
            height=dp(48),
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
            "HOW ROBOTS WORK",
            "A robot uses SENSORS to measure its surroundings. "
            "A CONTROLLER processes those readings and decides what to do. "
            "ACTUATORS such as motors carry out the action. Feedback lets "
            "the controller check the result and adjust.",
        )

        self.add_section(
            content,
            "THE FIVE MAIN SYSTEMS",
            "1. Sensors: distance, cameras, touch and position.\n"
            "2. Controller: microcontroller or onboard computer.\n"
            "3. Actuators: motors, wheels, servos and grippers.\n"
            "4. Power: batteries and regulated electronics.\n"
            "5. Software: control, navigation and safety logic.",
        )

        self.add_section(
            content,
            "OBSTACLE AVOIDANCE SIMULATOR",
            "Enter a robot speed and the distance to an obstacle. "
            "The model estimates the stopping distance and decides "
            "whether the robot should stop or continue.",
        )

        self.fields = {}

        for key, caption, default in (
            ("speed", "Robot speed (m/s)", "1.0"),
            ("distance", "Obstacle distance (m)", "2.0"),
        ):
            row = BoxLayout(
                orientation="horizontal",
                spacing=dp(8),
                size_hint_y=None,
                height=dp(48),
            )
            row.add_widget(Label(
                text=caption,
                font_size="14sp",
                size_hint_x=0.58,
            ))
            field = TextInput(
                text=default,
                multiline=False,
                input_type="number",
                font_size="17sp",
                size_hint_x=0.42,
            )
            row.add_widget(field)
            content.add_widget(row)
            self.fields[key] = field

        run_button = Button(
            text="RUN ROBOT SIMULATION",
            size_hint_y=None,
            height=dp(50),
        )
        run_button.bind(on_release=self.run_simulation)
        content.add_widget(run_button)

        self.result = Label(
            text="Enter values and run the simulation.",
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
            "ENGINEERING SAFETY",
            "This is a simplified educational model, NOT real robot "
            "control software. Physical robots need validated sensors, "
            "tested braking systems, emergency stops and controlled "
            "test areas. Never rely on this simulation to protect people.",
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
            texture_size=lambda w, size: setattr(w, "height", size[1] + dp(8)),
        )
        parent.add_widget(label)

    def run_simulation(self, *_):
        try:
            speed = float(self.fields["speed"].text.strip())
            distance = float(self.fields["distance"].text.strip())

            if not isfinite(speed) or not 0.1 <= speed <= 5.0:
                raise ValueError("Speed must be between 0.1 and 5.0 m/s.")

            if not isfinite(distance) or not 0.1 <= distance <= 20.0:
                raise ValueError("Distance must be between 0.1 and 20 metres.")

        except ValueError as error:
            self.result.text = f"[b]CHECK INPUT[/b]\n{error}"
            return

        deceleration = 1.5
        safety_margin = 0.5
        braking_distance = speed ** 2 / (2 * deceleration)
        required_distance = braking_distance + safety_margin

        if distance <= required_distance:
            decision = "[color=FF7777]STOP[/color]"
            explanation = "The obstacle is inside the modelled stopping distance."
        else:
            decision = "[color=77FFAA]CONTINUE[/color]"
            explanation = "The obstacle is beyond the modelled stopping distance."

        self.result.text = (
            "[b]SIMULATION RESULT[/b]\n"
            f"Robot speed: {speed:.2f} m/s\n"
            f"Obstacle distance: {distance:.2f} m\n"
            f"Assumed deceleration: {deceleration:.2f} m/s²\n"
            f"Braking distance: {braking_distance:.2f} m\n"
            f"Safety margin: {safety_margin:.2f} m\n"
            f"Required distance: {required_distance:.2f} m\n\n"
            f"[b]{decision}[/b]\n{explanation}\n\n"
            "Assumes level ground and constant deceleration. "
            "Real stopping distances vary with hardware, surface, "
            "load and sensor delay."
        )

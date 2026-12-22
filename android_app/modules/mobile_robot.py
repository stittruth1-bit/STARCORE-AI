import math

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.uix.scrollview import ScrollView


class MobileRobotScreen(Screen):

    def __init__(self, go_back=None, **kwargs):
        super().__init__(name="mobile_robot", **kwargs)

        self.go_back = go_back
        self.x = 0.0
        self.y = 0.0
        self.heading = 0
        self.distance = 150

        scroll = ScrollView()
        layout = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=10,
            size_hint_y=None
        )
        layout.bind(minimum_height=layout.setter("height"))

        layout.add_widget(Label(
            text="STARCORE AUTONOMOUS ROBOT",
            font_size="21sp",
            size_hint_y=None,
            height=45
        ))

        layout.add_widget(Label(
            text="Differential-drive robotics laboratory",
            size_hint_y=None,
            height=30
        ))

        self.position_label = Label(
            text="Position: X 0.0 | Y 0.0",
            size_hint_y=None,
            height=35
        )
        layout.add_widget(self.position_label)

        self.heading_label = Label(
            text="Heading: 0 degrees",
            size_hint_y=None,
            height=35
        )
        layout.add_widget(self.heading_label)

        self.sensor_label = Label(
            text="Front sensor: 150 cm",
            size_hint_y=None,
            height=35
        )
        layout.add_widget(self.sensor_label)

        layout.add_widget(Label(
            text="Obstacle distance (cm)",
            size_hint_y=None,
            height=30
        ))

        self.sensor = Slider(
            min=0,
            max=300,
            value=150,
            size_hint_y=None,
            height=45
        )
        self.sensor.bind(value=self.sensor_changed)
        layout.add_widget(self.sensor)

        layout.add_widget(Label(
            text="MANUAL DRIVE",
            size_hint_y=None,
            height=35
        ))

        controls = GridLayout(
            cols=2,
            spacing=8,
            size_hint_y=None,
            height=110
        )

        self.add_button(controls, "FORWARD", self.forward)
        self.add_button(controls, "REVERSE", self.reverse)
        self.add_button(controls, "TURN LEFT", self.turn_left)
        self.add_button(controls, "TURN RIGHT", self.turn_right)

        layout.add_widget(controls)

        layout.add_widget(Label(
            text="AUTONOMOUS NAVIGATION",
            size_hint_y=None,
            height=35
        ))

        self.add_button(
            layout,
            "RUN AUTONOMOUS STEP",
            self.autonomous_step
        )

        self.status_label = Label(
            text="Robot ready. Awaiting command.",
            size_hint_y=None,
            height=65
        )
        layout.add_widget(self.status_label)

        self.add_button(layout, "RESET ROBOT", self.reset_robot)
        self.add_button(layout, "BACK TO DASHBOARD", self.back)

        layout.add_widget(Label(
            text="Educational simulation only. Not connected to real hardware.",
            size_hint_y=None,
            height=45
        ))

        scroll.add_widget(layout)
        self.add_widget(scroll)

        self.update_display()

    def add_button(self, parent, caption, callback):
        button = Button(
            text=caption,
            size_hint_y=None,
            height=48
        )
        button.bind(on_release=lambda *_: callback())
        parent.add_widget(button)

    def sensor_changed(self, slider, value):
        self.distance = int(value)
        self.sensor_label.text = (
            f"Front sensor: {self.distance} cm"
        )

    def forward(self):
        if self.distance < 30:
            self.status_label.text = "OBSTACLE WARNING: Forward movement blocked."
            return

        angle = math.radians(self.heading)
        self.x += math.cos(angle)
        self.y += math.sin(angle)
        self.status_label.text = "Robot moved forward one metre."
        self.update_display()

    def reverse(self):
        angle = math.radians(self.heading)
        self.x -= math.cos(angle)
        self.y -= math.sin(angle)
        self.status_label.text = "Robot reversed one metre."
        self.update_display()

    def turn_left(self):
        self.heading = (self.heading + 30) % 360
        self.status_label.text = "Robot turned left."
        self.update_display()

    def turn_right(self):
        self.heading = (self.heading - 30) % 360
        self.status_label.text = "Robot turned right."
        self.update_display()

    def autonomous_step(self):
        if self.distance < 50:
            self.heading = (self.heading + 90) % 360
            self.status_label.text = (
                "Obstacle detected! Autonomous system turned left."
            )
        else:
            angle = math.radians(self.heading)
            self.x += math.cos(angle)
            self.y += math.sin(angle)
            self.status_label.text = (
                "Path clear. Autonomous system moved forward."
            )

        self.update_display()

    def reset_robot(self):
        self.x = 0.0
        self.y = 0.0
        self.heading = 0
        self.sensor.value = 150
        self.status_label.text = "Robot reset. Ready."
        self.update_display()

    def update_display(self):
        self.position_label.text = (
            f"Position: X {self.x:.1f} m | Y {self.y:.1f} m"
        )
        self.heading_label.text = (
            f"Heading: {self.heading} degrees"
        )

    def back(self):
        if self.go_back:
            self.go_back()

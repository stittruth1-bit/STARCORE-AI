import math

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse
from kivy.metrics import dp


class ArmDiagram(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.shoulder = 45
        self.elbow = 45
        self.bind(size=self.draw_arm, pos=self.draw_arm)

    def draw_arm(self, *args):
        self.canvas.clear()

        with self.canvas:
            Color(0.3, 0.7, 1, 1)

            scale = min(self.width, self.height) / 240
            l1 = 100 * scale
            l2 = 80 * scale

            base_x = self.center_x
            base_y = self.y + dp(15)

            a1 = math.radians(self.shoulder)
            a2 = math.radians(self.shoulder + self.elbow)

            joint_x = base_x + l1 * math.cos(a1)
            joint_y = base_y + l1 * math.sin(a1)

            hand_x = joint_x + l2 * math.cos(a2)
            hand_y = joint_y + l2 * math.sin(a2)

            Line(points=[base_x, base_y, joint_x, joint_y], width=dp(7))
            Line(points=[joint_x, joint_y, hand_x, hand_y], width=dp(6))

            Color(1, 0.7, 0.2, 1)
            Ellipse(pos=(base_x-dp(9), base_y-dp(9)),
                    size=(dp(18), dp(18)))
            Ellipse(pos=(joint_x-dp(7), joint_y-dp(7)),
                    size=(dp(14), dp(14)))

            Color(0.3, 1, 0.5, 1)
            Ellipse(pos=(hand_x-dp(7), hand_y-dp(7)),
                    size=(dp(14), dp(14)))


class RoboticsArmScreen(Screen):
    def __init__(self, go_back=None, **kwargs):
        super().__init__(name="robotics_arm", **kwargs)
        self.go_back = go_back
        self.l1 = 100
        self.l2 = 80

        root = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(6)
        )

        root.add_widget(Label(
            text="STARCORE ROBOTICS LAB 2",
            font_size="20sp",
            size_hint_y=None,
            height=dp(40)
        ))

        root.add_widget(Label(
            text="Two-joint robotic arm simulator",
            size_hint_y=None,
            height=dp(28)
        ))

        self.diagram = ArmDiagram(size_hint_y=0.38)
        root.add_widget(self.diagram)

        self.position = Label(
            text="End position: X 0 | Y 0",
            size_hint_y=None,
            height=dp(30)
        )
        root.add_widget(self.position)

        root.add_widget(Label(
            text="Shoulder angle",
            size_hint_y=None,
            height=dp(25)
        ))

        self.shoulder = Slider(
            min=-180, max=180, value=45,
            size_hint_y=None, height=dp(35)
        )
        self.shoulder.bind(value=self.update_arm)
        root.add_widget(self.shoulder)

        self.shoulder_value = Label(
            text="45 degrees",
            size_hint_y=None,
            height=dp(25)
        )
        root.add_widget(self.shoulder_value)

        root.add_widget(Label(
            text="Elbow angle",
            size_hint_y=None,
            height=dp(25)
        ))

        self.elbow = Slider(
            min=-180, max=180, value=45,
            size_hint_y=None, height=dp(35)
        )
        self.elbow.bind(value=self.update_arm)
        root.add_widget(self.elbow)

        self.elbow_value = Label(
            text="45 degrees",
            size_hint_y=None,
            height=dp(25)
        )
        root.add_widget(self.elbow_value)

        root.add_widget(Label(
            text="Inverse kinematics target (metres)",
            size_hint_y=None,
            height=dp(30)
        ))

        targets = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(6)
        )

        self.target_x = TextInput(
            text="1.0",
            hint_text="X",
            multiline=False,
            input_filter="float"
        )
        self.target_y = TextInput(
            text="0.5",
            hint_text="Y",
            multiline=False,
            input_filter="float"
        )

        targets.add_widget(self.target_x)
        targets.add_widget(self.target_y)
        root.add_widget(targets)

        solve = Button(
            text="SOLVE TARGET",
            size_hint_y=None,
            height=dp(45)
        )
        solve.bind(on_press=self.solve_target)
        root.add_widget(solve)

        self.result = Label(
            text="Adjust the joints or enter a target.",
            size_hint_y=None,
            height=dp(48)
        )
        root.add_widget(self.result)

        back = Button(
            text="BACK",
            size_hint_y=None,
            height=dp(45)
        )
        back.bind(on_press=self.back)
        root.add_widget(back)

        self.add_widget(root)
        self.update_arm()

    def update_arm(self, *args):
        shoulder = self.shoulder.value
        elbow = self.elbow.value

        a1 = math.radians(shoulder)
        a2 = math.radians(shoulder + elbow)

        x = self.l1 * math.cos(a1) + self.l2 * math.cos(a2)
        y = self.l1 * math.sin(a1) + self.l2 * math.sin(a2)

        self.diagram.shoulder = shoulder
        self.diagram.elbow = elbow
        self.diagram.draw_arm()

        self.shoulder_value.text = f"{shoulder:.1f} degrees"
        self.elbow_value.text = f"{elbow:.1f} degrees"
        self.position.text = f"End position: X {x/100:.2f} m | Y {y/100:.2f} m"

    def solve_target(self, instance):
        try:
            x = float(self.target_x.text) * 100
            y = float(self.target_y.text) * 100

            distance_sq = x*x + y*y
            cos_elbow = (
                distance_sq - self.l1**2 - self.l2**2
            ) / (2 * self.l1 * self.l2)

            if cos_elbow < -1 or cos_elbow > 1:
                self.result.text = "Target is outside the arm's reach."
                return

            elbow = math.acos(cos_elbow)
            shoulder = math.atan2(y, x) - math.atan2(
                self.l2 * math.sin(elbow),
                self.l1 + self.l2 * math.cos(elbow)
            )

            self.shoulder.value = math.degrees(shoulder)
            self.elbow.value = math.degrees(elbow)

            self.result.text = "Target reached mathematically."

        except ValueError:
            self.result.text = "Please enter valid X and Y numbers."

    def back(self, instance):
        if self.go_back:
            self.go_back()
        else:
            self.manager.current = "dashboard"

8from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Rectangle


class StarcoreAndroid(App):

    def build(self):
        self.title = "STARCORE"

        root = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=12
        )

        with root.canvas.before:
            Color(0.015, 0.035, 0.09, 1)
            self.background = Rectangle(
                pos=root.pos,
                size=root.size
            )

        root.bind(
            pos=self.update_background,
            size=self.update_background
        )

        title = Label(
            text="[b]STARCORE[/b]\n[color=00DFFF]AI SYSTEM[/color]",
            markup=True,
            font_size=30,
            size_hint_y=None,
            height=110
        )

        root.add_widget(title)

        self.status = Label(
            text="SYSTEM STATUS: ONLINE",
            color=(0, 1, 0.7, 1),
            font_size=18,
            size_hint_y=None,
            height=55
        )

        root.add_widget(self.status)

        scroll = ScrollView()

        grid = GridLayout(
            cols=2,
            spacing=12,
            padding=5,
            size_hint_y=None
        )

        grid.bind(minimum_height=grid.setter("height"))

        buttons = [
            ("AI ASSISTANT", "Assistant interface ready"),
            ("GLOBAL WATCH", "Global Watch module selected"),
            ("WEATHER", "Weather Intelligence selected"),
            ("ATLAS", "ATLAS Aerospace selected"),
            ("POLAR MONITOR", "Polar monitoring selected"),
            ("TEST STARCORE", "STARCORE interface is working!")
        ]

        for name, message in buttons:
            button = Button(
                text=name,
                font_size=16,
                bold=True,
                background_normal="",
                background_color=(0, 0.45, 0.65, 1),
                color=(1, 1, 1, 1),
                size_hint_y=None,
                height=110
            )

                        button.bind(
                on_release=lambda _, title=name, msg=message:
                    self.open_module(title, msg)
            )
            )

            grid.add_widget(button)

        scroll.add_widget(grid)
        root.add_widget(scroll)

        footer = Label(
            text="STARCORE DEVELOPMENT BUILD  |  v0.1",
            font_size=12,
            size_hint_y=None,
            height=35
        )

        
        root.add_widget(footer)

        return root
                from kivy.uix.screenmanager import Screen, ScreenManager

        screens = ScreenManager()

        dashboard = Screen(name="dashboard")
        dashboard.add_widget(root)
        screens.add_widget(dashboard)

        details = Screen(name="details")
        panel = BoxLayout(orientation="vertical", padding=20, spacing=12)
        self.detail_message = Label(font_size=20)
        panel.add_widget(self.detail_message)

        back = Button(text="Back to dashboard", size_hint_y=None, height=56)
        back.bind(on_release=self.show_dashboard)
        panel.add_widget(back)

        details.add_widget(panel)
        screens.add_widget(details)
        return screens

    def update_background(self, instance, value):
        self.background.pos = instance.pos
        self.background.size = instance.size

    def show_status(self, message):
        self.status.text = message
        self.detail_message.text = message
        self.root.current = "details"

    def show_dashboard(self, button):
        self.root.current = "dashboard"


if __name__ == "__main__":
    StarcoreAndroid().run()

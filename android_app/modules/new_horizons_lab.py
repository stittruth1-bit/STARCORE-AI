
from math import isfinite, radians, sin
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
    if not isfinite(distance_au) or distance_au < 0:
        raise ValueError("Distance must be finite and non-negative.")
    return distance_au * AU_KM / LIGHT_SPEED_KM_S


def mission_distance_delay(distance_au):
    one_way = signal_delay_seconds(distance_au)
    return one_way, one_way * 2


def seconds_to_readable(seconds):
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    if seconds < 3600:
        return f"{seconds / 60:.2f} minutes"
    return f"{seconds / 3600:.2f} hours"


class NewHorizonsLabScreen(Screen):
    def __init__(self, go_back):
        super().__init__(name="new_horizons_lab")
        self.go_back = go_back

        panel = BoxLayout(
            orientation="vertical", padding=dp(10), spacing=dp(8)
        )

        title = Label(
            text="STARCORE NEW HORIZONS 2.0",
            bold=True, font_size="20sp",
            color=(0, 0.85, 1, 1),
            size_hint_y=None, height=dp(48)
        )
        panel.add_widget(title)

        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(
            orientation="vertical", spacing=dp(8),
            size_hint_y=None
        )
        content.bind(minimum_height=content.setter("height"))

        self.info = self.make_label(
            "MISSION CONTROL READY\n"
            "Explore Pluto, spacecraft instruments, trajectories "
            "and the Kuiper Belt. Select an experiment below."
        )
        content.add_widget(self.info)

        self.section(content, "1. MISSION TIMELINE")
        self.buttons(content, [
            ("2006 - LAUNCH", "launch"),
            ("2007 - JUPITER ASSIST", "jupiter"),
            ("2015 - PLUTO FLYBY", "pluto"),
            ("2019 - ARROKOTH", "arrokoth"),
        ], self.show_timeline)

        self.section(content, "2. PLUTO EXPLORER")
        self.buttons(content, [
            ("TOMBAUGH REGIO - THE HEART", "heart"),
            ("ICE MOUNTAINS", "mountains"),
            ("PLUTO'S ATMOSPHERE", "atmosphere"),
            ("PLUTO'S MOONS", "moons"),
        ], self.show_pluto)

        self.section(content, "3. SPACECRAFT INSTRUMENT LAB")
        self.buttons(content, [
            ("LORRI CAMERA", "lorri"),
            ("RALPH COLOUR IMAGER", "ralph"),
            ("ALICE SPECTROMETER", "alice"),
            ("REX RADIO SCIENCE", "rex"),
            ("SWAP AND PEPSSI", "particles"),
            ("STUDENT DUST COUNTER", "dust"),
        ], self.show_instrument)

        self.section(content, "4. TRAJECTORY EXPERIMENT")
        content.add_widget(self.make_label(
            "Explore a simplified gravity-assist model. "
            "Change spacecraft speed and deflection angle. "
            "This is an educational idealised calculation, "
            "not a reconstruction of the actual Jupiter flyby."
        ))

        self.speed_input = self.make_input("20", "Speed in km/s")
        self.angle_input = self.make_input("30", "Deflection angle in degrees")
        content.add_widget(self.speed_input)
        content.add_widget(self.angle_input)
        self.add_button(content, "RUN TRAJECTORY EXPERIMENT",
                        self.trajectory)

        self.trajectory_result = self.make_label(
            "Trajectory results will appear here."
        )
        content.add_widget(self.trajectory_result)

        self.section(content, "5. DEEP SPACE COMMUNICATION")
        content.add_widget(self.make_label(
            "Enter a spacecraft distance in AU. "
            "Calculate how long a radio signal takes to reach it."
        ))
        self.distance_input = self.make_input("50", "Distance in AU")
        content.add_widget(self.distance_input)
        self.add_button(content, "CALCULATE SIGNAL DELAY",
                        self.calculate_delay)
        self.delay_result = self.make_label(
            "Communication results will appear here."
        )
        content.add_widget(self.delay_result)

        self.section(content, "6. ARROKOTH EXPLORER")
        self.buttons(content, [
            ("OBJECT SHAPE", "shape"),
            ("ANCIENT MATERIAL", "ancient"),
            ("WHY IT MATTERS", "importance"),
        ], self.show_arrokoth)

        self.section(content, "7. MISSION ENGINEERING CHALLENGE")
        self.buttons(content, [
            ("AUTONOMOUS SPACECRAFT", "autonomy"),
            ("DATA STORAGE AND TRANSMISSION", "data"),
            ("DEEP SPACE SURVIVAL", "survival"),
        ], self.show_engineering)

        self.section(content, "MISSION PRINCIPLE")
        content.add_widget(self.make_label(
            "New Horizons demonstrates how careful engineering, "
            "scientific instruments and long-term planning can "
            "extend human exploration into the outer Solar System.\n\n"
            "This laboratory is an educational simulation, "
            "not operational NASA mission-control software."
        ))

        scroll.add_widget(content)
        panel.add_widget(scroll)

        back = Button(
            text="BACK TO STARCORE",
            size_hint_y=None, height=dp(48)
        )
        back.bind(on_release=go_back)
        panel.add_widget(back)
        self.add_widget(panel)

    def make_label(self, text):
        label = Label(
            text=text, markup=True,
            halign="left", valign="top",
            size_hint_y=None
        )
        label.bind(
            width=lambda w, v: setattr(w, "text_size", (v, None)),
            texture_size=lambda w, v: setattr(w, "height", v[1] + dp(16))
        )
        return label

    def make_input(self, value, hint):
        return TextInput(
            text=value, hint_text=hint,
            multiline=False, input_type="number",
            size_hint_y=None, height=dp(46)
        )

    def section(self, parent, heading):
        parent.add_widget(self.make_label(f"[b]{heading}[/b]"))

    def add_button(self, parent, text, callback):
        button = Button(
            text=text, size_hint_y=None, height=dp(46)
        )
        button.bind(on_release=callback)
        parent.add_widget(button)

    def buttons(self, parent, items, callback):
        for caption, key in items:
            self.add_button(
                parent, caption,
                lambda instance, selected=key: callback(selected)
            )

    def show_text(self, heading, body):
        self.info.text = f"[b]{heading}[/b]\n\n{body}"

    def show_timeline(self, key):
        data = {
            "launch": (
                "2006 - EARTH DEPARTURE",
                "New Horizons launched from Cape Canaveral "
                "on its journey towards Pluto."
            ),
            "jupiter": (
                "2007 - JUPITER GRAVITY ASSIST",
                "The spacecraft passed Jupiter and used its "
                "gravity to change its trajectory and increase "
                "its speed towards the outer Solar System."
            ),
            "pluto": (
                "2015 - PLUTO SYSTEM",
                "New Horizons completed the first close flyby "
                "of Pluto, revealing mountains, icy plains "
                "and a complex atmosphere."
            ),
            "arrokoth": (
                "2019 - ARROKOTH",
                "The spacecraft explored the distant Kuiper Belt "
                "object Arrokoth, a contact-binary world."
            ),
        }
        self.show_text(*data[key])

    def show_pluto(self, key):
        data = {
            "heart": (
                "TOMBAUGH REGIO",
                "Pluto's famous heart-shaped region includes "
                "Sputnik Planitia, a vast plain of nitrogen ice. "
                "Its surface helps scientists study geological "
                "activity on distant icy worlds."
            ),
            "mountains": (
                "ICE MOUNTAINS",
                "New Horizons revealed mountains made largely "
                "of water ice. At Pluto's temperatures, water "
                "ice behaves like strong bedrock."
            ),
            "atmosphere": (
                "PLUTO'S ATMOSPHERE",
                "Pluto has a thin atmosphere dominated by nitrogen, "
                "with methane and carbon monoxide. It can change "
                "as Pluto moves around the Sun."
            ),
            "moons": (
                "PLUTO'S FIVE KNOWN MOONS",
                "Charon, Styx, Nix, Kerberos and Hydra orbit Pluto. "
                "Charon is unusually large compared with Pluto, "
                "making the pair a fascinating binary-like system."
            ),
        }
        self.show_text(*data[key])

    def show_instrument(self, key):
        data = {
            "lorri": (
                "LORRI CAMERA",
                "Long Range Reconnaissance Imager. A telescope "
                "camera used to capture detailed black-and-white "
                "images of Pluto and distant targets."
            ),
            "ralph": (
                "RALPH",
                "Visible and infrared imaging instrument. It "
                "mapped colour and composition across Pluto's "
                "surface."
            ),
            "alice": (
                "ALICE",
                "Ultraviolet imaging spectrometer. It studied "
                "Pluto's atmosphere and helped investigate "
                "its composition."
            ),
            "rex": (
                "REX",
                "Radio science experiment. It used radio signals "
                "to investigate atmospheric properties and "
                "thermal characteristics."
            ),
            "particles": (
                "SWAP AND PEPSSI",
                "SWAP studied the solar wind. PEPSSI measured "
                "energetic particles around the spacecraft "
                "and Pluto system."
            ),
            "dust": (
                "STUDENT DUST COUNTER",
                "A student-built instrument that measured dust "
                "impacts during the journey through space."
            ),
        }
        self.show_text(*data[key])

    def trajectory(self, instance):
        try:
            speed = float(self.speed_input.text.strip())
            angle = float(self.angle_input.text.strip())
            if not isfinite(speed) or not isfinite(angle):
                raise ValueError
            if speed < 0 or not 0 <= angle <= 180:
                raise ValueError

            change = 2 * speed * sin(radians(angle / 2))
            self.trajectory_result.text = (
                f"[b]IDEALISED VELOCITY CHANGE[/b]\n"
                f"Initial speed: {speed:.2f} km/s\n"
                f"Deflection angle: {angle:.2f} degrees\n"
                f"Calculated change: {change:.3f} km/s\n\n"
                "This simplified model assumes equal incoming "
                "and outgoing speed in the chosen reference frame. "
                "A real gravity assist requires planetary motion "
                "and a full trajectory calculation."
            )
        except (ValueError, OverflowError):
            self.trajectory_result.text = (
                "[b]INVALID INPUT[/b]\n"
                "Enter a non-negative speed and an angle "
                "between 0 and 180 degrees."
            )

    def calculate_delay(self, instance):
        try:
            distance = float(self.distance_input.text.strip())
            one, two = mission_distance_delay(distance)
            self.delay_result.text = (
                f"[b]DISTANCE:[/b] {distance:.2f} AU\n"
                f"[b]ONE-WAY DELAY:[/b] {seconds_to_readable(one)}\n"
                f"[b]ROUND-TRIP DELAY:[/b] {seconds_to_readable(two)}\n\n"
                "Real signal delays vary with spacecraft and "
                "Earth positions."
            )
        except (ValueError, OverflowError):
            self.delay_result.text = (
                "[b]INVALID DISTANCE[/b]\n"
                "Enter a valid non-negative distance in AU."
            )

    def show_arrokoth(self, key):
        data = {
            "shape": (
                "ARROKOTH'S SHAPE",
                "Arrokoth is a contact-binary object with two "
                "lobes joined together. Its shape provides clues "
                "about gentle collisions during Solar System formation."
            ),
            "ancient": (
                "ANCIENT MATERIAL",
                "Arrokoth is an extremely distant icy body. "
                "Its relatively preserved surface offers evidence "
                "about material from the early Solar System."
            ),
            "importance": (
                "WHY ARROKOTH MATTERS",
                "Its exploration helped scientists investigate "
                "how small bodies formed and assembled in the "
                "outer Solar System."
            ),
        }
        self.show_text(*data[key])

    def show_engineering(self, key):
        data = {
            "autonomy": (
                "AUTONOMOUS SPACECRAFT",
                "At great distances, communication takes hours. "
                "Spacecraft systems must monitor their health, "
                "follow instructions and handle some situations "
                "without immediate help from Earth."
            ),
            "data": (
                "DATA STORAGE AND TRANSMISSION",
                "Scientific observations are stored onboard. "
                "The spacecraft sends data to Earth gradually "
                "over a long-distance radio link."
            ),
            "survival": (
                "DEEP SPACE SURVIVAL",
                "New Horizons needs reliable power, thermal "
                "control, navigation and fault protection "
                "to operate far from Earth."
            ),
        }
        self.show_text(*data[key])

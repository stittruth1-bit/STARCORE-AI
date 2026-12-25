"""Offline roadmap and interactive lessons for the STARCORE Android app."""

from functools import partial
from threading import Thread
from kivy.clock import Clock
from math import asinh, exp, hypot, sqrt

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.utils import escape_markup
from skyguard import make_skyguard_screen
from aurora_intelligence import get_aurora_report
def make_decay_clock_screen(go_back):
    """Load the Decay Clock only when its laboratory is opened."""
    from decay_clock_lab import make_decay_clock_screen as build_screen
    return build_screen(go_back)


ROADMAP = (
    ("Android and offline AI", (
        ("Local Qwen assistant", "Simpler Termux and llama.cpp setup, model health checks, "
         "and controls for reply length and speed on Android."),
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
        ("ATLAS learning missions", "Expand the orbit calculator into lessons on "
         "satellites, ISS pass prediction, lunar missions and asteroid observation."),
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
        ("Perspex and circular materials", "Compare materials for a clear bench-test "
         "cover and consider using a suitable Perspex offcut for the prototype."),
    )),
    ("Accessibility, smart home and robotics", (
        ("iLENS vision assistance", "Explore affordable vision aids for children and "
         "people on low incomes, alongside a long-term smart contact lens concept."),
        ("Project CODA - humanoid robotics", "Long-term research proposal: integrate "
         "a Coda-style voice assistant and STARCORE into a fully functioning humanoid "
         "robot such as Tesla Optimus, if authorised hardware and APIs become available. "
         "Include a Selkirk accent, Bach music playback, music-linked lighting, safe "
         "walking and household assistance. Start with software simulation, local AI, "
         "privacy controls, supervised testing and emergency stop design. Explore a "
         "possible OpenAI and Tesla research collaboration. No partnership, robot access "
         "or hardware control has been confirmed."),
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



def _make_ilens_screen(go_back):
    screen = Screen(name="ilens_vision_assistance")
    panel = BoxLayout(
        orientation="vertical", padding=dp(12), spacing=dp(8)
    )

    heading = Label(
        text="iLENS VISION ASSISTANCE LAB",
        bold=True, font_size="20sp",
        size_hint_y=None, height=dp(48)
    )
    panel.add_widget(heading)

    # STARCORE iLENS visual
    import os
    from kivy.uix.image import Image

    hero_image = Image(
        source=os.path.join(os.path.dirname(__file__), "assets", "ilens_main.png"),
        size_hint_y=None,
        height=dp(155),
        allow_stretch=True,
        keep_ratio=True
    )
    panel.add_widget(hero_image)

    intro = Label(
        text="An accessibility research prototype. Explore how "
             "AI could help people identify objects, read text and "
             "understand their surroundings. Demonstrations use "
             "sample data, not a live camera.",
        font_size="15sp", size_hint_y=None, height=dp(90),
        halign="left", valign="middle"
    )
    intro.bind(size=lambda w, v: setattr(w, "text_size", v))
    panel.add_widget(intro)

    # Native Android camera capture without a file:// URI
    from kivy.app import App
    from kivy.clock import Clock
    from kivy.uix.popup import Popup

    capture_status = Label(
        text="Camera ready.",
        size_hint_y=None,
        height=dp(42),
        halign="center",
        valign="middle"
    )
    capture_status.bind(
        size=lambda w, v: setattr(w, "text_size", v)
    )
    capture_button = Button(
        text="OPEN CAMERA & CAPTURE PHOTO",
        size_hint_y=None, height=dp(52)
    )

    def show_captured_photo(filepath):
        if not os.path.isfile(filepath):
            capture_status.text = "No photo was saved."
            return
        photo = Image(
            source=filepath,
            allow_stretch=True,
            keep_ratio=True
        )
        Popup(
            title="iLENS CAMERA CAPTURE",
            content=photo,
            size_hint=(0.92, 0.78)
        ).open()
        capture_status.text = "Photo captured. No AI analysis yet."

    def open_camera(*_):
        try:
            from jnius import autoclass
            import android.activity

            Intent = autoclass("android.content.Intent")
            MediaStore = autoclass("android.provider.MediaStore")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Activity = autoclass("android.app.Activity")
            Bitmap = autoclass("android.graphics.Bitmap")
            FileOutputStream = autoclass("java.io.FileOutputStream")

            app = App.get_running_app()
            photo_path = os.path.join(app.user_data_dir, "ilens_capture.jpg")
            request_code = 0x1E15

            def on_camera_result(requestCode, resultCode, data):
                if requestCode != request_code:
                    return

                android.activity.unbind(
                    on_activity_result=on_camera_result
                )

                if resultCode != Activity.RESULT_OK:
                    capture_status.text = f"Camera cancelled. Result code: {resultCode}"
                    return

                if data is None:
                    capture_status.text = "Camera returned no result data."
                    return

                try:
                    extras = data.getExtras()
                    bitmap = extras.get("data") if extras is not None else None

                    if bitmap is None:
                        capture_status.text = "Camera returned no preview image."
                        return

                    stream = FileOutputStream(photo_path)
                    try:
                        bitmap.compress(Bitmap.CompressFormat.JPEG, 90, stream)
                        stream.flush()
                    finally:
                        stream.close()

                    Clock.schedule_once(
                        lambda dt: show_captured_photo(photo_path), 0
                    )
                except Exception as error:
                    capture_status.text = "Could not save photo: " + str(error)

            intent = Intent(MediaStore.ACTION_IMAGE_CAPTURE)

            android.activity.unbind(
                on_activity_result=on_camera_result
            )
            android.activity.bind(
                on_activity_result=on_camera_result
            )

            capture_status.text = "Opening your phone's camera..."
            chooser_intent = Intent.createChooser(
                intent, "Choose camera"
            )
            PythonActivity.mActivity.startActivityForResult(
                chooser_intent, request_code
            )

        except Exception as error:
            capture_status.text = "Camera could not open: " + str(error)

    capture_button.bind(on_release=open_camera)
    panel.add_widget(capture_button)
    panel.add_widget(capture_status)

    modes = (
        "Object recognition",
        "Printed text reading",
        "Scene description",
        "Smart contact lens research",
    )
    chooser = Spinner(
        text=modes[0], values=modes,
        size_hint_y=None, height=dp(48)
    )
    panel.add_widget(chooser)

    result = Label(
        text="Select a demonstration and press RUN.",
        font_size="18sp", halign="left", valign="top"
    )
    result.bind(size=lambda w, v: setattr(w, "text_size", v))
    panel.add_widget(result)

    demonstrations = {
        "Object recognition":
            "SAMPLE RESULT\n\nObject detected: Chair\n"
            "Confidence: 96%\n\n"
            "An accessibility assistant could announce nearby "
            "objects to help a user understand their surroundings.",

        "Printed text reading":
            "SAMPLE OCR RESULT\n\n"
            "STARCORE VISION LAB\n"
            "Knowledge without financial barriers.\n\n"
            "Optical character recognition (OCR) converts "
            "images of printed text into digital text that "
            "can then be read aloud.",

        "Scene description":
            "SAMPLE SCENE\n\n"
            "A room containing a table, two chairs and a window.\n\n"
            "A future vision assistant could describe important "
            "surroundings and possible obstacles.",

        "Smart contact lens research":
            "RESEARCH LAB\n\n"
            "Investigate miniature displays, sensors, power "
            "delivery, wireless communication and eye safety.\n\n"
            "Smart contact lenses remain a research area. "
            "This prototype does not create a working lens "
            "or provide medical advice.",
    }

    def run_demo(*_):
        result.text = demonstrations.get(
            chooser.text, "Choose a demonstration."
        )

    run_button = Button(
        text="RUN DEMONSTRATION",
        size_hint_y=None, height=dp(48)
    )
    run_button.bind(on_release=run_demo)
    panel.add_widget(run_button)

    panel.add_widget(Label(
        text="Adjust demonstration text size",
        size_hint_y=None, height=dp(28)
    ))

    text_size = Slider(
        min=14, max=30, value=18,
        size_hint_y=None, height=dp(38)
    )
    text_size.bind(
        value=lambda widget, value:
        setattr(result, "font_size", value)
    )
    panel.add_widget(text_size)

    back = Button(
        text="Back to Future Developments",
        size_hint_y=None, height=dp(48)
    )
    back.bind(on_release=go_back)
    panel.add_widget(back)

    screen.add_widget(panel)
    return screen


def _make_cryogenics_screen(go_back):
    screen = Screen(name="atlas9_cryogenics")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("ATLAS9 Cryogenics", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Cryogenics is the study and use of very low temperatures. Cooling an "
        "infrared detector helps reduce heat-related noise so it can pick up fainter signals.",
        "16sp", body,
    ))
    content.add_widget(_wrapped_label(
        "Webb’s Mid-Infrared Instrument (MIRI) uses a cryocooler to stay below 7 K, "
        "roughly −266 °C. Source: NASA Webb Mission Team.",
        "16sp", body,
    ))
    content.add_widget(_wrapped_label("Tank warm-up experiment", "18sp", accent, bold=True))
    content.add_widget(_wrapped_label(
        "Two identical training tanks start at 80 K. Their surroundings stay at "
        "295 K. Can you keep Tank B below 150 K after 12 hours?",
        "16sp", body,
    ))

    initial_kelvin = 80
    surrounding_kelvin = 295
    reference_hours = 4
    temperature_gap = surrounding_kelvin - initial_kelvin
    time_label = _wrapped_label("", "16sp", body)
    elapsed = Slider(min=0, max=24, value=6, step=1, size_hint_y=None, height=dp(44))
    insulation_label = _wrapped_label("", "16sp", body)
    insulation = Slider(min=1, max=8, value=4, step=1, size_hint_y=None, height=dp(44))
    tank_a_label = _wrapped_label("", "16sp", body, bold=True)
    tank_a_bar = ProgressBar(max=temperature_gap, size_hint_y=None, height=dp(14))
    tank_b_label = _wrapped_label("", "16sp", body, bold=True)
    tank_b_bar = ProgressBar(max=temperature_gap, size_hint_y=None, height=dp(14))
    comparison = _wrapped_label("", "17sp", accent, bold=True)
    for widget in (
        time_label, elapsed, insulation_label, insulation,
        tank_a_label, tank_a_bar, tank_b_label, tank_b_bar, comparison,
    ):
        content.add_widget(widget)

    def update_tanks(*_):
        hours = elapsed.value
        warming_factor = insulation.value
        tank_a_gain = temperature_gap * (1 - exp(-hours / reference_hours))
        tank_b_gain = temperature_gap * (1 - exp(-hours / (reference_hours * warming_factor)))

        time_label.text = f"Time elapsed: {hours:.0f} hours"
        insulation_label.text = f"Tank B insulation (warming time): {warming_factor:.0f}× Tank A"
        tank_a_label.text = f"Tank A (standard): {initial_kelvin + tank_a_gain:.1f} K"
        tank_b_label.text = f"Tank B (adjustable): {initial_kelvin + tank_b_gain:.1f} K"
        tank_a_bar.value = tank_a_gain
        tank_b_bar.value = tank_b_gain
        difference = tank_a_gain - tank_b_gain
        if difference == 0:
            comparison.text = "Both tanks are the same temperature"
        else:
            comparison.text = f"Tank B is {difference:.1f} K colder"

    elapsed.bind(value=update_tanks)
    insulation.bind(value=update_tanks)
    update_tanks()
    content.add_widget(_wrapped_label(
        "The bars show warming from the 80 K starting point toward the surroundings. "
        "A longer warming time scale represents better insulation. The model uses "
        "fixed surroundings and a simple heat-transfer rate for training.",
        "15sp", body,
    ))

    content.add_widget(_wrapped_label("Cooling a fictional instrument", "18sp", accent, bold=True))
    content.add_widget(_wrapped_label(
        "Change the target temperature and how much heat leaks in. The cooler "
        "must remove that incoming heat each hour to hold the instrument at its target.",
        "16sp", body,
    ))

    temperature_label = _wrapped_label("", "16sp", body)
    temperature = Slider(min=4, max=100, value=7, step=1, size_hint_y=None, height=dp(44))
    heat_label = _wrapped_label("", "16sp", body)
    heat_load = Slider(min=0, max=1000, value=250, step=25, size_hint_y=None, height=dp(44))
    result = _wrapped_label("", "17sp", accent, bold=True)
    for widget in (temperature_label, temperature, heat_label, heat_load, result):
        content.add_widget(widget)

    def update_readout(*_):
        kelvin = temperature.value
        milliwatts = heat_load.value
        joules_per_hour = milliwatts * 3.6
        temperature_label.text = f"Target temperature: {kelvin:.0f} K ({kelvin - 273.15:.2f} °C)"
        heat_label.text = f"Incoming heat: {milliwatts:.0f} mW"
        result.text = f"Heat to remove in one hour: {joules_per_hour:,.0f} J"

    temperature.bind(value=update_readout)
    heat_load.bind(value=update_readout)
    update_readout()
    content.add_widget(_wrapped_label(
        "This classroom model uses a constant heat load. It calculates heat removal "
        "only. Real coolers also need electrical power, which depends on the cooler "
        "and how cold it has to run.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _jupiter_times():
    """Return Earth-frame and capsule seconds for the idealised 1 g flight."""
    light_speed = 299_792_458  # metres per second
    acceleration = 9.80665  # metres per second squared
    half_distance = 300_000_000_000  # metres
    earth_half_seconds = hypot(half_distance / light_speed, sqrt(2 * half_distance / acceleration))
    capsule_half_seconds = light_speed / acceleration * asinh(acceleration * earth_half_seconds / light_speed)
    return 2 * earth_half_seconds, 2 * capsule_half_seconds


def _make_torpor_screen(go_back):
    screen = Screen(name="atlas9_torpor")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("ATLAS9 Torpor", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "In torpor, an animal’s metabolism slows and its body uses less energy. "
        "ESA has studied whether a similar state might help on long space missions. "
        "Long-duration torpor in human passengers is hypothetical.",
        "16sp", body,
    ))
    content.add_widget(_wrapped_label("Earth to Jupiter", "18sp", accent, bold=True))
    content.add_widget(_wrapped_label(
        "Assume a straight path of 600 million km. The capsule starts at rest, "
        "accelerates at 1 g to the midpoint, then brakes at 1 g to arrive at rest. "
        "The model leaves out gravity and planetary motion.",
        "16sp", body,
    ))

    earth_seconds, capsule_seconds = _jupiter_times()
    capsule_days = capsule_seconds / 86_400
    earth_days = earth_seconds / 86_400
    clock_difference = earth_seconds - capsule_seconds
    content.add_widget(_wrapped_label(
        f"Earth clock: {earth_days:.2f} days\n"
        f"Capsule clock: {capsule_days:.2f} days\n"
        f"The capsule clock records {clock_difference:.1f} fewer seconds.",
        "17sp", accent, bold=True,
    ))

    content.add_widget(_wrapped_label("Try a torpor scenario", "18sp", accent, bold=True))
    reduction_label = _wrapped_label("", "16sp", body)
    reduction = Slider(min=0, max=75, value=50, step=5, size_hint_y=None, height=dp(44))
    energy = _wrapped_label("", "17sp", accent, bold=True)
    for widget in (reduction_label, reduction, energy):
        content.add_widget(widget)

    def update_energy(*_):
        percent = reduction.value
        awake_equivalent = capsule_days * (1 - percent / 100)
        reduction_label.text = f"Assumed reduction in energy use: {percent:.0f}%"
        energy.text = (
            f"Energy over the trip: equivalent to {awake_equivalent:.2f} "
            f"days awake (baseline {capsule_days:.2f} days)."
        )

    reduction.bind(value=update_energy)
    update_energy()
    content.add_widget(_wrapped_label(
        "The slider assumes the same reduction for the whole trip. It changes "
        "the energy estimate only. The clocks depend on the flight path.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _make_capsule_screen(go_back):
    screen = Screen(name="atlas9_capsule")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("ATLAS9 Capsule", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Model one passenger in a torpor pod and an awake crew member who checks it. "
        "The pod concept includes monitoring for breathing, heart rate and temperature.",
        "16sp", body,
    ))
    _, jupiter_seconds = _jupiter_times()
    scenarios = {
        "Jupiter at 1 g (5.73 days)": jupiter_seconds / 86_400,
        "Long cruise (180 days)": 180,
    }
    content.add_widget(_wrapped_label("Trip duration", "16sp", body, bold=True))
    scenario = Spinner(
        text=next(iter(scenarios)), values=tuple(scenarios), size_hint_y=None, height=dp(46),
    )
    content.add_widget(scenario)

    controls = (
        ("Supplies used less", "%", 75, 50, 5),
        ("Extra pod equipment", "kg", 150, 20, 1),
        ("Extra electrical power", "W", 500, 150, 10),
        ("Extra crew checks per day", "min", 120, 30, 5),
    )
    sliders = []
    for title, unit, maximum, default, step in controls:
        label = _wrapped_label("", "16sp", body)
        slider = Slider(min=0, max=maximum, value=default, step=step,
                        size_hint_y=None, height=dp(44))
        sliders.append((title, unit, label, slider))
        content.add_widget(label)
        content.add_widget(slider)

    content.add_widget(_wrapped_label("Mission totals", "18sp", accent, bold=True))
    result = _wrapped_label("", "16sp", body)
    content.add_widget(result)
    content.add_widget(_wrapped_label(
        "This fictional budget assumes 1 kg of adjustable supplies per awake day. "
        "The mass change compares those supplies and the added pod equipment. "
        "Electricity and crew time are shown separately. The model excludes extra "
        "power-system mass, shielding and shared life support.",
        "15sp", body,
    ))

    def update_budget(*_):
        for title, unit, label, slider in sliders:
            label.text = f"{title}: {slider.value:.0f}{' ' if unit != '%' else ''}{unit}"
        reduction, equipment_kg, power_w, crew_minutes_per_day = (
            slider.value for _, _, _, slider in sliders
        )
        days = scenarios[scenario.text]
        saved_kg = days * reduction / 100  # baseline of 1 kg per day
        mass_change = equipment_kg - saved_kg
        power_kwh = power_w * 24 * days / 1000
        crew_hours = crew_minutes_per_day * days / 60
        result.text = (
            f"Supplies saved: {saved_kg:,.2f} kg\n"
            f"Net mass change: {mass_change:+,.2f} kg\n"
            f"Extra electricity: {power_kwh:,.2f} kWh\n"
            f"Extra crew time: {crew_hours:,.2f} hours"
        )

    scenario.bind(text=update_budget)
    for _, _, _, slider in sliders:
        slider.bind(value=update_budget)
    update_budget()

    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _make_neuralink_screen(go_back):
    screen = Screen(name="neuralink_simulator")
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)

    panel = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(8),
    )
    panel.add_widget(_wrapped_label(
        "NEURALINK & BCI LABORATORY 2.0",
        "22sp", accent, bold=True
    ))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(
        orientation="vertical",
        spacing=dp(9),
        padding=dp(8),
        size_hint_y=None,
    )
    content.bind(minimum_height=content.setter("height"))

    content.add_widget(_wrapped_label(
        "HOW BRAIN-COMPUTER INTERFACES WORK",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "A brain-computer interface (BCI) measures or records brain "
        "activity, processes patterns in the signals and translates "
        "them into commands for an external device. This offline "
        "laboratory uses invented signals. It does not connect to "
        "a person or record brain activity.",
        "15sp", body
    ))

    topics = {
        "EEG: external brain signals": (
            "Electroencephalography (EEG) measures electrical activity "
            "using sensors placed on the scalp. It is non-invasive, "
            "but signals can be weak and affected by movement and "
            "environmental noise."
        ),
        "Implanted BCI systems": (
            "Some research systems use implanted electrodes to record "
            "neural activity. They can access signals closer to neurons "
            "than scalp EEG, but require surgery and careful long-term "
            "medical and engineering oversight."
        ),
        "Neural signal decoding": (
            "Software analyses recorded signals and looks for patterns "
            "associated with an intended action. Algorithms must manage "
            "noise, uncertainty, calibration and changing signal quality."
        ),
        "Neuralink PRIME study": (
            "Neuralink's PRIME study is an investigational clinical "
            "programme studying an implanted brain-computer interface. "
            "Research aims, trial status and demonstrated outcomes "
            "must be distinguished. This simulator does not reproduce "
            "the Neuralink device or its clinical performance."
        ),
        "Accessibility applications": (
            "BCI research explores ways to help people with paralysis "
            "interact with computers and assistive technologies. "
            "Potential applications must not be confused with guaranteed "
            "individual outcomes."
        ),
        "Privacy, consent and safety": (
            "Brain recordings are sensitive information. People must "
            "have meaningful control over collection, access, storage "
            "and sharing. Implantable systems also require clinical "
            "oversight, risk management and informed consent."
        ),
    }

    content.add_widget(_wrapped_label(
        "1. EXPLORE THE TECHNOLOGY",
        "18sp", accent, bold=True
    ))
    topic_spinner = Spinner(
        text="EEG: external brain signals",
        values=tuple(topics.keys()),
        size_hint_y=None,
        height=dp(48),
    )
    topic_details = _wrapped_label(
        topics["EEG: external brain signals"],
        "15sp", body
    )

    def update_topic(_spinner, selected):
        topic_details.text = topics[selected]

    topic_spinner.bind(text=update_topic)
    content.add_widget(topic_spinner)
    content.add_widget(topic_details)

    content.add_widget(_wrapped_label(
        "2. EXPERIMENTAL SIGNAL DECODER",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "The simulated intended direction begins with 75 points. "
        "Noise creates an opposing signal. Change the noise and "
        "minimum lead to see how a simple decoder behaves.",
        "15sp", body
    ))

    cursor = _wrapped_label("", "20sp", accent, bold=True)
    status = _wrapped_label(
        "Adjust the controls, then try moving the cursor.",
        "15sp", body
    )
    moves = BoxLayout(
        spacing=dp(8),
        size_hint_y=None,
        height=dp(48),
    )

    noise_label = _wrapped_label("", "15sp", body)
    noise = Slider(
        min=0, max=100, value=20, step=5,
        size_hint_y=None, height=dp(44),
    )
    lead_label = _wrapped_label("", "15sp", body)
    lead = Slider(
        min=5, max=75, value=30, step=5,
        size_hint_y=None, height=dp(44),
    )

    for widget in (
        cursor, status, moves,
        noise_label, noise, lead_label, lead,
    ):
        content.add_widget(widget)

    position = 2

    def show_cursor():
        track = "   ".join(
            "●" if cell == position else "○"
            for cell in range(5)
        )
        cursor.text = f"Cursor {position + 1} of 5\n{track}"

    def update_settings(*_):
        noise_label.text = f"Signal noise: {noise.value:.0f} points"
        lead_label.text = (
            f"Minimum lead required: {lead.value:.0f} points"
        )

    def move(direction, _button):
        nonlocal position
        margin = 75 - noise.value

        if abs(margin) < lead.value:
            status.text = (
                f"Cursor held. Signal lead: {abs(margin):.0f} points. "
                "The decoder requires a stronger lead."
            )
            return

        decoded = direction if margin > 0 else -direction
        next_position = max(0, min(4, position + decoded))

        if next_position == position:
            status.text = "The cursor reached the edge."
        elif decoded == direction:
            status.text = "The intended direction was decoded."
        else:
            status.text = (
                "Noise won. The cursor moved in the opposite direction."
            )

        position = next_position
        show_cursor()

    for title, direction in (("Try left", -1), ("Try right", 1)):
        button = Button(text=title)
        button.bind(on_release=partial(move, direction))
        moves.add_widget(button)

    noise.bind(value=update_settings)
    lead.bind(value=update_settings)
    show_cursor()
    update_settings()

    content.add_widget(_wrapped_label(
        "3. UNDERSTANDING THE RESULTS",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "A stricter threshold can reduce unwanted movements but may "
        "also reject intended commands. Real BCI systems are more "
        "complex and require careful testing, calibration and "
        "individualised assessment. These points are invented "
        "teaching values, not measured neural signals.",
        "15sp", body
    ))

    content.add_widget(_wrapped_label(
        "4. ETHICS AND HUMAN CONTROL",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "People must retain control over their participation and "
        "their neural data. Important questions include informed "
        "consent, privacy, cybersecurity, device reliability, "
        "accessibility and the right to withdraw.",
        "15sp", body
    ))

    content.add_widget(_wrapped_label(
        "5. MEDICAL AND SCIENTIFIC BOUNDARIES",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "This is an educational simulation, not a medical device, "
        "diagnostic tool or treatment. It does not connect to Neuralink, "
        "EEG equipment or implanted devices. Clinical claims must be "
        "supported by published evidence and trial information.",
        "15sp", body
    ))

    content.add_widget(_wrapped_label(
        "STARCORE SCIENCE LABORATORY",
        "17sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Knowledge without financial barriers. Never sacrifice "
        "honesty, accessibility or educational value for commercial gain.",
        "14sp", body
    ))

    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(
        text="Back",
        size_hint_y=None,
        height=dp(48),
    )
    back.bind(on_release=go_back)
    panel.add_widget(back)

    screen.add_widget(panel)
    return screen

def _make_stargate_screen(go_back):
    screen = Screen(name="mini_stargate")
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    panel.add_widget(_wrapped_label("Mini Stargate", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Command Centre · Offline simulation\n"
        "Set a virtual power budget. Each route costs a different number of training points.",
        "16sp", body,
    ))

    missions = {
        "Earth orbit": (25, "Survey cloud cover for Space Lab."),
        "Lunar orbit": (55, "Survey possible landing sites for Space Lab."),
        "Mars orbit": (80, "Survey the surface for Space Lab."),
    }
    content.add_widget(_wrapped_label("Destination", "16sp", body, bold=True))
    destination = Spinner(
        text="Earth orbit", values=tuple(missions), size_hint_y=None, height=dp(46),
    )
    content.add_widget(destination)
    power_label = _wrapped_label("", "16sp", body)
    power = Slider(min=0, max=100, value=60, step=5, size_hint_y=None, height=dp(44))
    route = _wrapped_label("", "16sp", body)
    for widget in (power_label, power, route):
        content.add_widget(widget)

    run = Button(text="Run mission", size_hint_y=None, height=dp(48))
    content.add_widget(run)
    status = _wrapped_label("Ready for a training run.", "17sp", accent, bold=True)
    content.add_widget(status)
    content.add_widget(_wrapped_label("Mission log · This session", "18sp", accent, bold=True))
    log = _wrapped_label("No missions run yet.", "16sp", body)
    content.add_widget(log)
    entries = []

    def update_route(*_):
        required, objective = missions[destination.text]
        power_label.text = f"Power budget: {power.value:.0f} points"
        route.text = f"Route cost: {required} points\n{objective}"

    def run_mission(_button):
        target = destination.text
        required, _ = missions[target]
        balance = int(power.value) - required
        if balance < 0:
            message = f"Mission held. Add {-balance} power points to reach {target}."
            entry = f"{target} · Held"
        else:
            message = (
                f"Mission complete. Arrived in {target.lower()} with {balance} "
                "power points spare. Space Lab received the survey."
            )
            entry = f"{target} · Complete · {balance} points spare"
        status.text = message
        entries.insert(0, entry)
        del entries[3:]
        log.text = "\n".join(entries)

    destination.bind(text=update_route)
    power.bind(value=update_route)
    run.bind(on_release=run_mission)
    update_route()

    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _make_time_dilation_screen(go_back):
    screen = Screen(name="time_dilation_lab")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Time Dilation Lab", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Imagine you and a friend start with matching clocks. You fly out and back "
        "at the same speed on both legs. Your friend stays on Earth. Compare clocks "
        "when you meet again.", "16sp", body,
    ))

    speed_label = _wrapped_label("", "16sp", body)
    speed = Slider(min=0, max=99, value=80, step=1, size_hint_y=None, height=dp(44))
    duration_label = _wrapped_label("", "16sp", body)
    duration = Slider(min=1, max=30, value=10, step=1, size_hint_y=None, height=dp(44))
    result = _wrapped_label("", "17sp", accent, bold=True)
    for widget in (speed_label, speed, duration_label, duration, result):
        content.add_widget(widget)

    def update_clocks(*_):
        earth_years = duration.value
        speed_fraction = speed.value / 100
        traveller_years = earth_years * sqrt(1 - speed_fraction ** 2)
        speed_label.text = f"Ship speed: {speed.value:.0f}% of light speed"
        duration_label.text = f"Round trip as measured on Earth: {earth_years:.0f} years"
        result.text = (
            f"Earth clock: {earth_years:.2f} years\n"
            f"Ship clock: {traveller_years:.2f} years\n"
            f"The traveller ages {earth_years - traveller_years:.2f} years less."
        )

    speed.bind(value=update_clocks)
    duration.bind(value=update_clocks)
    update_clocks()
    content.add_widget(_wrapped_label(
        "Your heartbeat and clock feel normal onboard. Both follow the time you "
        "experience. The calculation assumes instant changes of speed and ignores gravity.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _make_terafab_screen(go_back):
    screen = Screen(name="terafab_simulator")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("TeraFab Simulator", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Supply a research rocket’s electronics. Chips read sensors, monitor power "
        "and help send measurements back to the ground.",
        "16sp", body,
    ))

    dies_per_wafer = 200
    chips_per_kit = 20
    kit_target = 4_000
    content.add_widget(_wrapped_label(
        f"Training scenario: {dies_per_wafer} chips per wafer, {chips_per_kit} chips "
        f"per kit. Aim to supply {kit_target:,} kits per day.",
        "15sp", body,
    ))

    wafer_label = _wrapped_label("", "16sp", body, bold=True)
    wafers = Slider(min=0, max=1000, value=500, step=10, size_hint_y=None, height=dp(44))
    yield_label = _wrapped_label("", "16sp", body, bold=True)
    wafer_yield = Slider(min=0, max=100, value=80, step=1, size_hint_y=None, height=dp(44))
    screening_label = _wrapped_label("", "16sp", body, bold=True)
    screening = Slider(min=0, max=100, value=90, step=1, size_hint_y=None, height=dp(44))
    result = _wrapped_label("", "17sp", accent, bold=True)
    for widget in (wafer_label, wafers, yield_label, wafer_yield, screening_label, screening, result):
        content.add_widget(widget)

    def update_production(*_):
        wafer_count = int(wafers.value)
        yield_percent = int(wafer_yield.value)
        screening_percent = int(screening.value)
        chips_made = wafer_count * dies_per_wafer
        working_chips = chips_made * yield_percent // 100
        screened_chips = working_chips * screening_percent // 100
        kits = screened_chips // chips_per_kit

        wafer_label.text = f"Wafers processed per day: {wafer_count:,}"
        yield_label.text = f"Wafer yield (chips that work): {yield_percent}%"
        screening_label.text = f"Screening pass rate: {screening_percent}%"
        target_status = f"Target met ({kit_target:,} kits/day)"
        if kits < kit_target:
            target_status = f"Target shortfall: {kit_target - kits:,} kits/day"

        result.text = (
            f"Chips made: {chips_made:,}/day\n"
            f"Working chips: {working_chips:,}/day\n"
            f"Chips passing screening: {screened_chips:,}/day\n"
            f"Complete electronics kits: {kits:,}/day\n"
            f"{target_status}"
        )

    wafers.bind(value=update_production)
    wafer_yield.bind(value=update_production)
    screening.bind(value=update_production)
    update_production()
    content.add_widget(_wrapped_label(
        "A working chip can still fail a later screening test. This simplified, "
        "offline model uses fictional rates and kit sizes. Actual space hardware "
        "needs mission-specific testing.",
        "15sp", body,
    ))

    content.add_widget(_wrapped_label("Perspex prototype cover", "19sp", accent, bold=True))
    content.add_widget(_wrapped_label(
        "For a ground-test electronics box, a clear Perspex offcut would let you "
        "see the circuit board and indicator lights through the cover. Compare "
        "the mass of two covers using the same volume of material.",
        "16sp", body,
    ))

    perspex_density = 1.19
    aluminium_density = 2.70
    volume_label = _wrapped_label("", "16sp", body, bold=True)
    volume = Slider(min=25, max=250, value=100, step=5, size_hint_y=None, height=dp(44))
    material_result = _wrapped_label("", "17sp", accent, bold=True)
    for widget in (volume_label, volume, material_result):
        content.add_widget(widget)

    def update_cover_mass(*_):
        volume_cm3 = volume.value
        perspex_mass = volume_cm3 * perspex_density
        aluminium_mass = volume_cm3 * aluminium_density
        volume_label.text = f"Material volume per cover: {volume_cm3:.0f} cm³"
        material_result.text = (
            f"Cast Perspex: {perspex_mass:.1f} g\n"
            f"Aluminium: {aluminium_mass:.1f} g\n"
            f"Mass saved with Perspex: {aluminium_mass - perspex_mass:.1f} g"
        )

    volume.bind(value=update_cover_mass)
    update_cover_mass()
    content.add_widget(_wrapped_label(
        "Mass = volume × density. Check stiffness and heat resistance separately. "
        "Typical densities: 1.19 g/cm³ (Perspex cast acrylic sheet data) and "
        "2.70 g/cm³ (Royal Society of Chemistry aluminium data).",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen



def _make_terafab_fabrication_screen(go_back):
    screen = Screen(name="terafab_fabrication_lab")
    panel = BoxLayout(
        orientation="vertical",
        padding=dp(16),
        spacing=dp(8),
    )
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)

    panel.add_widget(_wrapped_label(
        "TERAFAB Semiconductor Laboratory",
        "22sp", accent, bold=True
    ))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(
        orientation="vertical",
        spacing=dp(9),
        size_hint_y=None,
    )
    content.bind(minimum_height=content.setter("height"))

    content.add_widget(_wrapped_label(
        "Explore the main stages of modern semiconductor manufacturing. "
        "Select each stage to learn how silicon becomes a working processor.",
        "16sp", body,
    ))

    stages = [
        (
            "1. Silicon purification and wafer preparation",
            "Silicon is refined to electronic-grade purity. A single-crystal "
            "ingot can be grown, sliced into thin wafers, ground and polished. "
            "The finished wafer provides the foundation for integrated circuits."
        ),
        (
            "2. Oxidation and thin-film deposition",
            "Very thin material layers are formed on the wafer. Thermal "
            "oxidation can grow silicon dioxide. Deposition methods such as "
            "CVD, PVD and ALD add insulating, conducting or semiconductor films."
        ),
        (
            "3. Photolithography",
            "A light-sensitive photoresist is applied to the wafer. A patterned "
            "reticle is aligned and exposed using a lithography system. The "
            "resist is developed to reveal a microscopic pattern."
        ),
        (
            "4. Etching",
            "Selected material is removed to transfer the pattern into "
            "underlying layers. Processes include wet chemical etching and "
            "dry plasma etching. Selectivity and dimensional accuracy matter."
        ),
        (
            "5. Doping and ion implantation",
            "Controlled impurities alter the electrical properties of silicon. "
            "Ion implantation or diffusion can form regions with different "
            "electrical behaviour. Annealing helps repair damage and activate "
            "the dopants."
        ),
        (
            "6. Transistors and interconnects",
            "Repeated fabrication steps create transistor structures and "
            "electrical connections. Modern chips may use FinFET or gate-all-"
            "around transistor designs, with many layers of metal wiring."
        ),
        (
            "7. Testing and advanced packaging",
            "Wafers are electrically tested before individual dies are cut. "
            "Working dies are packaged and connected to external circuits. "
            "Final testing checks performance, power use and reliability."
        ),
    ]

    stage_title = _wrapped_label(
        stages[0][0], "18sp", accent, bold=True
    )
    stage_description = _wrapped_label(
        stages[0][1], "16sp", body
    )

    content.add_widget(_wrapped_label(
        "FABRICATION STAGES",
        "18sp", accent, bold=True
    ))

    def make_stage_callback(title, description):
        def select_stage(*_):
            stage_title.text = title
            stage_description.text = description
        return select_stage

    for title, description in stages:
        stage_button = Button(
            text=title,
            size_hint_y=None,
            height=dp(48),
        )
        stage_button.bind(
            on_release=make_stage_callback(title, description)
        )
        content.add_widget(stage_button)

    content.add_widget(stage_title)
    content.add_widget(stage_description)

    content.add_widget(_wrapped_label(
        "IMPORTANT: REAL FABRICATION",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "These stages are a simplified learning sequence. Real chip "
        "manufacturing repeats deposition, lithography, etching, cleaning "
        "and other processes many times. The exact sequence depends on "
        "the chip design and fabrication technology.",
        "15sp", body,
    ))

    content.add_widget(_wrapped_label(
        "KNOWLEDGE CHECK",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Which process transfers a circuit pattern onto photoresist?",
        "16sp", body,
    ))

    quiz_result = _wrapped_label(
        "Choose an answer below.",
        "16sp", accent, bold=True
    )

    def answer_quiz(correct):
        if correct:
            quiz_result.text = (
                "Correct! Photolithography uses patterned exposure "
                "and resist development."
            )
        else:
            quiz_result.text = (
                "Not quite. Etching removes material. Photolithography "
                "creates the patterned resist used to guide later steps."
            )

    correct_button = Button(
        text="Photolithography",
        size_hint_y=None,
        height=dp(46),
    )
    correct_button.bind(
        on_release=lambda *_: answer_quiz(True)
    )
    content.add_widget(correct_button)

    wrong_button = Button(
        text="Etching",
        size_hint_y=None,
        height=dp(46),
    )
    wrong_button.bind(
        on_release=lambda *_: answer_quiz(False)
    )
    content.add_widget(wrong_button)
    content.add_widget(quiz_result)

    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(
        text="Back",
        size_hint_y=None,
        height=dp(48),
    )
    back.bind(on_release=go_back)
    panel.add_widget(back)

    screen.add_widget(panel)
    return screen



def _make_solar_ring_lab_screen(go_back):
    screen = Screen(name="solar_ring_lab")
    panel = BoxLayout(
        orientation="vertical",
        padding=dp(14),
        spacing=dp(8),
    )
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)

    panel.add_widget(_wrapped_label(
        "STARCORE SOLAR RING 2.0",
        "22sp", accent, bold=True
    ))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(
        orientation="vertical",
        spacing=dp(8),
        size_hint_y=None,
    )
    content.bind(minimum_height=content.setter("height"))

    content.add_widget(_wrapped_label(
        "ORBITAL SOLAR POWER ENGINEERING LABORATORY",
        "17sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Explore a theoretical network of orbital solar collectors. "
        "Adjust the engineering parameters and observe estimated "
        "electrical power at a ground receiver.",
        "15sp", body
    ))

    content.add_widget(_wrapped_label(
        "LIVE MODEL CONTROLS",
        "18sp", accent, bold=True
    ))

    controls = []

    def add_control(title, minimum, maximum, step, initial, display):
        label = _wrapped_label(
            title + ": " + display(initial),
            "15sp", body
        )
        slider = Slider(
            min=minimum,
            max=maximum,
            step=step,
            value=initial,
            size_hint_y=None,
            height=dp(38),
        )
        controls.append((slider, label, title, display))
        content.add_widget(label)
        content.add_widget(slider)

    add_control("Collector area per satellite (m²)",
                1000, 100000, 1000, 20000,
                lambda v: f"{v:,.0f}")
    add_control("Number of satellites",
                1, 100, 1, 10,
                lambda v: f"{int(round(v))}")
    add_control("Solar panel efficiency",
                0.10, 0.40, 0.01, 0.30,
                lambda v: f"{v * 100:.0f}%")
    add_control("Transmission efficiency",
                0.10, 0.90, 0.01, 0.60,
                lambda v: f"{v * 100:.0f}%")
    add_control("Ground receiver efficiency",
                0.50, 0.95, 0.01, 0.85,
                lambda v: f"{v * 100:.0f}%")

    result_label = _wrapped_label(
        "Adjust the controls to calculate power.",
        "16sp", accent, bold=True
    )
    content.add_widget(_wrapped_label(
        "POWER CALCULATION",
        "18sp", accent, bold=True
    ))
    content.add_widget(result_label)

    def recalculate(*_):
        area = controls[0][0].value
        satellites = round(controls[1][0].value)
        panel_efficiency = controls[2][0].value
        transmission_efficiency = controls[3][0].value
        receiver_efficiency = controls[4][0].value

        irradiance = 1361.0
        sunlight_power = irradiance * area * satellites
        electrical_power = sunlight_power * panel_efficiency
        transmitted_power = electrical_power * transmission_efficiency
        received_power = transmitted_power * receiver_efficiency

        for slider, label, title, display in controls:
            label.text = title + ": " + display(slider.value)

        result_label.text = (
            f"Solar energy incident on collectors: "
            f"{sunlight_power / 1e6:.3f} MW\n"
            f"Electrical power generated: "
            f"{electrical_power / 1e6:.3f} MW\n"
            f"Power after transmission: "
            f"{transmitted_power / 1e6:.3f} MW\n"
            f"Usable receiver output: "
            f"{received_power / 1e6:.3f} MW\n\n"
            f"Modelled overall efficiency: "
            f"{panel_efficiency * transmission_efficiency * receiver_efficiency * 100:.2f}%"
        )

    for slider, label, title, display in controls:
        slider.bind(value=recalculate)

    recalculate()

    content.add_widget(_wrapped_label(
        "ENGINEERING LESSONS",
        "18sp", accent, bold=True
    ))

    lessons = [
        ("1. Orbital collectors",
         "Large photovoltaic arrays collect sunlight in orbit. "
         "Collector area and orientation influence available energy."),
        ("2. Power conversion",
         "Photovoltaic cells convert part of incident sunlight into "
         "electricity. Efficiency and operating temperature matter."),
        ("3. Thermal management",
         "Equipment generates waste heat. Radiators and thermal "
         "control systems help maintain safe operating temperatures."),
        ("4. Wireless transmission",
         "Microwave or laser systems could transmit energy towards "
         "receivers. Beam control, safety and conversion losses matter."),
        ("5. Ground receiving stations",
         "Rectennas can convert received microwave energy into "
         "electrical power. Weather and receiver design affect performance."),
        ("6. Orbital maintenance",
         "Station keeping, radiation exposure, replacement missions "
         "and debris avoidance create significant engineering challenges."),
    ]

    lesson_title = _wrapped_label(
        lessons[0][0], "17sp", accent, bold=True
    )
    lesson_description = _wrapped_label(
        lessons[0][1], "15sp", body
    )

    for title, description in lessons:
        button = Button(
            text=title,
            size_hint_y=None,
            height=dp(46),
        )

        def select_lesson(instance, selected_title=title,
                          selected_description=description):
            lesson_title.text = selected_title
            lesson_description.text = selected_description

        button.bind(on_release=select_lesson)
        content.add_widget(button)

    content.add_widget(lesson_title)
    content.add_widget(lesson_description)

    content.add_widget(_wrapped_label(
        "KNOWLEDGE CHECK",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Which component converts received microwave energy "
        "into electrical power?",
        "15sp", body
    ))

    quiz_result = _wrapped_label(
        "Choose an answer.",
        "15sp", accent, bold=True
    )

    def answer_quiz(correct):
        if correct:
            quiz_result.text = (
                "Correct! A rectenna receives microwave energy "
                "and converts it into electricity."
            )
        else:
            quiz_result.text = (
                "Not quite. The rectenna is the receiving and "
                "conversion system."
            )

    for answer, correct in [
        ("Rectenna", True),
        ("Orbital radiator", False),
        ("Solar tracking camera", False),
    ]:
        button = Button(
            text=answer,
            size_hint_y=None,
            height=dp(44),
        )
        button.bind(
            on_release=lambda instance, value=correct: answer_quiz(value)
        )
        content.add_widget(button)

    content.add_widget(quiz_result)

    content.add_widget(_wrapped_label(
        "MODEL LIMITATIONS",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Reference solar irradiance: approximately 1,361 W/m². "
        "This simplified model assumes constant illumination and "
        "does not account for eclipses, pointing, orbital geometry, "
        "degradation, atmospheric losses or detailed thermal behaviour. "
        "It is an educational calculation, not a validated spacecraft "
        "design or operational energy forecast. No real orbital "
        "solar ring or live spacecraft telemetry is connected.",
        "14sp", body
    ))

    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(
        text="Back",
        size_hint_y=None,
        height=dp(48),
    )
    back.bind(on_release=go_back)
    panel.add_widget(back)

    screen.add_widget(panel)
    return screen


def _make_recovery_screen(go_back):
    screen = Screen(name="stasis_recovery")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Stasis Recovery", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Fictional training mission. Keep an awake crew member at the controls "
        "while the other astronaut recovers.",
        "16sp", body,
    ))

    # Each check has two decisions, with the safer decision listed first here.
    waking = (
        "Waking", "The astronaut opens their eyes. How do you check they are responding?",
        "Ask a simple question", "Hand over flight control",
        "They answer the robot. The awake crew member remains at the controls.",
        "Open eyes are only one observation. Check for a meaningful response.",
    )
    stabilising = (
        "Stabilising", "The pod can report how breathing and circulation are changing.",
        "Review the pod readings", "Continue after one reply",
        "The fictional pod readings are steady. Continue to the practice task.",
        "A reply confirms responsiveness. The pod readings tell you how the body is doing.",
    )
    robot_failure = (
        "Stabilising", "The robot has lost its link. The pod has an independent local display.",
        "Check the local pod display", "Wait for Earth to reply",
        "The awake crew reads the pod locally. The fictional readings are steady.",
        "The Earth link is down. The awake crew can check the pod immediately.",
    )
    retry = (
        "Returning to duty", "The astronaut is awake but misses part of a practice task.",
        "Allow recovery and retry", "Hand over flight control",
        "The awake crew stays in control. After more simulated recovery time, the astronaut retries.",
        "Waking and completing a task are separate milestones. Keep the awake crew in control.",
    )
    handover = (
        "Returning to duty", "The astronaut completes the practice task successfully.",
        "Ask the awake crew to review", "Let the robot decide alone",
        "The awake crew reviews the checks and approves the fictional handover.",
        "The awake crew is responsible for deciding when to hand over.",
    )
    scenarios = {
        "Slow recovery": ((waking, stabilising, retry, handover),
                          "Earth link: delayed", "Report sent. An Earth reply will take time."),
        "Robot loses contact": ((waking, robot_failure, handover),
                                "Earth link: unavailable", "Report queued for the next connection."),
        "Near Earth training": ((waking, stabilising, handover),
                                "Earth link: training relay online", "Report sent via the training relay."),
    }
    mode = Spinner(text="Slow recovery", values=tuple(scenarios),
                   size_hint_y=None, height=dp(48))
    content.add_widget(mode)
    link = _wrapped_label("", "15sp", body)
    content.add_widget(link)
    send_report = Button(text="Send status report", size_hint_y=None, height=dp(48))
    content.add_widget(send_report)

    stage_label = _wrapped_label("", "19sp", accent, bold=True)
    prompt = _wrapped_label("", "17sp", body)
    decisions = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    options = [Button() for _ in range(2)]
    for button in options:
        decisions.add_widget(button)
    feedback = _wrapped_label("", "16sp", accent)
    for widget in (stage_label, prompt, decisions, feedback):
        content.add_widget(widget)

    stage = 0

    def show_stage():
        checks, _, _ = scenarios[mode.text]
        complete = stage == len(checks)
        decisions.disabled = complete
        decisions.opacity = 0 if complete else 1
        decisions.height = dp(0 if complete else 104)
        if complete:
            stage_label.text = "Recovery complete"
            prompt.text = "The simulated astronaut has returned to duty."
            return

        phase, question, correct, alternative, _, _ = checks[stage]
        stage_label.text = phase
        prompt.text = question
        choices = (correct, alternative) if stage % 2 == 0 else (alternative, correct)
        for button, choice in zip(options, choices):
            button.text = choice

    def choose(button):
        nonlocal stage
        checks, _, _ = scenarios[mode.text]
        if stage == len(checks):
            return
        _, _, correct, _, passed, hint = checks[stage]
        if button.text != correct:
            feedback.text = hint
            return
        feedback.text = passed
        stage += 1
        show_stage()

    def reset(*_):
        nonlocal stage
        stage = 0
        _, link_status, _ = scenarios[mode.text]
        link.text = link_status
        feedback.text = ""
        scroll.scroll_y = 1
        show_stage()

    def report(_button):
        _, link_status, result = scenarios[mode.text]
        link.text = f"{link_status}\n{result}"

    for button in options:
        button.bind(on_release=choose)
    send_report.bind(on_release=report)
    mode.bind(text=reset)
    reset()

    content.add_widget(_wrapped_label(
        "Starlink is an Earth-orbit network. A Mars mission can face long signal "
        "delays or outages, so recovery checks run aboard the ship. "
        "Deep synthetic torpor for humans remains a research concept.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    footer = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
    back = Button(text="Back")
    back.bind(on_release=go_back)
    footer.add_widget(back)
    restart = Button(text="Restart scenario")
    restart.bind(on_release=reset)
    footer.add_widget(restart)
    panel.add_widget(footer)
    screen.add_widget(panel)
    return screen


def _water_budget(crew, days, recovery_percent):
    """Return launch water, water without recycling, and outage endurance."""
    daily_use = crew * 3
    unrecovered_daily = daily_use * (100 - recovery_percent) / 100
    launch_water = daily_use + (days - 1) * unrecovered_daily
    return launch_water, daily_use * days, launch_water / daily_use


def _make_life_support_screen(go_back):
    screen = Screen(name="spacecraft_life_support")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Spacecraft Life Support", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "How much water would you pack for your crew? Change the mission and see "
        "how much a recycler saves. Then see what happens if it fails at launch.",
        "16sp", body,
    ))

    crew_label = _wrapped_label("", "16sp", body)
    crew = Slider(min=1, max=12, value=4, step=1, size_hint_y=None, height=dp(44))
    days_label = _wrapped_label("", "16sp", body)
    days = Slider(min=1, max=180, value=30, step=1, size_hint_y=None, height=dp(44))
    recovery_label = _wrapped_label("", "16sp", body)
    recovery = Slider(min=0, max=100, value=90, step=1, size_hint_y=None, height=dp(44))
    budget = _wrapped_label("", "17sp", accent, bold=True)
    outage = _wrapped_label("", "17sp", body)
    for widget in (crew_label, crew, days_label, days, recovery_label, recovery, budget, outage):
        content.add_widget(widget)

    def update_budget(*_):
        crew_label.text = f"Crew size: {crew.value:.0f}"
        days_label.text = f"Journey length (days): {days.value:.0f}"
        recovery_label.text = f"Water recovered: {recovery.value:.0f}%"
        launch, without, outage_days = _water_budget(crew.value, days.value, recovery.value)
        budget.text = (
            f"Water to load at launch: {launch:,.1f} L\n"
            f"Water needed without recycling: {without:,.1f} L"
        )
        outage.text = (
            f"If the recycler fails at launch, the same supply lasts "
            f"{outage_days:,.1f} of {days.value:.0f} days."
        )

    crew.bind(value=update_budget)
    days.bind(value=update_budget)
    recovery.bind(value=update_budget)
    update_budget()

    content.add_widget(_wrapped_label(
        "This educational model assumes each person uses 3 L per day. Recovered "
        "water is available the next day, so the tanks start with a full day of "
        "water even at 100% recovery. The model includes no emergency reserve.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _power_budget(solar_kw, battery_kwh, sunlight_hours, science_kw, solar_factor):
    """Idealised 24-hour electrical model; no conversion or storage losses."""
    essential_kw, oxygen_kw, water_kw = 0.8, 0.7, 0.5
    load_kw = essential_kw + oxygen_kw + water_kw + science_kw
    effective_solar_kw = solar_kw * solar_factor
    generated_kwh = effective_solar_kw * sunlight_hours
    demand_kwh = load_kw * 24
    dark_hours = 24 - sunlight_hours
    dark_kwh = load_kw * dark_hours
    # Assume a full battery at the start of darkness, followed by sunlight.
    after_dark = max(0, battery_kwh - dark_kwh)
    dark_shortfall = max(0, dark_kwh - battery_kwh)
    sun_net = (effective_solar_kw - load_kw) * sunlight_hours
    after_sun = min(battery_kwh, max(0, after_dark + sun_net))
    sun_shortfall = max(0, -sun_net - after_dark)
    sustainable = (
        generated_kwh + 1e-9 >= demand_kwh
        and battery_kwh + 1e-9 >= dark_kwh
    )
    return {
        "load": load_kw, "generation": generated_kwh, "demand": demand_kwh,
        "dark_hours": dark_hours, "dark_kwh": dark_kwh, "after_dark": after_dark,
        "after_sun": after_sun, "shortfall": dark_shortfall + sun_shortfall,
        "sustainable": sustainable, "outage_hours": battery_kwh / load_kw,
    }


def _make_power_management_screen(go_back):
    screen = Screen(name="spacecraft_power")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Spacecraft Power Management", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Balance solar generation, battery storage and onboard electricity "
        "use. Try a solar failure and reduce the optional science load.",
        "16sp", body,
    ))
    labels = []
    controls = []
    settings = (
        ("Solar array output in sunlight", 0, 20, 8, 0.5),
        ("Battery capacity", 0, 100, 40, 1),
        ("Sunlight per 24-hour cycle", 0, 24, 12, 1),
        ("Optional science equipment", 0, 5, 1, 0.5),
    )
    for title, low, high, default, step in settings:
        label = _wrapped_label(title, "16sp", body)
        control = Slider(min=low, max=high, value=default, step=step,
                         size_hint_y=None, height=dp(44))
        labels.append(label)
        controls.append(control)
        content.add_widget(label)
        content.add_widget(control)

    content.add_widget(_wrapped_label("Solar array condition", "16sp", body))
    modes = {"Normal output": 1.0, "50% output": 0.5, "Complete solar outage": 0.0}
    mode = Spinner(text="Normal output", values=tuple(modes),
                   size_hint_y=None, height=dp(48))
    content.add_widget(mode)

    status = _wrapped_label("", "19sp", accent, bold=True)
    totals = _wrapped_label("", "17sp", body)
    battery_label = _wrapped_label("", "16sp", body)
    battery_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(18))
    details = _wrapped_label("", "16sp", body)
    for widget in (status, totals, battery_label, battery_bar, details):
        content.add_widget(widget)

    def update_power(*_):
        solar, battery, daylight, science = (control.value for control in controls)
        for label, (title, _, _, _, _), value, unit in zip(
                labels, settings, (solar, battery, daylight, science),
                ("kW", "kWh", "h", "kW")):
            label.text = f"{title}: {value:g} {unit}"
        result = _power_budget(solar, battery, daylight, science, modes[mode.text])
        if result["shortfall"] > 1e-9:
            status.text = "POWER SHORTFALL in this cycle"
            status.color = (1, 0.42, 0.40, 1)
        elif not result["sustainable"]:
            status.text = "BATTERY DRAIN: not sustainable across repeated cycles"
            status.color = (1, 0.78, 0.35, 1)
        else:
            status.text = "POWER BALANCED in this simplified model"
            status.color = accent
        totals.text = (
            f"Essential systems: 0.8 kW\\n"
            f"Oxygen generation: 0.7 kW | Water recycling: 0.5 kW\\n"
            f"Total demand: {result['load']:.1f} kW\\n"
            f"24-hour generation: {result['generation']:.1f} kWh\\n"
            f"24-hour demand: {result['demand']:.1f} kWh\\n"
            f"Daily energy balance: {result['generation'] - result['demand']:+.1f} kWh"
        )
        battery_label.text = (
            f"Battery after {result['dark_hours']:.0f} h of darkness: "
            f"{result['after_dark']:.1f} / {battery:.1f} kWh"
        )
        battery_bar.value = 100 * result["after_dark"] / battery if battery else 0
        details.text = (
            f"Battery after following sunlight period: {result['after_sun']:.1f} kWh\\n"
            f"Unserved energy in this cycle: {result['shortfall']:.1f} kWh\\n"
            f"Full battery with no solar power: {result['outage_hours']:.1f} hours "
            "at selected loads."
        )

    for control in controls:
        control.bind(value=update_power)
    mode.bind(text=update_power)
    update_power()

    content.add_widget(_wrapped_label(
        "Educational simulation only. All loads are illustrative. The battery "
        "starts full before darkness; the next sunlight period follows. No "
        "efficiency losses, battery ageing, reserves or real spacecraft control "
        "are modelled. Never use this to size a real life-support system.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)
    footer = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
    back = Button(text="Back")
    back.bind(on_release=go_back)
    footer.add_widget(back)
    reset = Button(text="Reset")
    def reset_power(*_):
        for control, (_, _, _, default, _) in zip(controls, settings):
            control.value = default
        mode.text = "Normal output"
        update_power()
    reset.bind(on_release=reset_power)
    footer.add_widget(reset)
    panel.add_widget(footer)
    screen.add_widget(panel)
    return screen


def _navigation_estimate(range_km, speed_kms, drift_ms, correction_pct,
                         fuel_kg, relay_million_km):
    """Straight-line educational navigation, not an orbital flight solution."""
    from math import expm1
    dry_mass_kg = 1000.0
    exhaust_ms = 3000.0
    flight_s = range_km / speed_kms
    before_km = drift_ms * flight_s / 1000
    delta_v = abs(drift_ms) * correction_pct / 100
    # Ideal rocket equation, using total mass before the proposed burn.
    needed_kg = (dry_mass_kg + fuel_kg) * -expm1(-delta_v / exhaust_ms)
    affordable = needed_kg <= fuel_kg + 1e-9
    remaining_drift = drift_ms * (1 - correction_pct / 100) if affordable else drift_ms
    after_km = remaining_drift * flight_s / 1000
    remaining_fuel = max(0, fuel_kg - needed_kg) if affordable else fuel_kg
    light_seconds = relay_million_km * 1000000 / 299792.458
    return {
        "flight_hours": flight_s / 3600, "before_km": before_km,
        "delta_v": delta_v, "fuel_required": needed_kg,
        "affordable": affordable, "after_km": after_km,
        "remaining_fuel": remaining_fuel, "one_way_s": light_seconds,
        "round_trip_s": 2 * light_seconds,
    }


def _make_navigation_screen(go_back):
    screen = Screen(name="spacecraft_navigation")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Navigation & Flight Control", "22sp", accent, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Guide a fictional research spacecraft along a straight-line cruise. "
        "Predict sideways drift, plan a correction and see how much propellant "
        "it would use before reaching the target.", "16sp", body,
    ))
    settings = (
        ("Distance to target", 10000, 1000000, 360000, 10000, "km"),
        ("Forward cruise speed", 1, 40, 20, 1, "km/s"),
        ("Sideways drift speed (signed)", -100, 100, 20, 1, "m/s"),
        ("Correct sideways drift", 0, 100, 100, 5, "%"),
        ("Propellant available", 0, 200, 40, 1, "kg"),
        ("Distance to communications relay", 0, 400, 60, 1, "million km"),
    )
    controls = []
    labels = []
    for title, low, high, default, step, _ in settings:
        label = _wrapped_label(title, "16sp", body)
        slider = Slider(min=low, max=high, value=default, step=step,
                        size_hint_y=None, height=dp(44))
        controls.append(slider)
        labels.append(label)
        content.add_widget(label)
        content.add_widget(slider)

    status = _wrapped_label("", "18sp", accent, bold=True)
    estimate = _wrapped_label("", "17sp", body)
    comms = _wrapped_label("", "16sp", body)
    result = _wrapped_label("", "17sp", body)
    for widget in (status, estimate, comms):
        content.add_widget(widget)
    run = Button(text="Run simulated correction", size_hint_y=None, height=dp(52))
    content.add_widget(run)
    content.add_widget(result)

    def read_estimate():
        return _navigation_estimate(*(control.value for control in controls))

    def update_navigation(*_):
        for control, label, (title, _, _, _, _, unit) in zip(controls, labels, settings):
            label.text = f"{title}: {control.value:,.0f} {unit}"
        prediction = read_estimate()
        if prediction["affordable"]:
            status.text = "CORRECTION AVAILABLE"
            status.color = accent
        else:
            status.text = "INSUFFICIENT PROPELLANT — correction blocked"
            status.color = (1, 0.42, 0.4, 1)
        estimate.text = (
            f"Time to target: {prediction['flight_hours']:.2f} h\n"
            f"Uncorrected sideways miss: {prediction['before_km']:+,.1f} km\n"
            f"Planned change in speed: {prediction['delta_v']:.1f} m/s\n"
            f"Ideal propellant required: {prediction['fuel_required']:.2f} kg"
        )
        comms.text = (
            f"Signal delay to relay: {prediction['one_way_s']:.1f} s one way\n"
            f"Minimum round trip: {prediction['round_trip_s'] / 60:.2f} min "
            "(excluding processing time)"
        )
        result.text = "Ready to run this scenario."

    def run_correction(*_):
        prediction = read_estimate()
        if not prediction["affordable"]:
            result.text = (
                "Simulation: correction not executed.\n"
                f"Projected miss: {prediction['before_km']:+,.1f} km\n"
                f"Propellant remains: {prediction['remaining_fuel']:.2f} kg"
            )
        else:
            outcome = ("Within 1 km of target" if abs(prediction["after_km"]) <= 1
                       else "Residual sideways drift remains")
            result.text = (
                f"Simulation: {outcome}.\n"
                f"Projected miss after correction: {prediction['after_km']:+,.1f} km\n"
                f"Propellant remaining: {prediction['remaining_fuel']:.2f} kg\n"
                "Change the controls to try another independent scenario."
            )

    for control in controls:
        control.bind(value=update_navigation)
    run.bind(on_release=run_correction)
    update_navigation()
    content.add_widget(_wrapped_label(
        "Educational model only: 1,000 kg fictional dry mass and 3,000 m/s "
        "effective exhaust speed. Corrections are instantaneous, speed and "
        "range are constant during each calculation, and gravity, orbital "
        "mechanics, propulsion limits and safety reserves are omitted. "
        "Signal delay is at light speed over a separately chosen relay "
        "distance. This is not real navigation, guidance or spacecraft control.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)
    footer = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
    back = Button(text="Back")
    back.bind(on_release=go_back)
    footer.add_widget(back)
    reset = Button(text="Reset")
    def reset_navigation(*_):
        for control, (_, _, _, default, _, _) in zip(controls, settings):
            control.value = default
        update_navigation()
    reset.bind(on_release=reset_navigation)
    footer.add_widget(reset)
    panel.add_widget(footer)
    screen.add_widget(panel)
    return screen


def _command_mission(crew, days, water, solar, capacity, fuel, correction,
                     science, solar_factor=1.0, recycler_online=True, relay_online=True):
    """Fictional daily energy, water and navigation accounting."""
    days = int(days)
    battery = capacity
    water_start = water
    daily_water = crew * 3.0
    ideal_water, _, _ = _water_budget(crew, days, 90)
    loads = (0.8, 0.7, 0.5 if recycler_online else 0.0, science)
    total_demand = sum(loads)
    power_reference = _power_budget(solar, capacity, 12, science, solar_factor)
    energy_shortfall = [0.0] * 4
    water_shortfall = 0.0
    recycled = 0.0
    alerts = []
    # One planned sideways correction at departure, based on the same
    # idealised navigation model as the standalone lesson.
    target_distance = days * 86400 * 20
    nav = _navigation_estimate(target_distance, 20, 20, correction, fuel, 60)
    if not nav["affordable"]:
        alerts.append("Planned course correction blocked: insufficient propellant.")
    if not relay_online:
        alerts.append("Communications relay unavailable; onboard simulation continues.")
    if not recycler_online:
        alerts.append("Water recycler offline.")
    for day in range(1, days + 1):
        recycler_served = 0.0
        previous_shortfall = sum(energy_shortfall)
        # Darkness precedes daylight; priority loads share the available
        # energy in each 12-hour block. This is energy accounting, not
        # a continuous-time electrical or biomedical model.
        for generated in (0.0, solar * solar_factor * 12):
            available = battery + generated
            for index, load in enumerate(loads):
                requested = load * 12
                supplied = min(requested, available)
                available -= supplied
                energy_shortfall[index] += requested - supplied
                if index == 2:
                    recycler_served += supplied
            battery = min(capacity, max(0.0, available))
        supplied_water = min(water, daily_water)
        water -= supplied_water
        missing = daily_water - supplied_water
        water_shortfall += missing
        recovered = supplied_water * 0.9 * min(1.0, recycler_served / 12)
        recycled += recovered
        # Recovered water enters the supply for the next day.
        water += recovered
        if sum(energy_shortfall) > previous_shortfall + 1e-8 and not any(
                a.startswith("Day") and "power" in a for a in alerts):
            alerts.append(f"Day {day}: power shortage in one or more systems.")
        if missing > 1e-8 and not any("water supply" in a for a in alerts):
            alerts.append(f"Day {day}: water supply cannot meet the modeled demand.")
    if energy_shortfall[0] + energy_shortfall[1] > 1e-8:
        alerts.append("Essential or oxygen-system electrical demand not fully supplied.")
    if energy_shortfall[2] > 1e-8:
        alerts.append("Water recycling reduced by insufficient electrical energy.")
    if energy_shortfall[3] > 1e-8:
        alerts.append("Optional science load curtailed.")
    if abs(nav["after_km"]) > 1:
        alerts.append("Projected sideways miss exceeds the fictional 1 km target window.")
    if battery <= 1e-8:
        alerts.append("Battery empty at mission end.")
    if water <= 1e-8:
        alerts.append("Water tank empty at mission end.")
    return {
        "days": days, "water_start": water_start, "water_end": water,
        "ideal_water": ideal_water, "water_shortfall": water_shortfall,
        "recycled": recycled, "battery": battery, "demand": total_demand * 24 * days,
        "generated": solar * solar_factor * 12 * days,
        "shortfall": sum(energy_shortfall), "system_shortfalls": energy_shortfall,
        "power_reference": power_reference, "navigation": nav, "alerts": alerts,
        "relay_online": relay_online,
    }


def _make_command_centre_screen(go_back):
    screen = Screen(name="spacecraft_command_centre")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Spacecraft Command Centre", "22sp", accent, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(9), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Plan a fictional mission and run its connected systems. Power shortages "
        "can reduce water recycling; longer missions consume more resources. "
        "Each run starts with the selected full battery and supplies.",
        "16sp", body,
    ))
    settings = (
        ("Crew", 1, 12, 4, 1, "people"),
        ("Mission length", 1, 90, 10, 1, "days"),
        ("Water loaded", 0, 500, 40, 5, "L"),
        ("Solar array", 0, 20, 8, 0.5, "kW"),
        ("Battery capacity", 0, 100, 40, 1, "kWh"),
        ("Propellant loaded", 0, 200, 40, 1, "kg"),
        ("Sideways drift correction", 0, 100, 100, 5, "%"),
        ("Optional science equipment", 0, 5, 1, 0.5, "kW"),
    )
    controls, labels = [], []
    for title, low, high, default, step, _ in settings:
        label = _wrapped_label(title, "16sp", body)
        slider = Slider(min=low, max=high, value=default, step=step,
                        size_hint_y=None, height=dp(44))
        labels.append(label)
        controls.append(slider)
        content.add_widget(label)
        content.add_widget(slider)
    conditions = {
        "Normal systems": (1.0, True, True),
        "Solar array at 50%": (0.5, True, True),
        "Complete solar outage": (0.0, True, True),
        "Water recycler failure": (1.0, False, True),
        "Communications relay lost": (1.0, True, False),
    }
    content.add_widget(_wrapped_label("Mission fault scenario", "16sp", body))
    mode = Spinner(text="Normal systems", values=tuple(conditions),
                   size_hint_y=None, height=dp(48))
    content.add_widget(mode)
    run = Button(text="Run mission simulation", size_hint_y=None, height=dp(54))
    content.add_widget(run)
    status = _wrapped_label("", "19sp", accent, bold=True)
    power = _wrapped_label("", "17sp", body)
    battery_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(18))
    water_report = _wrapped_label("", "17sp", body)
    water_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(18))
    navigation = _wrapped_label("", "17sp", body)
    alerts = _wrapped_label("", "16sp", body)
    for widget in (status, power, battery_bar, water_report, water_bar, navigation, alerts):
        content.add_widget(widget)

    def update_inputs(*_):
        for label, control, (title, _, _, _, _, unit) in zip(labels, controls, settings):
            label.text = f"{title}: {control.value:g} {unit}"
        status.text = "Ready — run mission to update the dashboard"
        status.color = accent
        power.text = water_report.text = navigation.text = alerts.text = ""
        battery_bar.value = water_bar.value = 0

    def run_mission(*_):
        values = [control.value for control in controls]
        report = _command_mission(*values, *conditions[mode.text])
        nav = report["navigation"]
        status.text = "MISSION REPORT — " + (
            "ALERTS DETECTED" if report["alerts"] else "NO MODELED ALERTS")
        status.color = (1, 0.65, 0.3, 1) if report["alerts"] else accent
        short = report["system_shortfalls"]
        power.text = (
            f"POWER | {report['days']} days\n"
            f"Generated: {report['generated']:,.1f} kWh\n"
            f"Demand: {report['demand']:,.1f} kWh\n"
            f"Unserved energy: {report['shortfall']:,.1f} kWh\n"
            f"Essential / oxygen / recycler / science unserved: "
            f"{short[0]:.1f} / {short[1]:.1f} / {short[2]:.1f} / {short[3]:.1f} kWh\n"
            f"Ideal battery charge at mission end: {report['battery']:.1f} / {values[4]:.1f} kWh"
        )
        battery_bar.value = 100 * report["battery"] / values[4] if values[4] else 0
        water_report.text = (
            f"LIFE SUPPORT | WATER MODEL\n"
            f"Ideal water to load with 90% recycling: {report['ideal_water']:.1f} L\n"
            f"Water recycled: {report['recycled']:.1f} L\n"
            f"Unserved modeled water demand: {report['water_shortfall']:.1f} L\n"
            f"Water at mission end: {report['water_end']:.1f} L"
        )
        water_bar.value = 100 * report["water_end"] / report["water_start"] if report["water_start"] else 0
        navigation.text = (
            f"NAVIGATION & COMMS\n"
            f"Planned correction: {'executed in model' if nav['affordable'] else 'blocked'}\n"
            f"Propellant remaining: {nav['remaining_fuel']:.2f} kg\n"
            f"Projected sideways miss: {nav['after_km']:+,.1f} km\n"
            + (f"Relay round-trip delay: {nav['round_trip_s'] / 60:.2f} min"
               if report["relay_online"] else "Relay unavailable")
        )
        alerts.text = "SIMULATED ALERT LOG\n" + (
            "\n".join("- " + line for line in report["alerts"])
            if report["alerts"] else "No alerts in this simplified mission.")

    for control in controls:
        control.bind(value=update_inputs)
    mode.bind(text=update_inputs)
    run.bind(on_release=run_mission)
    update_inputs()
    run_mission()

    content.add_widget(_wrapped_label(
        "Classroom model only. Fictional 12 h dark / 12 h sun cycles and ideal "
        "storage, fixed electrical priority, 3 L/person/day model demand, up to "
        "90% recovery and a straight-line 20 km/s cruise. The modeled oxygen "
        "load measures electrical energy only, not oxygen supply or human survival. "
        "No real hardware, reserve planning, health advice or flight control.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)
    footer = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
    back = Button(text="Back")
    back.bind(on_release=go_back)
    footer.add_widget(back)
    reset = Button(text="Reset mission")
    def reset_mission(*_):
        for control, (_, _, _, default, _, _) in zip(controls, settings):
            control.value = default
        mode.text = "Normal systems"
        update_inputs()
        run_mission()
    reset.bind(on_release=reset_mission)
    footer.add_widget(reset)
    panel.add_widget(footer)
    screen.add_widget(panel)
    return screen


def _live_mission_snapshot(config, elapsed_days):
    """Daily telemetry from the same deterministic Command Centre model."""
    if elapsed_days == 0:
        return {
            "days": 0, "battery": config["battery"], "water_end": config["water"],
            "navigation": {"remaining_fuel": config["fuel"], "after_km": 0},
            "generated": 0, "demand": 0, "shortfall": 0, "water_shortfall": 0,
            "recycled": 0, "alerts": [], "relay_online": config["relay_online"],
        }
    return _command_mission(
        config["crew"], elapsed_days, config["water"], config["solar"],
        config["battery"], config["fuel"], config["correction"], config["science"],
        config["solar_factor"], config["recycler_online"], config["relay_online"],
    )


def _make_live_mission_screen(go_back):
    from kivy.clock import Clock
    screen = Screen(name="live_mission_control")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Mission Control Live", "22sp", accent, bold=True))
    status = _wrapped_label("", "18sp", accent, bold=True)
    panel.add_widget(status)
    progress = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(18))
    panel.add_widget(progress)

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    clock_label = _wrapped_label("", "18sp", body)
    content.add_widget(clock_label)
    gauges = []
    for name in ("Battery", "Water", "Propellant"):
        label = _wrapped_label(name, "16sp", body, bold=True)
        bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(18))
        gauges.append((label, bar))
        content.add_widget(label)
        content.add_widget(bar)
    telemetry = _wrapped_label("", "16sp", body)
    log_label = _wrapped_label("", "15sp", body)
    content.add_widget(telemetry)
    content.add_widget(_wrapped_label("Mission event log", "18sp", accent, bold=True))
    content.add_widget(log_label)
    content.add_widget(_wrapped_label("Mission setup", "18sp", accent, bold=True))
    settings = (
        ("Crew", 1, 12, 4, 1, "people"),
        ("Duration", 1, 30, 10, 1, "days"),
        ("Water loaded", 0, 200, 40, 5, "L"),
    )
    controls, labels = [], []
    for title, low, high, default, step, _ in settings:
        label = _wrapped_label(title, "16sp", body)
        slider = Slider(min=low, max=high, value=default, step=step,
                        size_hint_y=None, height=dp(44))
        controls.append(slider)
        labels.append(label)
        content.add_widget(label)
        content.add_widget(slider)

    conditions = {
        "Normal systems": (1.0, True, True),
        "Solar at 50%": (0.5, True, True),
        "Solar outage": (0.0, True, True),
        "Recycler offline": (1.0, False, True),
        "Relay offline": (1.0, True, False),
    }
    content.add_widget(_wrapped_label("Select a mission fault before starting", "16sp", body))
    mode = Spinner(text="Normal systems", values=tuple(conditions),
                   size_hint_y=None, height=dp(48))
    content.add_widget(mode)
    content.add_widget(_wrapped_label(
        "One real second advances one simulated 24-hour day. You can pause or "
        "step forward one day at a time. Fictional 8 kW solar array, 40 kWh "
        "battery, 40 kg propellant, 1 kW optional science load and full "
        "planned sideways correction. All telemetry is calculated offline; "
        "not a live spacecraft feed or real safety system.",
        "15sp", body,
    ))
    scroll.add_widget(content)
    panel.add_widget(scroll)

    row1 = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(46))
    start = Button(text="Start")
    step = Button(text="Step 1 day")
    for widget in (start, step):
        row1.add_widget(widget)
    panel.add_widget(row1)
    row2 = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(46))
    back = Button(text="Back")
    reset = Button(text="Reset")
    for widget in (back, reset):
        row2.add_widget(widget)
    panel.add_widget(row2)

    state = {"day": 0, "config": None, "event": None, "phase": "Ready",
             "log": [], "seen": set()}

    def selected_config():
        crew, days, water = (control.value for control in controls)
        solar_factor, recycler_online, relay_online = conditions[mode.text]
        return {
            "crew": int(crew), "days": int(days), "water": water,
            "solar": 8.0, "battery": 40.0, "fuel": 40.0, "correction": 100.0,
            "science": 1.0, "solar_factor": solar_factor,
            "recycler_online": recycler_online, "relay_online": relay_online,
            "condition": mode.text,
        }

    def add_event(message):
        state["log"].append(f"D{state['day']:02d} | {message}")

    def refresh():
        config = state["config"] or selected_config()
        day = state["day"]
        snap = _live_mission_snapshot(config, day)
        phase = state["phase"]
        status.text = f"{phase.upper()} | Day {day} of {config['days']}"
        status.color = (1, 0.65, 0.3, 1) if snap["alerts"] else accent
        progress.value = 100 * day / config["days"]
        clock_label.text = f"Mission clock: {day:02d} days / {day * 24} simulated hours"
        for (label, bar), name, value, cap, unit in zip(
                gauges, ("Battery", "Water", "Propellant"),
                (snap["battery"], snap["water_end"], snap["navigation"]["remaining_fuel"]),
                (config["battery"], config["water"], config["fuel"]),
                ("kWh", "L", "kg")):
            label.text = f"{name}: {value:.1f} / {cap:.1f} {unit}"
            bar.value = 100 * value / cap if cap else 0
        telemetry.text = (
            f"Energy generated / demanded: {snap['generated']:.1f} / {snap['demand']:.1f} kWh\n"
            f"Unserved energy: {snap['shortfall']:.1f} kWh\n"
            f"Water recycled: {snap['recycled']:.1f} L\n"
            f"Unserved modeled water demand: {snap['water_shortfall']:.1f} L\n"
            f"Relay: {'Available' if snap['relay_online'] else 'Offline'}\n"
            f"Projected sideways drift over elapsed cruise: "
            f"{snap['navigation']['after_km']:+,.1f} km"
        )
        log_label.text = "\n".join(state["log"]) or "Waiting for mission start."
        start.text = {"Ready": "Start", "Running": "Pause", "Paused": "Resume",
                      "Complete": "Complete"}[phase]
        start.disabled = phase == "Complete"
        step.disabled = phase in ("Running", "Complete")
        locked = phase != "Ready"
        for control in controls:
            control.disabled = locked
        mode.disabled = locked

    def cancel_timer():
        if state["event"] is not None:
            state["event"].cancel()
            state["event"] = None

    def begin():
        if state["config"] is None:
            state["config"] = selected_config()
            add_event("Mission initialized: " + state["config"]["condition"])

    def advance(*_):
        begin()
        config = state["config"]
        if state["day"] >= config["days"]:
            return False
        state["day"] += 1
        snap = _live_mission_snapshot(config, state["day"])
        if state["day"] == 1:
            add_event("Departure correction evaluated; propellant updated.")
        # Each new model alert is logged once; end-of-prefix warnings are
        # observations at that elapsed day, rather than future predictions.
        for message in snap["alerts"]:
            if message not in state["seen"]:
                state["seen"].add(message)
                add_event(message.replace("mission end", "current day end"))
        add_event("Daily telemetry received from simulation.")
        if state["day"] >= config["days"]:
            cancel_timer()
            state["phase"] = "Complete"
            add_event("Mission simulation complete.")
        refresh()
        return state["phase"] == "Running"

    def toggle(*_):
        phase = state["phase"]
        if phase == "Complete":
            return
        if phase == "Running":
            cancel_timer()
            state["phase"] = "Paused"
            add_event("Simulation paused.")
        else:
            begin()
            state["phase"] = "Running"
            add_event("Simulation started." if phase == "Ready" else "Simulation resumed.")
            cancel_timer()
            state["event"] = Clock.schedule_interval(advance, 1.0)
        refresh()

    def step_day(*_):
        if state["phase"] in ("Running", "Complete"):
            return
        begin()
        state["phase"] = "Paused"
        advance()

    def reset_mission(*_):
        cancel_timer()
        state.update(day=0, config=None, event=None, phase="Ready", log=[], seen=set())
        refresh()

    def update_setup(*_):
        for label, control, (title, _, _, _, _, unit) in zip(labels, controls, settings):
            label.text = f"{title}: {control.value:g} {unit}"
        if state["phase"] == "Ready":
            refresh()

    def leave_screen(*_):
        if state["phase"] == "Running":
            cancel_timer()
            state["phase"] = "Paused"
            add_event("Paused when leaving Mission Control.")
            refresh()

    def back_to_menu(button):
        leave_screen()
        go_back(button)

    for control in controls:
        control.bind(value=update_setup)
    mode.bind(text=update_setup)
    start.bind(on_release=toggle)
    step.bind(on_release=step_day)
    reset.bind(on_release=reset_mission)
    back.bind(on_release=back_to_menu)
    screen.bind(on_leave=leave_screen)
    update_setup()
    screen.add_widget(panel)
    return screen


def _booster24_result(checks):
    """Classroom progress only; not a real flight readiness assessment."""
    return sum(bool(value) for value in checks)


def _make_booster24_screen(go_back):
    screen = Screen(name="super_heavy_booster_24")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label(
        "Super Heavy Booster 24", "22sp", accent, bold=True))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Booster 24 is a V3 Super Heavy first stage for SpaceX Starship. "
        "On 17 December 2026, SpaceReporting reported that B24 had been moved "
        "onto the launch pad at Kennedy Space Center's Launch Complex 39A, "
        "Florida, ahead of testing. This is a dated report, not live telemetry.",
        "16sp", body))
    content.add_widget(_wrapped_label(
        "What the booster does", "18sp", accent, bold=True))
    content.add_widget(_wrapped_label(
        "Super Heavy lifts the Starship upper stage. The V3 design uses "
        "Raptor 3 engines and liquid methane and oxygen. The stages separate "
        "during flight; Starship continues its mission while the booster is "
        "designed to return for recovery and reuse.",
        "16sp", body))
    content.add_widget(_wrapped_label(
        "Classroom mission: learn the four phases", "18sp", accent, bold=True))
    content.add_widget(_wrapped_label(
        "Explore each lesson in any order, then open the mission summary. "
        "The buttons mark lesson completion, not real vehicle checks.",
        "16sp", body))

    phases = (
        ("Ground testing", "Engineers examine the vehicle and ground systems "
         "before a flight. A test result is not a guarantee of launch readiness."),
        ("Ascent", "The large first stage supplies the lift needed to carry "
         "the upper stage away from Earth."),
        ("Stage separation", "The booster and upper stage separate so that "
         "the upper stage can continue independently."),
        ("Recovery and reuse", "Reusable boosters aim to return safely for "
         "inspection. Reuse can reduce the need to manufacture new stages."),
    )
    checks = [False] * len(phases)
    buttons = []
    detail = _wrapped_label("Choose a lesson above.", "16sp", body)
    progress_label = _wrapped_label("", "17sp", accent, bold=True)
    progress = ProgressBar(max=len(phases), value=0, size_hint_y=None, height=dp(16))
    summary = _wrapped_label("", "16sp", body)

    def refresh():
        count = _booster24_result(checks)
        progress.value = count
        progress_label.text = f"Lessons explored: {count}/{len(phases)}"
        for i, button in enumerate(buttons):
            button.text = ("DONE - " if checks[i] else "Explore ") + phases[i][0]

    def explore(index, _button):
        checks[index] = True
        detail.text = phases[index][0] + "\n" + phases[index][1]
        summary.text = ""
        refresh()

    def show_summary(_button):
        count = _booster24_result(checks)
        if count == len(phases):
            summary.text = ("Lesson complete! Super Heavy is the first stage, "
                            "Starship is the upper stage, and recovery enables reuse. "
                            "No actual launch or landing was simulated or commanded.")
        else:
            summary.text = f"Explore the remaining {len(phases) - count} lessons to finish."

    def reset(_button):
        checks[:] = [False] * len(phases)
        detail.text = "Choose a lesson above."
        summary.text = ""
        refresh()

    for i, (title, _) in enumerate(phases):
        button = Button(text=title, size_hint_y=None, height=dp(48))
        button.bind(on_release=partial(explore, i))
        buttons.append(button)
        content.add_widget(button)
    for widget in (detail, progress_label, progress):
        content.add_widget(widget)
    for title, callback in (("Mission summary", show_summary), ("Reset lesson", reset)):
        button = Button(text=title, size_hint_y=None, height=dp(48))
        button.bind(on_release=callback)
        content.add_widget(button)
    content.add_widget(summary)
    content.add_widget(_wrapped_label(
        "Sources (offline references): SpaceX, Starship's Twelfth Flight Test "
        "(22 May 2026), spacex.com/launches/starship-flight-12/; "
        "SpaceReporting, 'SpaceX places first Starship booster on Florida launch "
        "pad ahead of testing' (17 December 2026); Next Spaceflight, Booster 24 "
        "hardware profile. Flight plans and vehicle status can change.",
        "14sp", body))
    content.add_widget(_wrapped_label(
        "EDUCATIONAL ONLY - No live telemetry, flight control, launch "
        "authorisation or prediction of actual launch readiness.",
        "14sp", body))
    refresh()
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


class _SmartHomeDemo:
    """Local fictional equipment state; never sends hardware commands."""

    def __init__(self):
        self.target = 20.0
        self.light = 70
        self.curtains = 100
        self.tv = False
        self.plug = False
        self.timer = None
        self.elapsed = 0
        self.plug_minutes = 0
        self.watts = 60
        self.scene = "Manual"

    def set_plug(self, on, minutes=None):
        self.plug = bool(on)
        self.timer = int(minutes) if on and minutes is not None else None

    def advance(self, minutes):
        if minutes <= 0:
            raise ValueError("Simulation time must increase")
        self.elapsed += minutes
        if self.plug:
            active = minutes if self.timer is None else min(minutes, self.timer)
            self.plug_minutes += active
            if self.timer is not None:
                self.timer -= active
                if self.timer == 0:
                    self.set_plug(False)

    def apply_scene(self, scene):
        self.scene = scene
        if scene == "Morning":
            self.target, self.light, self.curtains, self.tv = 21, 80, 100, False
        elif scene == "Evening":
            self.target, self.light, self.curtains, self.tv = 20, 35, 0, True
        elif scene == "Bach relaxation":
            self.target, self.light, self.curtains, self.tv = 20, 20, 0, False
        elif scene == "Away":
            self.target, self.light, self.curtains, self.tv = 17, 0, 0, False
            self.set_plug(False)

    def energy(self):
        """Estimated kWh of the example plug load only."""
        return self.watts * self.plug_minutes / 60000


def _make_smart_home_screen(go_back):
    screen = Screen(name="smart_home_lab")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("STARCORE Smart Home", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label(
        "OFFLINE DEMO | No physical devices connected", "15sp", body, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    state = _SmartHomeDemo()
    sliders = {}
    updating = [False]

    def heading(text):
        content.add_widget(_wrapped_label(text, "18sp", accent, bold=True))

    def add_button(text, callback, parent=content):
        button = Button(text=text, size_hint_y=None, height=dp(48))
        button.bind(on_release=callback)
        parent.add_widget(button)
        return button

    def add_slider(key, title, minimum, maximum, value, step):
        label = _wrapped_label("", "16sp", body)
        slider = Slider(min=minimum, max=maximum, value=value, step=step,
                        size_hint_y=None, height=dp(42))
        sliders[key] = (title, label, slider)
        content.add_widget(label)
        content.add_widget(slider)

        def changed(_slider, value):
            if not updating[0]:
                setattr(state, key, value)
                state.scene = "Manual"
                refresh()
        slider.bind(value=changed)

    heading("Home scenes")
    content.add_widget(_wrapped_label(
        "Try a preset to change the example rooms together. Bach relaxation "
        "models music-linked dimming; it does not play audio.", "15sp", body))
    scene_label = _wrapped_label("", "16sp", body)
    content.add_widget(scene_label)

    def choose_scene(scene, _button):
        state.apply_scene(scene)
        refresh()

    for names in (("Morning", "Evening"), ("Bach relaxation", "Away")):
        row = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(48))
        for name in names:
            add_button(name, partial(choose_scene, name), row)
        content.add_widget(row)

    heading("Heatmiser neoStat (example)")
    add_slider("target", "Target temperature", 15, 25, state.target, 0.5)
    heading("Lighting and curtains")
    add_slider("light", "Light brightness", 0, 100, state.light, 5)
    add_slider("curtains", "Curtains open", 0, 100, state.curtains, 5)

    heading("Television")
    def toggle_tv(_button):
        state.tv = not state.tv
        state.scene = "Manual"
        refresh()
    tv_button = add_button("", toggle_tv)

    heading("Heatmiser neoPlug (example)")
    content.add_widget(_wrapped_label(
        "Example 60 W load. Choose a timer, then advance virtual time to "
        "see automatic shut-off. No actual electricity is measured.", "15sp", body))
    timer_choice = Spinner(text="30 minutes", values=("15 minutes", "30 minutes",
                            "60 minutes", "120 minutes"), size_hint_y=None, height=dp(48))
    content.add_widget(timer_choice)
    plug_status = _wrapped_label("", "16sp", body)
    content.add_widget(plug_status)

    def toggle_plug(_button):
        state.set_plug(not state.plug)
        state.scene = "Manual"
        refresh()

    def timed_plug(_button):
        state.set_plug(True, int(timer_choice.text.split()[0]))
        state.scene = "Manual"
        refresh()

    plug_button = add_button("", toggle_plug)
    add_button("Switch on with timer", timed_plug)

    heading("Energy and simulated time")
    energy_label = _wrapped_label("", "16sp", body)
    content.add_widget(energy_label)

    def advance(minutes, _button):
        state.advance(minutes)
        refresh()
    add_button("Advance 15 minutes", partial(advance, 15))
    add_button("Advance 1 hour", partial(advance, 60))

    def reset(_button):
        state.__init__()
        timer_choice.text = "30 minutes"
        refresh()
    add_button("Reset demo home", reset)

    heading("Real-device integration")
    content.add_widget(_wrapped_label(
        "Next: connect to an authorised Heatmiser neoHub, read zone states, "
        "then test explicit controls. Modern hubs use token-authenticated "
        "secure WebSockets (port 4243). Crestron, Lutron and TV adapters "
        "need compatible equipment and separate configuration. Keep tokens "
        "private and never expose a hub to the internet. This screen sends "
        "no network requests.", "15sp", body))

    def refresh():
        updating[0] = True
        try:
            for key, (title, label, slider) in sliders.items():
                value = getattr(state, key)
                slider.value = value
                display = f"{value:.1f} C" if key == "target" else f"{value:.0f}%"
                label.text = f"{title}: {display}"
            scene_label.text = f"Active scene: {state.scene}"
            tv_button.text = "TV: ON (tap to turn off)" if state.tv else "TV: OFF (tap to turn on)"
            plug_button.text = "Switch socket off" if state.plug else "Switch socket on"
            mode = ("OFF" if not state.plug else
                    "ON - manual" if state.timer is None else f"ON - {state.timer} min remaining")
            plug_status.text = f"Example socket: {mode}"
            avoided = state.watts * (state.elapsed - state.plug_minutes) / 60000
            energy_label.text = (
                f"Virtual time: {state.elapsed // 60} h {state.elapsed % 60} min\n"
                f"Socket consumption: {state.energy():.3f} kWh\n"
                f"Less than always-on socket: {avoided:.3f} kWh")
        finally:
            updating[0] = False

    refresh()
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


class _QuantumLab:
    """Ideal two-qubit state-vector simulator. q0 is the leftmost bit."""

    def __init__(self):
        self.gates = []
        self.state = [1+0j, 0j, 0j, 0j]

    def _apply(self, gate, q=0):
        if q not in (0, 1):
            raise ValueError("Select qubit 0 or 1")
        mask = 2 >> q
        if gate == "CNOT":
            other = 2 >> (1-q)
            result = [0j]*4
            for i, a in enumerate(self.state):
                result[i ^ other if i & mask else i] = a
            self.state = result
            return
        h = 1/sqrt(2)
        matrices = {
            "X": (0, 1, 1, 0),
            "Y": (0, -1j, 1j, 0),
            "Z": (1, 0, 0, -1),
            "H": (h, h, h, -h),
            "S": (1, 0, 0, 1j),
            "T": (1, 0, 0, complex(h, h)),
        }
        a,b,c,d = matrices[gate]
        for i in range(4):
            if not i & mask:
                j = i | mask
                x,y = self.state[i], self.state[j]
                self.state[i], self.state[j] = a*x+b*y, c*x+d*y

    def add(self, gate, q=0):
        if len(self.gates) >= 64:
            return False
        self._apply(gate, q)
        self.gates.append((gate, q))
        return True

    def undo(self):
        if self.gates:
            self.gates.pop()
            self.state = [1+0j, 0j, 0j, 0j]
            for gate,q in self.gates:
                self._apply(gate,q)

    def probabilities(self):
        p = [abs(a)**2 for a in self.state]
        total = sum(p)
        return [x/total for x in p]

    def concurrence(self):
        a,b,c,d = self.state
        return min(1.0, 2*abs(a*d-b*c))

    def sample(self, shots, rng=None):
        from random import Random
        rng = rng if rng is not None else Random()
        counts = [0]*4
        p = self.probabilities()
        for i in rng.choices(range(4), weights=p, k=shots):
            counts[i] += 1
        return counts


def _make_quantum_lab_screen(go_back):
    screen = Screen(name="quantum_computing_lab")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Quantum Computing Lab", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label(
        "Offline two-qubit simulator | Ideal, noise-free model", "15sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    lab = _QuantumLab()
    def heading(text):
        content.add_widget(_wrapped_label(text, "18sp", accent, bold=True))
    def button(text, callback, parent=content):
        b = Button(text=text, size_hint_y=None, height=dp(48))
        b.bind(on_release=callback)
        parent.add_widget(b)
        return b

    heading("Start an experiment")
    content.add_widget(_wrapped_label(
        "A classical bit is 0 or 1. A qubit has a quantum state described by "
        "amplitudes, which determine the probabilities of measurement. "
        "Choose a guided experiment or build your own circuit.", "16sp", body))
    info = _wrapped_label("Both qubits start in state 00.", "16sp", body)
    def preset(name, _button):
        lab.__init__()
        if name == "Superposition":
            lab.add("H",0)
            info.text = "H on q0: outcomes 00 and 10 are equally likely."
        elif name == "Bell pair":
            lab.add("H",0); lab.add("CNOT",0)
            info.text = "H then CNOT: an entangled Bell pair. Only 00 and 11 appear."
        else:
            lab.add("H",0); lab.add("Z",0); lab.add("H",0)
            info.text = "H-Z-H: phase interference makes q0 measure 1 with certainty."
        refresh()
    for name in ("Superposition", "Bell pair", "Phase interference"):
        button(name, partial(preset, name))
    content.add_widget(info)

    heading("Build a circuit")
    content.add_widget(_wrapped_label("Choose the target qubit (or CNOT control). q0 is the left bit.", "15sp", body))
    qubit = Spinner(text="Qubit 0", values=("Qubit 0","Qubit 1"),
                    size_hint_y=None, height=dp(48))
    content.add_widget(qubit)
    descriptions = {
        "H": "Hadamard mixes the 0 and 1 amplitudes.",
        "X": "X swaps 0 and 1.",
        "Y": "Y swaps amplitudes with imaginary phase factors.",
        "Z": "Z changes the phase of state 1 by 180 degrees.",
        "S": "S rotates the phase of state 1 by 90 degrees.",
        "T": "T rotates the phase of state 1 by 45 degrees.",
        "CNOT": "CNOT flips the other qubit when the selected control is 1.",
    }
    gate_note = _wrapped_label("Select a gate to see what it does.", "15sp", body)
    def add_gate(gate, _button):
        q = int(qubit.text[-1])
        if lab.add(gate,q):
            gate_note.text = descriptions[gate]
            info.text = "Custom circuit"
            refresh()
        else:
            gate_note.text = "64-gate limit reached. Undo or reset."
    for group in (("H","X","Y","Z"),("S","T","CNOT")):
        row = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(48))
        for name in group:
            button(name, partial(add_gate, name), row)
        content.add_widget(row)
    content.add_widget(gate_note)
    def undo(_button):
        lab.undo()
        info.text = "Last gate removed (if present)."
        refresh()
    def reset(_button):
        lab.__init__()
        qubit.text = "Qubit 0"
        info.text = "Both qubits start in state 00."
        gate_note.text = "Select a gate to see what it does."
        refresh()
    row = BoxLayout(spacing=dp(6), size_hint_y=None, height=dp(48))
    button("Undo gate",undo,row)
    button("Reset",reset,row)
    content.add_widget(row)
    circuit = _wrapped_label("", "15sp", body)
    content.add_widget(circuit)

    heading("Measurement probabilities")
    probabilities = []
    for outcome in ("00","01","10","11"):
        label = _wrapped_label("", "16sp", body)
        bar = ProgressBar(max=100, value=0, size_hint_y=None,height=dp(16))
        probabilities.append((outcome,label,bar))
        content.add_widget(label)
        content.add_widget(bar)
    entanglement = _wrapped_label("", "16sp", accent, bold=True)
    content.add_widget(entanglement)
    content.add_widget(_wrapped_label(
        "Entanglement is calculated from the pure two-qubit state: "
        "0 means separable, 1 means maximally entangled. Correlation does "
        "not permit faster-than-light communication.", "15sp", body))

    heading("Virtual measurements")
    content.add_widget(_wrapped_label(
        "Each shot prepares the same circuit from 00, then measures both "
        "qubits. Repeated shots vary randomly. The circuit itself is unchanged.", "15sp", body))
    measured = _wrapped_label("", "16sp", body)
    def sample(shots, _button):
        counts = lab.sample(shots)
        measured.text = f"{shots} shots:\n" + "\n".join(
            f"{i:02b}: {count} ({100*count/shots:.1f}%)"
            for i,count in enumerate(counts))
    button("Run 100 shots", partial(sample,100))
    button("Run 1000 shots", partial(sample,1000))
    content.add_widget(measured)
    heading("State amplitudes (advanced)")
    amplitudes = _wrapped_label("", "15sp", body)
    content.add_widget(amplitudes)
    content.add_widget(_wrapped_label(
        "Amplitudes include real and imaginary components. Their squared "
        "magnitudes give the displayed probabilities. Phase affects interference.", "15sp", body))
    content.add_widget(_wrapped_label(
        "Further learning: IBM Quantum Learning - Basics of quantum information. "
        "quantum.cloud.ibm.com/learning. This is a classical simulation, not access to a quantum processor.",
        "14sp",body))

    def refresh():
        names = [f"{g}(q{q}->q{1-q})" if g=="CNOT" else f"{g}(q{q})"
                 for g,q in lab.gates]
        circuit.text = f"Circuit ({len(names)}/64 gates): " + (" > ".join(names) if names else "00 (no gates)")
        for (outcome,label,bar),p in zip(probabilities,lab.probabilities()):
            label.text = f"State {outcome}: {p*100:.1f}%"
            bar.value = p*100
        entanglement.text = f"Entanglement (concurrence): {lab.concurrence():.3f}"
        amplitudes.text = "\n".join(f"{i:02b}: {a.real:+.4f} {a.imag:+.4f}i"
                                    for i,a in enumerate(lab.state))
        measured.text = "Run shots to compare results with the probabilities."

    refresh()
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


_PARTICLE_ELEMENTS = ("Hydrogen", "Helium", "Lithium", "Beryllium", "Boron",
                      "Carbon", "Nitrogen", "Oxygen", "Fluorine", "Neon")
_PARTICLE_QUARKS = {
    "Proton": (("up", 2), ("up", 2), ("down", -1)),
    "Neutron": (("up", 2), ("down", -1), ("down", -1)),
    "Antiproton": (("anti-up", -2), ("anti-up", -2), ("anti-down", 1)),
    "Antineutron": (("anti-up", -2), ("anti-down", 1), ("anti-down", 1)),
}
_PARTICLE_LESSONS = {
    "Proton": "Positive charge (+1). Protons in the nucleus determine which element an atom belongs to. A proton is made of quarks and gluons; its valence quarks are up, up, down.",
    "Neutron": "No net electric charge. Most atomic nuclei contain neutrons. A neutron is made of quarks and gluons; its valence quarks are up, down, down.",
    "Electron": "Negative charge (-1). Electrons occupy quantum states around nuclei, not tiny planetary orbits. An electron is an elementary particle called a lepton, not a collection of quarks.",
    "Quarks": "Elementary matter particles. Six types are known: up, down, charm, strange, top and bottom. Up and down quarks are the valence quarks in ordinary protons and neutrons. Gluons mediate the strong interaction that binds quarks.",
}
_PARTICLE_CERN_LINKS = (
    ("CERN: Subatomic particles", "https://home.cern/science/physics/subatomic-particles/"),
    ("CERN: The Standard Model", "https://home.cern/science/physics/standard-model/"),
    ("CERN: Antimatter", "https://home.cern/science/physics/antimatter/"),
    ("CERN: Large Hadron Collider", "https://home.cern/science/accelerators/large-hadron-collider/"),
)


def _particle_atom(protons, neutrons, electrons):
    if not 1 <= protons <= len(_PARTICLE_ELEMENTS) or min(neutrons, electrons) < 0:
        raise ValueError("Atom builder supports elements 1-10 and non-negative particle counts")
    return _PARTICLE_ELEMENTS[protons-1], protons+neutrons, protons-electrons


def _particle_charge(name):
    return sum(charge for _, charge in _PARTICLE_QUARKS[name]) / 3


def _open_particle_cern(url):
    """Open only the lab's explicitly listed official HTTPS resources."""
    if url not in {link for _, link in _PARTICLE_CERN_LINKS}:
        return False
    return _open_learning_url(url)


def _open_learning_url(url):
    try:
        from kivy.utils import platform
        if platform == "android":
            from jnius import autoclass
            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            return True
        import webbrowser
        return bool(webbrowser.open(url))
    except Exception:
        return False


def _make_particle_physics_screen(go_back):
    screen = Screen(name="particle_physics_lab")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Particle Physics Lab", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label(
        "Learn offline | Optional CERN reading links", "15sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(text):
        content.add_widget(_wrapped_label(text, "18sp", accent, bold=True))
    def button(text, callback, parent=content):
        b = Button(text=text, size_hint_y=None, height=dp(48))
        b.bind(on_release=callback)
        parent.add_widget(b)
        return b

    heading("1. What is matter made of?")
    content.add_widget(_wrapped_label(
        "Ordinary matter around us contains atoms. A typical atom has a nucleus "
        "of protons and neutrons surrounded by electrons. Hydrogen-1 is an "
        "exception: its nucleus has just one proton and no neutrons.", "16sp", body))
    lesson = _wrapped_label(_PARTICLE_LESSONS["Proton"], "16sp", body)
    def choose_lesson(name, _button):
        lesson.text = name + "\n" + _PARTICLE_LESSONS[name]
    for names in (("Proton","Neutron"),("Electron","Quarks")):
        row = BoxLayout(spacing=dp(6), size_hint_y=None,height=dp(48))
        for name in names:
            button(name,partial(choose_lesson,name),row)
        content.add_widget(row)
    content.add_widget(lesson)

    heading("2. Build an atom")
    content.add_widget(_wrapped_label(
        "Change the proton, neutron and electron counts. See how the element, "
        "mass number and overall electric charge change.", "15sp", body))
    controls = {}
    summary = _wrapped_label("", "17sp", accent, bold=True)
    updating = [False]
    def refresh_atom(*_):
        if updating[0]:
            return
        p,n,e = [int(controls[k][1].value) for k in ("Protons","Neutrons","Electrons")]
        for name,(label,slider) in controls.items():
            label.text = f"{name}: {int(slider.value)}"
        element,mass,charge = _particle_atom(p,n,e)
        kind = "neutral atom" if charge==0 else "positive ion" if charge>0 else "negative ion"
        summary.text = (f"{element}-{mass} | {kind}\n"
                        f"Atomic number: {p} | Mass number: {mass}\n"
                        f"Electric charge: {charge:+d} e (elementary charge units)")
    for name,low,high,value in (("Protons",1,10,1),("Neutrons",0,20,0),("Electrons",0,12,1)):
        label = _wrapped_label("", "16sp", body)
        slider = Slider(min=low,max=high,value=value,step=1,size_hint_y=None,height=dp(42))
        controls[name]=(label,slider)
        slider.bind(value=refresh_atom)
        content.add_widget(label); content.add_widget(slider)
    def atom_preset(counts,_button):
        updating[0]=True
        try:
            for key,value in zip(("Protons","Neutrons","Electrons"),counts):
                controls[key][1].value=value
        finally:
            updating[0]=False
        refresh_atom()
    for name,counts in (("Hydrogen-1",(1,0,1)),("Helium-4",(2,2,2)),("Carbon-12",(6,6,6))):
        button(name,partial(atom_preset,counts))
    content.add_widget(summary)
    content.add_widget(_wrapped_label(
        "This builder counts particles only. Some settings describe unstable "
        "or unbound combinations that cannot exist as durable atoms.", "14sp", body))
    refresh_atom()

    heading("3. Inside the nucleus: quarks")
    content.add_widget(_wrapped_label(
        "Quark electric charges are fractions of the elementary charge e. "
        "Up = +2/3 e; down = -1/3 e. Antiquarks have opposite charges.", "16sp", body))
    quark_detail = _wrapped_label("", "16sp", body)
    def show_quarks(name,_button=None):
        pieces = _PARTICLE_QUARKS[name]
        formula = " + ".join(f"({charge:+d}/3)" for _,charge in pieces)
        quark_detail.text = (name + ": " + ", ".join(q for q,_ in pieces) +
                             f"\nCharge: {formula} = {_particle_charge(name):+g} e")
    for names in (("Proton","Neutron"),("Antiproton","Antineutron")):
        row = BoxLayout(spacing=dp(6),size_hint_y=None,height=dp(48))
        for name in names:
            button(name,partial(show_quarks,name),row)
        content.add_widget(row)
    content.add_widget(quark_detail)
    content.add_widget(_wrapped_label(
        "These are valence quark diagrams, a simplified description. Protons "
        "and neutrons also contain gluons and changing quark-antiquark contributions.", "14sp", body))
    show_quarks("Proton")

    heading("4. What is antimatter?")
    content.add_widget(_wrapped_label(
        "A particle and its antiparticle have equal mass, but opposite electric "
        "charge if charged and opposite relevant quantum numbers. "
        "The electron's antiparticle is a positron. An antihydrogen atom has an "
        "antiproton and a positron. It is electrically neutral, just like hydrogen.", "16sp", body))
    pair = Spinner(text="Electron + positron",values=("Electron + positron",
                  "Proton + antiproton","Neutron + antineutron","Electron + proton"),
                  size_hint_y=None,height=dp(48))
    content.add_widget(pair)
    pair_result = _wrapped_label("Select a pair and run the thought experiment.", "16sp", body)
    def examine_pair(_button):
        explanations = {
            "Electron + positron": "Matching particle and antiparticle. They can annihilate, for example into photons, conserving energy and momentum.",
            "Proton + antiproton": "Matching composite particle and antiparticle. Annihilation can produce other particles, often mesons, which may then decay.",
            "Neutron + antineutron": "Both have zero electric charge, but they are particle and antiparticle. Their annihilation can create other particles.",
            "Electron + proton": "Ordinary matter, not a particle-antiparticle pair. They may bind to form hydrogen under suitable conditions.",
        }
        pair_result.text = explanations[pair.text]
    button("Examine particle pair",examine_pair)
    content.add_widget(pair_result)
    content.add_widget(_wrapped_label(
        "Annihilation transforms the initial particles into other particles or "
        "radiation; energy and momentum are conserved. Antimatter is real, "
        "but producing and storing it is extremely challenging. It is not a "
        "ready-made energy source or proven spacecraft fuel.", "15sp", body))

    heading("5. Explore CERN")
    content.add_widget(_wrapped_label(
        "CERN researchers use accelerators and detectors to investigate "
        "fundamental particles. The Large Hadron Collider collides energetic "
        "particles, helping scientists study matter and its interactions. "
        "CERN also investigates why the observable universe contains far more "
        "matter than antimatter.", "16sp",body))
    link_status = _wrapped_label("Official CERN links open externally and need internet access.", "14sp",body)
    def visit(url,_button):
        link_status.text = (f"Opening official CERN resource:\n{url}" if _open_particle_cern(url)
                            else f"Browser could not open. Visit manually:\n{url}")
    for title,url in _PARTICLE_CERN_LINKS:
        button(title,partial(visit,url))
    content.add_widget(link_status)

    heading("6. Check your understanding")
    questions = (
        ("Which particle decides the chemical element?",("Electron","Proton","Neutron"),1,
         "The number of protons is the atomic number."),
        ("What is an electron's antiparticle?",("Positron","Antiproton","Neutron"),0,
         "A positron has the electron's mass and opposite electric charge."),
        ("What is the total electric charge of a neutron?",("+1 e","-1 e","0 e"),2,
         "The valence quark charges add to zero."),
        ("Which of these is elementary?",("Atom","Proton","Electron"),2,
         "Electrons are leptons; protons and atoms are composite."),
    )
    current = [0]
    qlabel = _wrapped_label("", "16sp",body)
    content.add_widget(qlabel)
    feedback = _wrapped_label("", "16sp",accent)
    answers = []
    def answer(index,_button):
        question,options,correct,explanation=questions[current[0]]
        feedback.text=("Correct! " if index==correct else "Not quite. ") + explanation
    for i in range(3):
        answers.append(button("",partial(answer,i)))
    content.add_widget(feedback)
    def load_question():
        q,options,_,_=questions[current[0]]
        qlabel.text=f"Question {current[0]+1}/{len(questions)}: {q}"
        for b,option in zip(answers,options):
            b.text=option
        feedback.text="Choose an answer."
    def next_q(_button):
        current[0]=(current[0]+1)%len(questions)
        load_question()
    button("Next question",next_q)
    load_question()
    content.add_widget(_wrapped_label(
        "Independent STARCORE educational module. CERN links are public learning "
        "resources; no CERN affiliation or hardware control is implied.", "14sp",body))
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


_NVIDIA_LEARNING_LINKS = (
    ("CUDA explained", "https://developer.nvidia.com/cuda/faq"),
    ("CUDA-capable GPUs", "https://developer.nvidia.com/cuda/gpus"),
    ("Jetson and robotics", "https://developer.nvidia.com/embedded-computing"),
    ("JetPack software", "https://developer.nvidia.com/embedded/jetpack"),
    ("llama.cpp Android guide", "https://github.com/ggml-org/llama.cpp/blob/master/docs/android.md"),
)
_NVIDIA_TOPICS = {
    "CPU": "The central processing unit handles general instructions and many different tasks. Think of a small team of versatile workers.",
    "GPU": "A graphics processing unit can perform many similar calculations at once. Think of a large team working on similar pieces of a picture or matrix.",
    "CUDA": "NVIDIA's computing platform lets software execute parallel calculations on compatible NVIDIA GPUs. A normal Android phone with a non-NVIDIA GPU cannot run CUDA just by installing software.",
    "Jetson": "A separate computer platform for local AI and robotics, combining an Arm CPU with NVIDIA GPU acceleration. JetPack provides its Linux-based software stack.",
}


def _nvidia_workload(parallel_pct, acceleration, overhead_ms, baseline_ms=1000):
    """Illustrative Amdahl model, not benchmark data or a hardware prediction."""
    if not 0 <= parallel_pct <= 100 or acceleration < 1 or overhead_ms < 0 or baseline_ms <= 0:
        raise ValueError("Invalid workload assumptions")
    fraction = parallel_pct/100
    accelerated = baseline_ms*((1-fraction)+fraction/acceleration)+overhead_ms
    return baseline_ms, accelerated, baseline_ms/accelerated


def _nvidia_weight_memory(billions, bits):
    """Ideal packed model-weight size in decimal GB, excluding all overhead."""
    if billions <= 0 or bits <= 0:
        raise ValueError("Positive model size and bit width required")
    return billions*bits/8


def _make_nvidia_lab_screen(go_back):
    screen = Screen(name="nvidia_learning_lab")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("NVIDIA & AI Computing Lab", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Offline learning | Hardware not required", "15sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(text):
        content.add_widget(_wrapped_label(text,"18sp",accent,bold=True))
    def button(text, callback, parent=content):
        b=Button(text=text,size_hint_y=None,height=dp(48))
        b.bind(on_release=callback)
        parent.add_widget(b)
        return b

    heading("1. Learn the hardware")
    lesson=_wrapped_label(_NVIDIA_TOPICS["CPU"],"16sp",body)
    def choose(topic,_button):
        lesson.text=topic+"\n"+_NVIDIA_TOPICS[topic]
    for names in (("CPU","GPU"),("CUDA","Jetson")):
        row=BoxLayout(spacing=dp(6),size_hint_y=None,height=dp(48))
        for name in names:
            button(name,partial(choose,name),row)
        content.add_widget(row)
    content.add_widget(lesson)
    content.add_widget(_wrapped_label(
        "Applications include image processing, AI, weather models and aerospace "
        "simulation. Not every workload benefits from a GPU. No company partnership "
        "or access to NVIDIA equipment is implied.", "15sp",body))

    heading("2. Compare CPU and GPU workloads")
    content.add_widget(_wrapped_label(
        "Imagine the CPU takes one second. Adjust how much work can run in parallel, "
        "how fast that portion runs, and the extra setup or transfer time. "
        "This is an educational timing model, not a measurement of your phone.",
        "15sp",body))
    settings={}
    chart_labels=[]
    result=_wrapped_label("", "17sp",accent,bold=True)
    ready=[False]
    def update(*_):
        if not ready[0]:
            return
        values={key:slider.value for key,(_,slider,_) in settings.items()}
        for key,(label,slider,unit) in settings.items():
            label.text=f"{key}: {slider.value:g}{unit}"
        cpu,gpu,speed=_nvidia_workload(values["Parallel work"],values["Parallel acceleration"],values["Extra overhead"])
        max_time=max(cpu,gpu)
        for (name,label,bar),t in zip(chart_labels,(cpu,gpu)):
            label.text=f"{name}: {t:.1f} ms"
            bar.value=100*t/max_time
        if abs(cpu-gpu)<1e-8:
            comparison="Same modeled time"
        elif gpu<cpu:
            comparison=f"Modeled accelerated path is {speed:.2f}x faster"
        else:
            comparison=f"Modeled CPU path is {1/speed:.2f}x faster"
        result.text=comparison
    for title,lo,hi,value,step,unit in (
        ("Parallel work",0,100,90,5,"%"),
        ("Parallel acceleration",1,32,8,1,"x"),
        ("Extra overhead",0,1000,50,25," ms"),
    ):
        label=_wrapped_label("","16sp",body)
        slider=Slider(min=lo,max=hi,value=value,step=step,size_hint_y=None,height=dp(42))
        settings[title]=(label,slider,unit)
        slider.bind(value=update)
        content.add_widget(label);content.add_widget(slider)
    def scenario(values,_button):
        ready[0]=False
        try:
            for key,val in zip(settings,values):
                settings[key][1].value=val
        finally:
            ready[0]=True
        update()
    button("Image processing example",partial(scenario,(95,16,50)))
    button("Mostly serial work example",partial(scenario,(10,8,150)))
    for name in ("CPU only","Accelerated path"):
        label=_wrapped_label("","16sp",body)
        bar=ProgressBar(max=100,value=0,size_hint_y=None,height=dp(16))
        chart_labels.append((name,label,bar))
        content.add_widget(label);content.add_widget(bar)
    content.add_widget(result)
    content.add_widget(_wrapped_label(
        "Advanced: accelerated time = CPU time x (serial fraction + parallel "
        "fraction / acceleration) + overhead. Shorter bars mean less modeled time.",
        "14sp",body))
    ready[0]=True
    update()

    heading("3. Local AI model memory")
    content.add_widget(_wrapped_label(
        "Parameters are numbers learned by an AI model. Quantization stores these "
        "numbers more compactly. Lower precision can reduce memory but may affect "
        "quality. Estimate the ideal weight storage before choosing a model.",
        "15sp",body))
    model=Spinner(text="1.7 billion",values=("1.7 billion","3 billion","7 billion","13 billion"),
                  size_hint_y=None,height=dp(48))
    bits=Spinner(text="4 bits",values=("4 bits","8 bits","16 bits"),
                 size_hint_y=None,height=dp(48))
    content.add_widget(model);content.add_widget(bits)
    model_result=_wrapped_label("", "16sp",accent,bold=True)
    def memory(*_):
        size=_nvidia_weight_memory(float(model.text.split()[0]),int(bits.text.split()[0]))
        model_result.text=f"Ideal packed weights: {size:.2f} GB (decimal)"
    model.bind(text=memory);bits.bind(text=memory)
    content.add_widget(model_result)
    memory()
    content.add_widget(_wrapped_label(
        "Real GGUF files include metadata, quantization scales and sometimes "
        "mixed precision. Running a model also needs context/KV cache, compute "
        "buffers and operating system memory. This is not a fit guarantee.",
        "14sp",body))

    heading("4. STARCORE on Android")
    import os
    import platform as host_platform
    content.add_widget(_wrapped_label(
        f"Device CPU architecture: {host_platform.machine() or 'Unknown'}\n"
        f"Logical CPU count reported: {os.cpu_count() or 'Unknown'}\n"
        "GPU and NPU support: not probed by this lab.", "16sp",body))
    content.add_widget(_wrapped_label(
        "Start with our existing Termux + llama.cpp CPU model. Measure actual "
        "response speed before changing anything. Vulkan or other accelerators "
        "may work on supported phones and builds, but compatibility must be "
        "tested. CUDA requires compatible NVIDIA hardware and software. Jetson "
        "would be a separate, optional device, not an Android upgrade.",
        "15sp",body))

    heading("5. Official developer resources")
    status=_wrapped_label("Open an optional online guide.", "14sp",body)
    def visit(url,_button):
        status.text=(f"Opening:\n{url}" if _open_nvidia_resource(url)
                     else f"Browser could not open. Visit manually:\n{url}")
    for title,url in _NVIDIA_LEARNING_LINKS:
        button(title,partial(visit,url))
    content.add_widget(status)
    heading("6. Quick revision")
    question=_wrapped_label("Can an ordinary non-NVIDIA Android GPU run CUDA just by installing the toolkit?", "16sp",body)
    feedback=_wrapped_label("Choose an answer.", "16sp",accent)
    content.add_widget(question)
    def answer(correct,_button):
        feedback.text=("Correct! " if correct else "Not quite. ") + "CUDA needs compatible NVIDIA GPU hardware and drivers."
    button("Yes",partial(answer,False))
    button("No",partial(answer,True))
    content.add_widget(feedback)
    content.add_widget(_wrapped_label(
        "Independent educational simulation. No GPU benchmark, CUDA installation "
        "or hardware control is performed.", "14sp",body))
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _open_nvidia_resource(url):
    if url not in {link for _,link in _NVIDIA_LEARNING_LINKS}:
        return False
    return _open_learning_url(url)


_MATHS_LESSONS = {
    "Fractions & percentages": ("A fraction tells us how many parts of a whole we have. A percentage describes that fraction out of 100.",
        ("Parts",0,12,3,1),("Whole",1,12,4,1)),
    "Algebra": ("Algebra uses a letter for an unknown number. Keep an equation balanced by doing the same thing to both sides.",
        ("Number added to x",0,30,5,1),("Total",0,60,12,1)),
    "Geometry": ("Area measures the space inside a shape. Perimeter measures the distance around its edge.",
        ("Rectangle length (m)",1,20,6,1),("Rectangle width (m)",1,20,4,1)),
    "Scientific notation": ("Scientists write very large or very small numbers as a number between 1 and 10 multiplied by a power of ten.",
        ("Coefficient",1,9,3,1),("Power of ten",-12,12,8,1)),
    "Physics: speed": ("Speed is how much distance is travelled during each unit of time.",
        ("Distance (m)",0,1000,100,10),("Time (s)",1,100,20,1)),
    "Physics: acceleration": ("Average acceleration describes the rate at which velocity changes. A negative value means the signed velocity decreases.",
        ("Change in velocity (m/s)",-100,100,20,5),("Time (s)",1,60,5,1)),
    "Physics: force": ("Newton's second law connects mass, acceleration and net force. This is a simple one-dimensional model.",
        ("Mass (kg)",1,100,10,1),("Acceleration (m/s squared)",-20,20,3,1)),
    "Physics: kinetic energy": ("A moving object has kinetic energy. At everyday speeds, doubling its speed makes its kinetic energy four times larger.",
        ("Mass (kg)",1,100,2,1),("Speed (m/s)",0,50,4,1)),
    "Binary mathematics": ("Computers use binary digits (bits): 0 and 1. Each position stands for a power of two.",
        ("Decimal number",0,255,13,1),None),
}


def _maths_worked(topic,a,b=0):
    a,b=int(a),int(b)
    if topic=="Fractions & percentages":
        if b<=0:
            raise ValueError("The whole must be positive")
        from math import gcd
        divisor=gcd(a,b)
        return (f"{a}/{b} = {a/divisor:g}/{b/divisor:g}\n"
                f"Step 1: {a} divide by {b} = {a/b:.6g}\n"
                f"Step 2: {a/b:.6g} x 100 = {100*a/b:.6g}%\n"
                "More than 100% means more than one whole.")
    if topic=="Algebra":
        return (f"x + {a} = {b}\n"
                f"Subtract {a} from both sides: x = {b} - {a}\n"
                f"Answer: x = {b-a}\nCheck: {b-a} + {a} = {b}")
    if topic=="Geometry":
        return (f"Area = {a} x {b} = {a*b} square metres\n"
                f"Perimeter = 2 x ({a} + {b}) = {2*(a+b)} m\n"
                f"Diagonal = square root of ({a} squared + {b} squared) = {hypot(a,b):.3f} m")
    if topic=="Scientific notation":
        return (f"{a} x 10^{b} = {a*10**b:.12f}".rstrip("0").rstrip(".")
                + "\nPositive power: move the decimal right. Negative power: move it left."
                if b<0 else f"{a} x 10^{b} = {a*10**b:,}\n"
                "Positive power: move the decimal right. Zero power: multiply by 1.")
    if topic=="Physics: speed":
        if b<=0: raise ValueError("Time must be positive")
        return f"Average speed = distance / time\n{a} / {b} = {a/b:.4g} m/s\nIn km/h: {a/b:.4g} x 3.6 = {a/b*3.6:.4g} km/h"
    if topic=="Physics: acceleration":
        if b<=0: raise ValueError("Time must be positive")
        return f"Acceleration = velocity change / time\n{a} / {b} = {a/b:.4g} m/s squared"
    if topic=="Physics: force":
        return f"Net force = mass x acceleration\n{a} x {b} = {a*b} newtons (N)"
    if topic=="Physics: kinetic energy":
        return f"Energy = 0.5 x mass x speed squared\nSpeed squared: {b} x {b} = {b*b}\n0.5 x {a} x {b*b} = {0.5*a*b*b:g} joules (J)"
    if topic=="Binary mathematics":
        if not 0<=a<=255: raise ValueError("Use a number from 0 to 255")
        digits=f"{a:08b}"
        used=[str(2**i) for i in range(7,-1,-1) if a & (1<<i)]
        return f"Decimal {a} = binary {digits}\nPlace values: 128 64 32 16 8 4 2 1\nAdd the active places: {' + '.join(used) or '0'} = {a}"
    raise ValueError("Unknown topic")


_MATHS_QUESTIONS = (
    ("What is 1/2 as a percentage?",("25%","50%","100%"),1,"1 divided by 2 is 0.5. Multiply by 100."),
    ("What is x if x + 7 = 10?",("3","17","7"),0,"Subtract 7 from both sides: x = 10 - 7."),
    ("What is the area of a 4 m by 3 m rectangle?",("7 square m","14 square m","12 square m"),2,"Area = length x width = 4 x 3."),
    ("What is 3 x 10^3?",("30","3000","300"),1,"10^3 = 1000. Multiply by 3."),
    ("If you travel 100 m in 20 s, what is your average speed?",("5 m/s","20 m/s","2000 m/s"),0,"Speed = distance / time = 100 / 20."),
    ("Velocity increases by 12 m/s in 3 s. Average acceleration?",("36 m/s squared","9 m/s squared","4 m/s squared"),2,"Acceleration = velocity change / time = 12 / 3."),
    ("A 2 kg object accelerates at 3 m/s squared. Net force?",("6 N","5 N","1 N"),0,"Force = mass x acceleration = 2 x 3."),
    ("A 2 kg object moves at 3 m/s. Kinetic energy?",("6 J","9 J","18 J"),1,"Energy = 0.5 x 2 x 3 x 3 = 9 J."),
    ("What is binary 101 in decimal?",("3","101","5"),2,"Binary 101 = 4 + 0 + 1 = 5."),
)


def _make_maths_academy_screen(go_back):
    screen=Screen(name="mathematics_academy")
    panel=BoxLayout(orientation="vertical",padding=dp(16),spacing=dp(10))
    accent=(0,0.875,1,1)
    body=(0.89,0.92,0.96,1)
    panel.add_widget(_wrapped_label("Mathematics Academy","22sp",accent,bold=True))
    panel.add_widget(_wrapped_label(
        "Learn at your own pace | No timer, no pressure","15sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(8),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    def heading(text):
        content.add_widget(_wrapped_label(text,"18sp",accent,bold=True))
    def button(text,callback,parent=content):
        b=Button(text=text,size_hint_y=None,height=dp(48))
        b.bind(on_release=callback)
        parent.add_widget(b)
        return b
    button("Open Division & Recall Lab", partial(_open_lesson, screen, "division_recall_lab", _make_division_recall_screen))
    heading("Learn and experiment")
    content.add_widget(_wrapped_label(
        "Pick a lesson. Read the idea, move the sliders and watch the worked "
        "solution change. All calculations are offline.","16sp",body))
    topic=Spinner(text="Fractions & percentages",values=tuple(_MATHS_LESSONS),
                  size_hint_y=None,height=dp(48))
    content.add_widget(topic)
    explanation=_wrapped_label("","16sp",body)
    content.add_widget(explanation)
    controls=[]
    updating=[True]
    result=_wrapped_label("","17sp",accent,bold=True)
    def refresh(*_):
        if updating[0]:return
        vals=[]
        for group,label,slider,spec in controls:
            if spec is not None:
                label.text=f"{spec[0]}: {int(slider.value)}"
                vals.append(int(slider.value))
        result.text=_maths_worked(topic.text,*vals)
    for _ in range(2):
        group=BoxLayout(orientation="vertical",spacing=dp(4),size_hint_y=None)
        group.bind(minimum_height=group.setter("height"))
        label=_wrapped_label("","16sp",body)
        slider=Slider(min=0,max=100,value=1,step=1,size_hint_y=None,height=dp(42))
        slider.bind(value=refresh)
        group.add_widget(label);group.add_widget(slider)
        content.add_widget(group)
        controls.append([group,label,slider,None])
    def set_topic(*_):
        updating[0]=True
        try:
            description,*specs=_MATHS_LESSONS[topic.text]
            explanation.text=description
            for control,spec in zip(controls,specs):
                group,label,slider,_=control
                control[3]=spec
                if spec is None:
                    group.opacity=0
                    group.disabled=True
                    if label.parent is group:group.remove_widget(label)
                    if slider.parent is group:group.remove_widget(slider)
                else:
                    group.opacity=1
                    group.disabled=False
                    if label.parent is None:group.add_widget(label)
                    if slider.parent is None:group.add_widget(slider)
                    _,lo,hi,default,step=spec
                    # Range assignment avoids crossing bounds when changing topic.
                    slider.min=min(lo,slider.min)
                    slider.max=max(hi,slider.max)
                    slider.min=lo;slider.max=hi
                    slider.step=step;slider.value=default
        finally:
            updating[0]=False
        refresh()
    topic.bind(text=set_topic)
    content.add_widget(result)
    button("Reset example",set_topic)
    set_topic()
    heading("Revision practice")
    content.add_widget(_wrapped_label(
        "Take your time. Use the hint if needed. You can try again as often "
        "as you like; progress counts each question once.","15sp",body))
    qlabel=_wrapped_label("","16sp",body)
    feedback=_wrapped_label("","16sp",body)
    progress=_wrapped_label("","16sp",accent,bold=True)
    content.add_widget(progress)
    content.add_widget(qlabel)
    current=[0]
    correct_ids=set()
    answers=[]
    def answer(index,_button):
        _,_,correct,reason=_MATHS_QUESTIONS[current[0]]
        if index==correct:
            correct_ids.add(current[0])
            feedback.text="Correct! "+reason
        else:
            feedback.text="Not quite. Try again. Hint: "+reason
        progress.text=f"Mastered: {len(correct_ids)}/{len(_MATHS_QUESTIONS)}"
        if len(correct_ids)==len(_MATHS_QUESTIONS):
            progress.text+=" - Well done!"
    for i in range(3):
        answers.append(button("",partial(answer,i)))
    content.add_widget(feedback)
    def question():
        q,options,_,_=_MATHS_QUESTIONS[current[0]]
        qlabel.text=f"Question {current[0]+1}/{len(_MATHS_QUESTIONS)}: {q}"
        for b,o in zip(answers,options):b.text=o
        feedback.text="Choose an answer."
        progress.text=f"Mastered: {len(correct_ids)}/{len(_MATHS_QUESTIONS)}"
    def hint(_button):
        feedback.text="Worked hint: "+_MATHS_QUESTIONS[current[0]][3]
    def next_q(_button):
        current[0]=(current[0]+1)%len(_MATHS_QUESTIONS)
        question()
    def reset_quiz(_button):
        current[0]=0;correct_ids.clear();question()
    button("Show worked hint",hint)
    button("Next question",next_q)
    button("Restart revision",reset_quiz)
    question()
    content.add_widget(_wrapped_label(
        "Physics uses simplified classical models in these examples. Results "
        "are for learning, not operational engineering.","14sp",body))
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _division_facts(table):
    """Repeated recall order, with focused practice on 4 and 6."""
    order = (3, 5, 6, 4, 8, 7, 2, 9, 10, 12, 11, 1)
    if table == "Mixed 4, 6, 7, 8":
        return [(d, q) for q in order for d in (4, 6, 7, 8)]
    divisor = int(table)
    if not 2 <= divisor <= 12:
        raise ValueError("Choose a divisor from 2 to 12.")
    return [(divisor, q) for q in order]


def _make_division_recall_screen(go_back):
    from kivy.graphics import Color, Ellipse, Line
    from kivy.uix.textinput import TextInput
    from kivy.uix.widget import Widget

    screen = Screen(name="division_recall_lab")
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
    panel.add_widget(_wrapped_label("Division & Recall Lab", "22sp", accent, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    content.add_widget(_wrapped_label(
        "Division asks how many times a number fits into another. Work at your "
        "own pace. You can count, multiply, or use the visual hint. No timer.", "16sp", body))
    tables = Spinner(text="4", values=tuple(str(i) for i in range(2, 13)) +
                     ("Mixed 4, 6, 7, 8",), size_hint_y=None, height=dp(48))
    content.add_widget(tables)
    progress = _wrapped_label("", "16sp", accent, bold=True)
    question = _wrapped_label("", "23sp", body, bold=True)
    content.add_widget(progress)
    content.add_widget(question)
    entry = TextInput(multiline=False, input_filter="int", input_type="number",
                      hint_text="Your answer", size_hint_y=None, height=dp(48),
                      font_size="20sp")
    content.add_widget(entry)
    check = Button(text="Check answer", size_hint_y=None, height=dp(48))
    content.add_widget(check)
    feedback = _wrapped_label("", "16sp", body)
    content.add_widget(feedback)
    hint = Button(text="Show visual hint", size_hint_y=None, height=dp(48))
    content.add_widget(hint)
    graphic = Widget(size_hint_y=None, height=0)
    content.add_widget(graphic)
    hint_label = _wrapped_label("", "16sp", body)
    content.add_widget(hint_label)
    next_button = Button(text="Next question", size_hint_y=None, height=dp(48))
    content.add_widget(next_button)
    reset = Button(text="Restart practice", size_hint_y=None, height=dp(48))
    content.add_widget(reset)
    content.add_widget(_wrapped_label(
        "Recall tip: practise a few minutes today, then try again tomorrow, "
        "in three days and in a week. This session repeats missed or hinted "
        "facts; review dates are suggestions, not scheduled reminders. "
        "Practice results are kept only while this screen remains loaded.", "15sp", body))
    queue = []
    state = {"index": 0, "solved": 0, "streak": 0, "best": 0,
             "correct": False, "hint": False, "mistake": False}
    requeued = set()

    def redraw(*_):
        graphic.canvas.clear()
        if not queue or not state["hint"] or graphic.height <= 0:
            return
        d, q = queue[state["index"]]
        cols = min(4, d)
        rows = (d + cols - 1) // cols
        cell_w = max(1, graphic.width / cols)
        cell_h = max(1, graphic.height / rows)
        size = max(1, min(dp(10), (cell_w - dp(8)) / 5, (cell_h - dp(8)) / 4))
        with graphic.canvas:
            for group in range(d):
                gx = graphic.x + (group % cols) * cell_w + dp(2)
                gy = graphic.top - (group // cols + 1) * cell_h + dp(2)
                Color(.45,.52,.62,1)
                Line(rectangle=(gx,gy,max(1,cell_w-dp(4)),max(1,cell_h-dp(4))),width=1)
                Color(*accent)
                dot_cols = min(4,q)
                dot_rows = (q+dot_cols-1)//dot_cols
                pitch = size*1.2
                for j in range(q):
                    x = gx + (cell_w-dot_cols*pitch)/2 + (j%dot_cols)*pitch
                    y = gy + (cell_h-dot_rows*pitch)/2 + (j//dot_cols)*pitch
                    Ellipse(pos=(x,y),size=(size,size))
    graphic.bind(pos=redraw,size=redraw)

    def update_progress():
        progress.text = (f"Question {state['index']+1} of {len(queue)} | "
                         f"Independent streak: {state['streak']} | Best: {state['best']}")

    def ask():
        state.update(correct=False,hint=False,mistake=False)
        graphic.height = 0
        graphic.canvas.clear()
        hint_label.text = ""
        entry.text = ""
        entry.disabled = False
        check.disabled = False
        hint.disabled = False
        next_button.disabled = True
        next_button.text = "Next question"
        d,q = queue[state["index"]]
        question.text = f"{d*q} divided by {d} = ?"
        feedback.text = "How many times does the smaller number fit?"
        update_progress()

    def repeat_current():
        fact = queue[state["index"]]
        if fact not in requeued:
            requeued.add(fact)
            queue.append(fact)

    def show_hint(*_):
        if state["correct"]:
            return
        d,q = queue[state["index"]]
        state["hint"] = True
        state["streak"] = 0
        repeat_current()
        graphic.height = dp(205)
        hint_label.text = f"{d*q} dots in {d} equal boxes. Count the dots in ONE box."
        redraw()
        update_progress()

    def submit(*_):
        if state["correct"]:
            return
        try:
            value = int(entry.text.strip())
        except ValueError:
            feedback.text = "Enter a whole number first."
            return
        d,q = queue[state["index"]]
        if value != q:
            state["mistake"] = True
            state["streak"] = 0
            feedback.text = "Not quite. Try the visual hint or count in groups."
            show_hint()
            entry.text = ""
            return
        state["correct"] = True
        state["solved"] += 1
        if not state["hint"] and not state["mistake"]:
            state["streak"] += 1
            state["best"] = max(state["best"],state["streak"])
        feedback.text = f"Correct! {d} x {q} = {d*q}, so {d*q} divided by {d} = {q}."
        entry.disabled = True
        entry.focus = False
        check.disabled = True
        hint.disabled = True
        next_button.disabled = False
        if state["index"] == len(queue)-1:
            next_button.text = "Finish session"
        update_progress()

    def restart(*_):
        queue[:] = _division_facts(tables.text)
        requeued.clear()
        state.update(index=0,solved=0,streak=0,best=0,correct=False,hint=False,mistake=False)
        ask()

    def advance(*_):
        if not state["correct"]:
            return
        if state["index"] == len(queue)-1:
            feedback.text = (f"Well done! {state['solved']} questions solved. "
                             f"Best independent streak: {state['best']}. "
                             "Take a break or restart when you're ready.")
            next_button.disabled = True
            return
        state["index"] += 1
        ask()

    tables.bind(text=restart)
    check.bind(on_release=submit)
    entry.bind(on_text_validate=submit)
    hint.bind(on_release=show_hint)
    reset.bind(on_release=restart)
    next_button.bind(on_release=advance)
    restart()
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _spacetime_interval(seconds, light_seconds):
    """Flat spacetime interval in seconds squared, using distance / c."""
    return seconds ** 2 - light_seconds ** 2


def _gravity_clock_ratio(radius_in_rs):
    """Stationary clock outside an ideal nonrotating Schwarzschild mass."""
    if radius_in_rs <= 1:
        raise ValueError("A stationary clock must be outside the horizon.")
    return sqrt(1 - 1 / radius_in_rs)


def _hawking_temperature(solar_masses):
    """Ideal Schwarzschild black-hole temperature at infinity in kelvin."""
    if solar_masses <= 0:
        raise ValueError("Mass must be positive.")
    return 6.17e-8 / solar_masses


def _make_spacetime_screen(go_back):
    from math import pi, sin
    from kivy.graphics import Color, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="quantum_spacetime_lab")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Quantum Spacetime Lab", "22sp", accent, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(value):
        content.add_widget(_wrapped_label(value, "19sp", accent, bold=True))

    def lesson(value):
        content.add_widget(_wrapped_label(value, "16sp", body))

    def control(minimum, maximum, value, step):
        label = _wrapped_label("", "16sp", body)
        slider = Slider(min=minimum, max=maximum, value=value, step=step,
                        size_hint_y=None, height=dp(44))
        content.add_widget(label)
        content.add_widget(slider)
        return label, slider

    lesson("Offline educational lab: relativity is experimentally tested; string "
           "theory, parallel universes and traversable wormholes are not established.")
    heading("1. Gravity and clocks")
    lesson("A clock held stationary near a nonrotating spherical mass runs slower "
           "than a clock very far away. Rs is the Schwarzschild radius.")
    radius_label, radius = control(1.1, 20, 3, 0.1)
    gravity_result = _wrapped_label("", "17sp", accent, bold=True)
    content.add_widget(gravity_result)

    def update_gravity(*_):
        ratio = _gravity_clock_ratio(radius.value)
        radius_label.text = f"Distance from centre: {radius.value:.1f} Rs"
        gravity_result.text = (
            f"Far-away clock: 1.00 hour\n"
            f"Nearby clock: {ratio:.3f} hours ({60*ratio:.1f} minutes)\n"
            f"Nearby clock rate: {100*ratio:.1f}%"
        )
    radius.bind(value=update_gravity)
    update_gravity()
    lesson("This idealised model assumes a stationary clock outside the horizon; "
           "hovering close to a real black hole would require extreme acceleration.")

    heading("2. Light cones and timelike curves")
    lesson("In flat spacetime, a light cone separates events that light or a "
           "slower signal can reach from events outside its reach. A massive "
           "object follows a timelike path; light follows a lightlike path.")
    distance_label, distance = control(0, 2, 0.6, 0.1)
    cone = Widget(size_hint_y=None, height=dp(180))
    content.add_widget(cone)
    interval_result = _wrapped_label("", "17sp", accent, bold=True)
    content.add_widget(interval_result)

    def update_cone(*_):
        xval = distance.value
        interval = _spacetime_interval(1, xval)
        distance_label.text = f"Separation: {xval:.1f} light-seconds in 1 second"
        if abs(interval) < 1e-9:
            description = "LIGHTLIKE: light can connect these events."
        elif interval > 0:
            description = f"TIMELIKE: possible at {xval*100:.0f}% of light speed.\nProper time: {sqrt(interval):.3f} seconds."
        else:
            description = "SPACELIKE: no signal at or below light speed can connect these events in this frame."
        interval_result.text = f"Interval: {interval:.2f} seconds squared\n{description}"
        cone.canvas.clear()
        cx, cy = cone.center_x, cone.center_y
        scale = min(cone.width / 4.6, cone.height / 2.5)
        with cone.canvas:
            Color(0.45, 0.52, 0.62, 1)
            Line(points=[cx-2.2*scale, cy, cx+2.2*scale, cy], width=1)
            Line(points=[cx, cy-1.1*scale, cx, cy+1.1*scale], width=1)
            Color(1, 0.75, 0.25, 1)
            Line(points=[cx-1.1*scale, cy-1.1*scale, cx+1.1*scale, cy+1.1*scale], width=1.5)
            Line(points=[cx+1.1*scale, cy-1.1*scale, cx-1.1*scale, cy+1.1*scale], width=1.5)
            Color(*(accent if interval >= -1e-9 else (1, 0.4, 0.4, 1)))
            Line(points=[cx, cy, cx+xval*scale, cy+scale], width=2.3)
            Line(circle=(cx+xval*scale, cy+scale, dp(4)), width=1.5)
    distance.bind(value=update_cone)
    cone.bind(pos=update_cone, size=update_cone)
    update_cone()
    lesson("Diagram: vertical axis = time; horizontal axis = distance in light-seconds. "
           "Gold diagonals = light paths. The coloured segment connects the starting event to the chosen event.")
    heading("Closed timelike curves")
    lesson("A closed timelike curve is a hypothetical path through spacetime "
           "that returns to its own starting event while local time moves forward. "
           "Certain solutions of Einstein's equations contain such curves, but no "
           "physical example or method of constructing one has been verified. "
           "Ordinary time dilation does not allow travel into the past.")

    heading("3. Vibrating strings")
    lesson("Imagine the harmonics of a cello string. String theory proposes that "
           "different quantum string states could correspond to different particles. "
           "The simple standing wave below is an analogy, not a calculation of quantum strings.")
    mode_label, mode = control(1, 6, 1, 1)
    wave = Widget(size_hint_y=None, height=dp(115))
    content.add_widget(wave)

    def update_wave(*_):
        n = int(mode.value)
        mode_label.text = f"Classical harmonic: {n} (relative frequency {n} x fundamental)"
        wave.canvas.clear()
        x0, y0 = wave.x + dp(8), wave.center_y
        length = max(1, wave.width - dp(16))
        amplitude = wave.height * 0.36
        points = []
        for i in range(121):
            t = i / 120
            points.extend((x0 + t*length, y0 + amplitude*sin(n*pi*t)))
        with wave.canvas:
            Color(0.45, 0.52, 0.62, 1)
            Line(points=[x0, y0, x0+length, y0], width=1)
            Color(*accent)
            Line(points=points, width=2)
    mode.bind(value=update_wave)
    wave.bind(pos=update_wave, size=update_wave)
    update_wave()

    heading("4. Extra dimensions and parallel universes")
    lesson("Superstring models use 10 spacetime dimensions: 3 familiar spatial "
           "dimensions, 1 time dimension and 6 additional spatial dimensions. "
           "Different mathematical ways of arranging the extra dimensions can "
           "lead to different low-energy physics.")
    lesson("The string landscape contains many possible mathematical solutions. "
           "Some cosmological proposals connect these to a multiverse, but solutions "
           "are not evidence that other universes physically exist. No parallel "
           "universe or communication with one has been demonstrated.")
    heading("5. Wormholes")
    lesson("Wormholes are hypothetical connections between spacetime regions. "
           "Mathematical models do not show that a traversable wormhole exists in "
           "nature or that it can be built. This is an open research question.")

    heading("6. Stephen Hawking research")
    lesson("Hawking connected general relativity and quantum field theory. "
           "His work includes black-hole thermodynamics, cosmology, and the question "
           "of whether the laws of physics prevent travel into the past.")

    heading("Hawking radiation calculator")
    lesson("Hawking predicted that a nonrotating, uncharged black hole has a "
           "temperature that decreases as its mass increases. Move the mass slider "
           "through powers of ten (one solar mass is the mass of our Sun).")
    mass_label, mass_power = control(0, 9, 1, 1)
    hawking_result = _wrapped_label("", "17sp", accent, bold=True)
    content.add_widget(hawking_result)

    def update_hawking(*_):
        solar_masses = 10 ** int(mass_power.value)
        temperature = _hawking_temperature(solar_masses)
        mass_label.text = f"Black-hole mass: {solar_masses:,} solar masses"
        hawking_result.text = (
            f"Predicted temperature: {temperature:.3e} K\n"
            f"Schwarzschild radius: {2.953*solar_masses:,.1f} km\n"
            f"Cosmic microwave background: approximately 2.725 K\n"
            f"Background / black-hole temperature: {2.725/temperature:.2e}"
        )
    mass_power.bind(value=update_hawking)
    update_hawking()
    lesson("For example, doubling the mass halves the predicted temperature. "
           "These temperatures are exceedingly low compared with the background "
           "radiation. This is a theoretical calculation for an ideal Schwarzschild "
           "black hole, not measured radiation. Laboratory analogues are not direct "
           "detections from astronomical black holes. In today's cosmic background "
           "these black holes absorb more energy from that background than they emit.")

    heading("Chronology protection (1992)")
    lesson("Hawking studied whether spacetime could develop closed timelike curves. "
           "His calculations suggested that quantum effects might grow strong enough "
           "to prevent such curves forming. This is the chronology protection "
           "conjecture, not a proof covering every possible spacetime. A complete "
           "theory of quantum gravity is still missing.")

    heading("Hartle-Hawking no-boundary proposal (1983)")
    lesson("James Hartle and Stephen Hawking proposed a quantum description of the "
           "early universe without an ordinary initial time boundary. This is a "
           "mathematical proposal, not a demonstrated account of the origin of time.")

    heading("Hawking-Hertog final multiverse model (2018)")
    lesson("In A Smooth Exit from Eternal Inflation, Hawking and Thomas Hertog used "
           "ideas from string theory and holography to describe the early universe. "
           "Their model suggests a more restricted range of possible universes than "
           "some earlier eternal-inflation models. It neither proves that multiple "
           "universes exist nor offers a way to communicate with or visit them. "
           "Possible signatures in primordial gravitational waves could help test "
           "models of early-universe physics, but no such confirmation has been established.")
    lesson("Research sources: Hawking, Chronology Protection Conjecture (1992), "
           "DOI 10.1103/PhysRevD.46.603; Hawking and Hertog, A Smooth Exit from "
           "Eternal Inflation? (2018), JHEP 04 (2018) 147; University of Cambridge, "
           "Taming the multiverse (2018); University of Zurich, General Relativity "
           "lecture notes, section 6.3 (Hawking temperature).")

    heading("Knowledge check")
    feedback = _wrapped_label("Tap a statement to check its scientific status.", "16sp", body)
    for choice, message in (
        ("Time dilation is measured", "Correct. Clock experiments and particle measurements confirm time dilation."),
        ("String theory proves parallel universes", "Not established. Mathematical possibilities are not experimental proof."),
        ("Timelike curves prove past travel", "Not established. Closed timelike curves occur in certain mathematical models, not demonstrated machines."),
        ("Larger black holes are colder", "Correct for ideal nonrotating, uncharged black holes: temperature is inversely proportional to mass."),
        ("Hawking proved the multiverse", "Not established. Hawking and Hertog proposed a mathematical cosmological model, not observational proof."),

    ):
        button = Button(text=choice, size_hint_y=None, height=dp(52))
        button.bind(on_release=lambda _button, msg=message: setattr(feedback, "text", msg))
        content.add_widget(button)
    content.add_widget(feedback)
    lesson("Further reading: Einstein Online (Max Planck Institute for Gravitational "
           "Physics); Caltech string theory research; NASA Cosmicopia on wormholes. "
           "For velocity-based clock comparisons, open the existing Time Dilation Lab.")

    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def _toy_page_curves(fraction):
    """Normalized schematic curves, not a physical evaporation calculation."""
    if not 0 <= fraction <= 1:
        raise ValueError("Fraction must be between 0 and 1.")
    return fraction, 2 * min(fraction, 1 - fraction)


def _chaos_series(start, steps, growth=3.99):
    """Dimensionless logistic map; includes the initial state."""
    if not 0 <= start <= 1 or not 0 <= growth <= 4 or steps < 0:
        raise ValueError("Invalid logistic-map inputs.")
    states = [start]
    for _ in range(steps):
        x = states[-1]
        states.append(growth * x * (1 - x))
    return states


def _branch_probabilities(angle_degrees):
    """Born-rule probabilities for a normalized real two-state qubit."""
    from math import radians, sin, cos
    angle = radians(angle_degrees)
    return cos(angle) ** 2, sin(angle) ** 2


def _make_information_lab_screen(go_back):
    from kivy.graphics import Color, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="information_chaos_lab")
    accent = (0, 0.875, 1, 1)
    gold = (1, 0.75, 0.25, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
    panel.add_widget(_wrapped_label("Information & Chaos Lab", "22sp", accent, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(value):
        content.add_widget(_wrapped_label(value, "19sp", accent, bold=True))

    def lesson(value):
        content.add_widget(_wrapped_label(value, "16sp", body))

    def control(low, high, value, step):
        label = _wrapped_label("", "16sp", body)
        slider = Slider(min=low, max=high, value=value, step=step,
                        size_hint_y=None, height=dp(44))
        content.add_widget(label)
        content.add_widget(slider)
        return label, slider

    def graph():
        w = Widget(size_hint_y=None, height=dp(155))
        content.add_widget(w)
        return w

    def plot(w, series, selected=None):
        # Each series contains dimensionless x/y pairs in the unit square.
        w.canvas.clear()
        left, bottom = w.x + dp(10), w.y + dp(10)
        width, height = max(1, w.width-dp(20)), max(1, w.height-dp(20))
        def xy(x, y):
            return left + width*x, bottom + height*y
        with w.canvas:
            Color(0.45, 0.52, 0.62, 1)
            Line(points=[*xy(0, 1), *xy(0, 0), *xy(1, 0)], width=1)
            for color, values in series:
                points = [v for x, y in values for v in xy(x, y)]
                if len(points) >= 4:
                    Color(*color)
                    Line(points=points, width=1.8)
            if selected is not None:
                Color(0.8, 0.8, 0.8, 0.9)
                Line(points=[*xy(selected, 0), *xy(selected, 1)], width=1)

    lesson("Offline learning: distinguish mathematical models, experimental evidence "
           "and interpretations. None of these activities demonstrates travel between universes.")
    heading("1. Black hole information paradox")
    lesson("Hawking's original calculation predicted nearly thermal radiation. If an "
           "isolated black hole evaporates completely and its final radiation contains "
           "no record of the initial quantum state, information would be lost. "
           "That conflicts with unitary quantum evolution, which preserves information.")
    lesson("Imagine scrambling a file with a reversible transformation: the original "
           "bits can be recovered with the right information. Deleting all distinguishable "
           "records is different. Quantum information concerns the complete quantum "
           "state, not a readable message escaping a black hole.")
    heading("Page curve comparison")
    lesson("Gold: idealised information-loss picture, where radiation entropy rises. "
           "Cyan: schematic information-preserving Page curve, which returns to zero "
           "for an initially pure isolated system after complete evaporation.")
    time_label, elapsed = control(0, 100, 50, 1)
    page_graph = graph()
    page_result = _wrapped_label("", "17sp", accent, bold=True)
    content.add_widget(page_result)

    def update_page(*_):
        f = elapsed.value / 100
        lost, preserved = _toy_page_curves(f)
        time_label.text = f"Illustrative progress: {elapsed.value:.0f}%"
        page_result.text = (
            f"Gold - information loss: {lost:.2f} (arbitrary units)\\n"
            f"Cyan - information preserved: {preserved:.2f} (arbitrary units)"
        )
        plot(page_graph, ((gold, [(0,0),(1,1)]),
                          (accent, [(0,0),(.5,1),(1,0)])), f)
    elapsed.bind(value=update_page)
    page_graph.bind(pos=update_page, size=update_page)
    update_page()
    lesson("Horizontal axis: schematic evolution. Vertical axis: illustrative entropy, "
           "not measured data. The triangular curves are teaching sketches; the actual "
           "Page time and entropy depend on the physical model. Quantum extremal surfaces "
           "and islands reproduce Page curves in certain gravitational models, which "
           "supports information preservation. Detailed mechanisms for real evaporating "
           "black holes remain an active research subject.")
    heading("2. Holographic principle")
    lesson("In some quantum-gravity models, a gravitational spacetime has an equivalent "
           "description in a lower-dimensional quantum theory. This is a precise mathematical "
           "relationship in certain settings, not proof that space is a screen or a computer game.")

    heading("3. Butterfly effect")
    lesson("Chaos means small differences in starting conditions can grow rapidly "
           "even when the rules are deterministic. A logistic map is a simple example: "
           "next x = 3.99 x (1 - x). Compare two nearly identical starting values.")
    step_label, steps = control(0, 40, 20, 1)
    chaos_graph = graph()
    chaos_result = _wrapped_label("", "17sp", accent, bold=True)
    content.add_widget(chaos_result)
    a = _chaos_series(.300000, 40)
    b = _chaos_series(.300001, 40)

    def update_chaos(*_):
        i = int(steps.value)
        step_label.text = f"Iteration: {i} of 40"
        chaos_result.text = (
            f"Cyan: {a[i]:.6f} | Gold: {b[i]:.6f}\\n"
            f"Absolute separation: {abs(a[i]-b[i]):.6f}"
        )
        plot(chaos_graph, ((accent, [(j/40, a[j]) for j in range(41)]),
                           (gold, [(j/40, b[j]) for j in range(41)])), i/40)
    steps.bind(value=update_chaos)
    chaos_graph.bind(pos=update_chaos, size=update_chaos)
    update_chaos()
    lesson("Horizontal axis: iteration 0-40. Vertical axis: state x from 0 to 1. "
           "Small differences need not grow monotonically, but predictions can diverge "
           "dramatically. This is a toy model, not a forecast or a claim that "
           "a particular butterfly causes a particular storm.")

    heading("4. Quantum branching")
    lesson("Hugh Everett proposed an interpretation in which the universal quantum "
           "state evolves without collapse and measurement-like interactions produce "
           "effectively separate branches through decoherence. This is called the "
           "many-worlds interpretation. It is not proof of separate accessible realities.")
    lesson("Explore a real-amplitude qubit state: cos(angle)|0> + sin(angle)|1>. "
           "The Born rule predicts the probabilities for a measurement in this basis.")
    angle_label, theta = control(0, 90, 45, 1)
    p0_label = _wrapped_label("", "16sp", body)
    p0_bar = ProgressBar(max=100, size_hint_y=None, height=dp(18))
    p1_label = _wrapped_label("", "16sp", body)
    p1_bar = ProgressBar(max=100, size_hint_y=None, height=dp(18))
    for w in (p0_label, p0_bar, p1_label, p1_bar):
        content.add_widget(w)

    def update_branch(*_):
        p0, p1 = _branch_probabilities(theta.value)
        angle_label.text = f"State angle: {theta.value:.0f} degrees"
        p0_label.text = f"Outcome 0: {100*p0:.1f}%"
        p1_label.text = f"Outcome 1: {100*p1:.1f}%"
        p0_bar.value = 100*p0
        p1_bar.value = 100*p1
    theta.bind(value=update_branch)
    update_branch()
    lesson("These probabilities are standard quantum predictions, not a count of "
           "universes. The app calculates probabilities on a classical computer; "
           "it does not perform quantum measurements or create branches. Many-worlds "
           "is one interpretation, not a uniquely confirmed explanation or a way "
           "to move or send information between branches.")

    heading("5. The simulation hypothesis")
    lesson("Nick Bostrom's 2003 philosophical argument considers what could follow "
           "if advanced civilizations could and did run vast numbers of conscious "
           "ancestor simulations. These assumptions are not established. The argument "
           "does not demonstrate that our universe is a simulation.")
    lesson("Mathematical patterns, quantum randomness, chaos, coincidences and "
           "holographic descriptions are not evidence of computer-generated reality. "
           "A scientific hypothesis needs distinct testable predictions. No reliable "
           "evidence establishes that our world is simulated.")

    heading("Knowledge check")
    feedback = _wrapped_label("Tap a statement to check it.", "16sp", body)
    for choice, msg in (
        ("Chaos is the same as randomness", "Not correct. Deterministic rules can display chaos."),
        ("Page curves are entropy models", "Correct. These sketches illustrate different predictions about radiation entropy."),
        ("Branch weights are probabilities", "Correct. The Born rule predicts measurement probabilities, not the number of worlds."),
        ("Simulation is proven", "Not established. The simulation hypothesis is a philosophical argument, not verified evidence."),
    ):
        button = Button(text=choice, size_hint_y=None, height=dp(52))
        button.bind(on_release=lambda _btn, answer=msg: setattr(feedback, "text", answer))
        content.add_widget(button)
    content.add_widget(feedback)
    lesson("Further reading: Page, Information in Black Hole Radiation (1993); "
           "Almheiri et al., JHEP 03 (2020) 149, DOI 10.1007/JHEP03(2020)149; "
           "Cornell University, Chaos and Lyapunov Exponent Exercise; Stanford "
           "Encyclopedia of Philosophy, Everettian Quantum Mechanics; Bostrom, "
           "Are You Living in a Computer Simulation? (2003).")

    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen



def _coda_arm_position(shoulder, elbow):
    """Planar two-link arm, angles in degrees relative to horizontal/upper arm."""
    from math import cos, sin, radians
    a, b = radians(shoulder), radians(shoulder + elbow)
    joint = (0.30 * cos(a), 0.30 * sin(a))
    end = (joint[0] + 0.25 * cos(b), joint[1] + 0.25 * sin(b))
    return joint, end


def _coda_balance(lean, load_kg, load_offset, stance_cm):
    """Static toy center-of-mass projection, not a walking controller."""
    from math import radians, sin
    mass = 50.0
    body_x = 0.60 * sin(radians(lean))
    center = (mass * body_x + load_kg * load_offset) / (mass + load_kg)
    margin = stance_cm / 200.0 - abs(center)
    return center, margin


def _coda_step(distance, stopped, sensor_ok, margin):
    """Advance a fictional robot by at most 0.10 m under a simple safety rule."""
    if stopped or not sensor_ok or margin <= 0 or distance <= 0.30 + 1e-9:
        return distance, True
    return max(0.30, distance - 0.10), False


def _coda_pick_and_place(state, command):
    """Three-station, offline training model. No hardware I/O."""
    arm, block = state
    if command == "reset":
        return ("home", "pickup"), "Ready. Move the arm to the pickup station."
    if block == "tray":
        return state, "Transfer complete. Reset to try again."
    if command == "pickup":
        if block == "held":
            return state, "The block is held. Move to the tray next."
        return ("pickup", block), "Above the block. Close the gripper."
    if command == "close":
        if block == "held":
            return state, "The gripper is already holding the block."
        if arm != "pickup":
            return state, "Move to the pickup station before closing."
        return (arm, "held"), "Block gripped. Move to the tray."
    if command == "tray":
        if block != "held":
            return state, "Pick up the block first. The arm has not moved."
        return ("tray", block), "Above the tray. Open the gripper to place the block."
    if command == "open":
        if block != "held":
            return state, "The gripper is empty. Pick up the block first."
        if arm != "tray":
            return state, "Release blocked outside the tray. The block is still held."
        return (arm, "tray"), "Pass! The block is in the tray."
    return state, "Unknown command. Nothing moved."


def _make_coda_robotics_screen(go_back):
    from kivy.graphics import Color, Line, Ellipse
    from kivy.uix.widget import Widget

    screen = Screen(name="coda_robotics_lab")
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    gold = (1, 0.75, 0.25, 1)
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(8))
    panel.add_widget(_wrapped_label("CODA Robotics Lab", "22sp", accent, bold=True))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def lesson(value):
        content.add_widget(_wrapped_label(value, "15sp", body))

    def heading(value):
        content.add_widget(_wrapped_label(value, "19sp", accent, bold=True))

    def control(low, high, value, step):
        label = _wrapped_label("", "16sp", body)
        slider = Slider(min=low, max=high, value=value, step=step,
                        size_hint_y=None, height=dp(44))
        content.add_widget(label)
        content.add_widget(slider)
        return label, slider

    def result():
        label = _wrapped_label("", "16sp", accent, bold=True)
        content.add_widget(label)
        return label

    def action(title, callback):
        button = Button(text=title, size_hint_y=None, height=dp(48))
        button.bind(on_release=callback)
        content.add_widget(button)
        return button

    lesson("Virtual humanoid training bench. No real robot, camera, microphone, "
           "motor, or external network is connected. All readings are simulated.")
    heading("1. Robot arm - joint movement")
    lesson("Move the shoulder and elbow. The cyan links represent a 30 cm upper "
           "arm and a 25 cm forearm in a two-dimensional plane.")
    shoulder_label, shoulder = control(-90, 90, 30, 1)
    elbow_label, elbow = control(0, 135, 45, 1)
    arm_view = Widget(size_hint_y=None, height=dp(210))
    content.add_widget(arm_view)
    arm_result = result()

    def update_arm(*_):
        joint, end = _coda_arm_position(shoulder.value, elbow.value)
        shoulder_label.text = f"Shoulder: {shoulder.value:.0f} degrees"
        elbow_label.text = f"Elbow: {elbow.value:.0f} degrees"
        arm_result.text = (f"End position: {end[0]*100:.1f} cm horizontal, "
                           f"{end[1]*100:.1f} cm vertical\n"
                           f"Reach from shoulder: {hypot(*end)*100:.1f} cm")
        scale = max(1, min(arm_view.width, arm_view.height) / 1.25)
        x, y = arm_view.center
        jx, jy = x + joint[0]*scale, y + joint[1]*scale
        ex, ey = x + end[0]*scale, y + end[1]*scale
        arm_view.canvas.clear()
        with arm_view.canvas:
            Color(0.35, 0.42, 0.50, 1)
            Line(points=[arm_view.x, y, arm_view.right, y], width=1)
            Line(points=[x, arm_view.y, x, arm_view.top], width=1)
            Color(*accent)
            Line(points=[x, y, jx, jy, ex, ey], width=3)
            for px, py in ((x, y), (jx, jy)):
                Ellipse(pos=(px-dp(5), py-dp(5)), size=(dp(10), dp(10)))
            Color(*gold)
            Ellipse(pos=(ex-dp(6), ey-dp(6)), size=(dp(12), dp(12)))

    shoulder.bind(value=update_arm)
    elbow.bind(value=update_arm)
    arm_view.bind(pos=update_arm, size=update_arm)
    update_arm()
    lesson("This is forward kinematics: the joint angles determine the hand "
           "position. It does not model torque, collisions or motor limits.")

    heading("2. Balance and center of mass")
    lesson("A virtual 50 kg robot stands still. Change its lean, load and "
           "support width. The load is held 35 cm to the right of center.")
    lean_label, lean = control(-30, 30, 0, 1)
    load_label, load = control(0, 10, 0, 0.5)
    stance_label, stance = control(10, 60, 40, 1)
    balance_view = Widget(size_hint_y=None, height=dp(70))
    content.add_widget(balance_view)
    balance_result = result()

    heading("3. Obstacle sensing and safety")
    lesson("Set a fictional obstacle distance. Each step advances up to 10 cm. "
           "The controller refuses motion when the sensor fails, static balance "
           "is lost or the obstacle is within 30 cm. This is a teaching rule, "
           "not a real-world safety distance.")
    obstacle_label, obstacle = control(0.1, 2, 1.0, 0.1)
    sensor = Spinner(text="Sensor online", values=("Sensor online", "Sensor fault"),
                     size_hint_y=None, height=dp(48))
    content.add_widget(sensor)
    motion_result = result()
    state = {"stopped": False}

    def balance_values():
        return _coda_balance(lean.value, load.value, 0.35, stance.value)

    def update_status(*_):
        _, margin = balance_values()
        obstacle_label.text = f"Simulated obstacle distance: {obstacle.value:.2f} m"
        if sensor.text == "Sensor fault" or margin <= 0 or obstacle.value <= 0.30 + 1e-9:
            state["stopped"] = True
        motion_result.text = ("STOPPED - reset required" if state["stopped"]
                              else "READY - awaiting a simulated step")

    def update_balance(*_):
        center, margin = balance_values()
        lean_label.text = f"Body lean: {lean.value:.0f} degrees"
        load_label.text = f"Payload: {load.value:.1f} kg"
        stance_label.text = f"Support width: {stance.value:.0f} cm"
        status = "Inside support" if margin > 0 else "At or beyond support edge"
        balance_result.text = (f"{status}\nCenter offset: {center*100:+.1f} cm | "
                               f"Edge margin: {margin*100:+.1f} cm")
        x, y = balance_view.center
        scale = max(1, balance_view.width / 0.9)
        half = stance.value / 200
        balance_view.canvas.clear()
        with balance_view.canvas:
            Color(0.35, 0.42, 0.50, 1)
            Line(points=[balance_view.x, y, balance_view.right, y], width=1)
            Color(*accent)
            Line(points=[x-half*scale, y, x+half*scale, y], width=5)
            Color(*gold)
            Ellipse(pos=(x+center*scale-dp(7), y-dp(7)), size=(dp(14), dp(14)))
        update_status()

    def step_robot(*_):
        _, margin = balance_values()
        new_distance, stopped = _coda_step(obstacle.value, state["stopped"],
                                           sensor.text == "Sensor online", margin)
        state["stopped"] = stopped
        obstacle.value = new_distance
        update_status()

    def emergency_stop(*_):
        state["stopped"] = True
        update_status()

    def reset_stop(*_):
        state["stopped"] = False
        update_status()

    action("Simulate one step", step_robot)
    stop_button = action("EMERGENCY STOP (virtual)", emergency_stop)
    stop_button.background_color = (1, 0.25, 0.25, 1)
    action("Reset stop - checks conditions", reset_stop)
    lesson("A reset never moves the robot. Real humanoids need validated "
           "dynamic balance, independent safety systems, supervision and tested "
           "hardware controls. This static model cannot predict safe walking.")

    for slider in (lean, load, stance):
        slider.bind(value=update_balance)
    balance_view.bind(size=update_balance, pos=update_balance)
    obstacle.bind(value=update_status)
    sensor.bind(text=update_status)
    update_balance()

    heading("4. Training challenge")
    lesson("Keep the robot balanced, start 1 m from the obstacle and step "
           "until it stops. Try a sensor fault, then restore the sensor and "
           "reset. Notice that reset alone does not cause movement.")
    feedback = result()
    feedback.text = "Which action is safest when a sensor fails?"
    action("Continue walking", lambda *_: setattr(feedback, "text",
           "Incorrect. The controller cannot confirm the path is clear."))
    action("Stop and check the sensor", lambda *_: setattr(feedback, "text",
           "Correct. Stop movement, diagnose the fault and verify conditions."))
    action("Ignore the fault", lambda *_: setattr(feedback, "text",
           "Incorrect. A sensor fault must not be ignored."))

    heading("5. Pick-and-place challenge")
    lesson("Move one block from the pickup station to the tray. The simulator "
           "only allows release above the tray. This is separate from the walking exercise.")
    from kivy.graphics import Rectangle
    transfer_view = Widget(size_hint_y=None, height=dp(112))
    content.add_widget(transfer_view)
    transfer_summary = result()
    transfer_feedback = result()
    transfer = {"state": ("home", "pickup")}

    def draw_transfer(*_):
        arm, block = transfer["state"]
        x, y = transfer_view.pos
        w, h = transfer_view.size
        if w <= dp(24) or h <= dp(24):
            return
        stations = {"home": x + 0.12 * w, "pickup": x + 0.39 * w, "tray": x + 0.80 * w}
        base, floor = stations["home"], y + h * 0.20
        grip_x, grip_y = stations[arm], y + h * 0.53
        jaw = dp(4) if block == "held" else dp(9)
        cube = dp(12)
        with transfer_view.canvas:
            Color(*body)
            for station in ("pickup", "tray"):
                sx = stations[station]
                Line(points=(sx - dp(15), floor, sx + dp(15), floor), width=1.3)
            Color(*accent)
            Line(points=(base, floor, base, y + h * 0.82,
                         grip_x, y + h * 0.82, grip_x, grip_y), width=2)
            Line(points=(grip_x - jaw, grip_y - dp(8), grip_x - jaw, grip_y,
                         grip_x + jaw, grip_y, grip_x + jaw, grip_y - dp(8)), width=1.5)
            Color(*gold)
            block_x = grip_x if block == "held" else stations[block]
            block_y = grip_y - cube if block == "held" else floor + dp(2)
            Rectangle(pos=(block_x - cube / 2, block_y), size=(cube, cube))

    def refresh_transfer():
        arm, block = transfer["state"]
        arm_text = {"home": "Home", "pickup": "Pickup station", "tray": "Tray"}
        block_text = {"pickup": "At pickup", "held": "In gripper", "tray": "In tray"}
        transfer_summary.text = f"Arm: {arm_text[arm]}   |   Block: {block_text[block]}"
        transfer_view.canvas.clear()
        draw_transfer()

    def transfer_command(command, *_):
        transfer["state"], transfer_feedback.text = _coda_pick_and_place(transfer["state"], command)
        refresh_transfer()

    def redraw_transfer(*_):
        transfer_view.canvas.clear()
        draw_transfer()

    transfer_view.bind(pos=redraw_transfer, size=redraw_transfer)
    action("Move to pickup", partial(transfer_command, "pickup"))
    action("Close gripper", partial(transfer_command, "close"))
    action("Move to tray", partial(transfer_command, "tray"))
    action("Open gripper", partial(transfer_command, "open"))
    action("Reset pick-and-place", partial(transfer_command, "reset"))
    transfer_command("reset")

    lesson("Offline Phase 1 of Project CODA. No Tesla or other proprietary "
           "robot API is required or connected.")

    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


class _CodaAutonomy:
    """Deterministic, offline grid-world; never sends commands to hardware."""
    width, height = 7, 6
    dock = (0, 0)
    fixed = frozenset({(2, 0), (2, 1), (2, 2), (4, 3), (4, 4)})
    extra = (3, 3)
    items = {"Red component": (6, 4), "Blue component": (4, 1)}

    def __init__(self):
        self.pos = self.dock
        self.battery = 35
        self.pending = dict(self.items)
        self.carry = None
        self.delivered = []
        self.blocked = False
        self.sensor = True
        self.stopped = False
        self.ticks = 0
        self.status = "Ready. Start or step through a delivery mission."
        self.route = []

    @property
    def walls(self):
        return self.fixed | ({self.extra} if self.blocked else set())

    def path(self, start, end):
        from collections import deque
        queue = deque([(start, [])])
        seen = {start}
        while queue:
            cell, route = queue.popleft()
            if cell == end:
                return route
            x, y = cell
            for nxt in ((x+1, y), (x, y+1), (x-1, y), (x, y-1)):
                if (0 <= nxt[0] < self.width and 0 <= nxt[1] < self.height
                        and nxt not in seen and nxt not in self.walls):
                    seen.add(nxt)
                    queue.append((nxt, route + [nxt]))
        return None

    def halt(self, reason):
        self.stopped = True
        self.route = []
        self.status = reason

    def reset_stop(self):
        if not self.sensor:
            self.status = "Reset refused: restore the simulated sensor first."
            return
        self.stopped = False
        self.status = "Stop reset. Movement requires Start or Step."

    def toggle_obstacle(self):
        if not self.blocked and self.pos == self.extra:
            self.status = "Cannot add obstacle on the robot's current cell."
            return
        self.blocked = not self.blocked
        self.route = []
        self.status = "Obstacle map changed. Next step replans."

    def tick(self):
        if self.stopped or not self.sensor:
            self.halt("STOPPED: safety latch or sensor fault.")
            return False
        if not self.pending and self.carry is None:
            self.status = "MISSION COMPLETE: all components delivered."
            self.route = []
            return False
        self.ticks += 1
        home = self.path(self.pos, self.dock)
        if home is None or self.battery < len(home):
            self.halt("STOPPED: no safe route to charging dock.")
            return False
        if self.pos == self.dock and self.carry:
            self.delivered.append(self.carry)
            self.carry = None
            self.status = "Component delivered at dock."
            self.route = []
            return True
        if self.pos == self.dock and self.battery < 35:
            self.battery = min(100, self.battery + 20)
            self.status = "Charging at dock."
            self.route = []
            return True
        candidates = []
        if not self.carry:
            for name, cell in self.pending.items():
                outbound = self.path(self.pos, cell)
                inbound = self.path(cell, self.dock)
                if outbound is not None and inbound is not None:
                    candidates.append((len(outbound), name, outbound, inbound))
        candidates.sort(key=lambda entry: (entry[0], entry[1]))
        if self.carry:
            route, action = home, "Returning with " + self.carry
        elif not candidates:
            self.halt("STOPPED: no reachable component.")
            return False
        else:
            _, name, outbound, inbound = candidates[0]
            # One simulated energy unit per move and pick; retain 5 at dock.
            required = len(outbound) + len(inbound) + 1 + 5
            if self.battery < required:
                if self.pos == self.dock:
                    if self.battery >= 100:
                        self.halt("STOPPED: mission exceeds battery capacity.")
                        return False
                    self.battery = min(100, self.battery + 20)
                    self.status = "Charging before next delivery."
                    return True
                route, action = home, "Low battery: returning to dock"
            elif not outbound:
                self.carry = name
                del self.pending[name]
                self.battery -= 1
                self.status = "Vision identified " + name + "; picked up."
                self.route = inbound
                return True
            else:
                route, action = outbound, "Navigating to " + name
        if not route or self.battery < 1 or route[0] in self.walls:
            self.halt("STOPPED: route unavailable.")
            return False
        self.pos = route[0]
        self.battery -= 1
        self.route = route[1:]
        self.status = action
        return True


def _make_coda_autonomous_screen(go_back):
    from kivy.clock import Clock
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="coda_autonomous_lab")
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("CODA Autonomous Robotics", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Offline simulation | no real robot or camera connected", "13sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    state = {"robot": _CodaAutonomy(), "event": None}

    map_view = Widget(size_hint_y=None, height=dp(255))
    content.add_widget(map_view)
    content.add_widget(_wrapped_label("Cyan: CODA  |  Green: dock  |  Red/blue: components\nGrey: obstacle  |  Yellow: planned route", "13sp", body))
    telemetry = _wrapped_label("", "15sp", body)
    content.add_widget(telemetry)
    battery = ProgressBar(max=100, value=35, size_hint_y=None, height=dp(18))
    content.add_widget(battery)
    status = _wrapped_label("", "16sp", accent, bold=True)
    content.add_widget(status)

    def draw(*_):
        r = state["robot"]
        cell = min(map_view.width / r.width, map_view.height / r.height)
        ox = map_view.x + (map_view.width - r.width * cell) / 2
        oy = map_view.y + (map_view.height - r.height * cell) / 2
        def rect_at(p, color):
            x, y = p
            Color(*color)
            Rectangle(pos=(ox+x*cell+1, oy+y*cell+1),
                      size=(max(0, cell-2), max(0, cell-2)))
        map_view.canvas.clear()
        with map_view.canvas:
            for x in range(r.width):
                for y in range(r.height):
                    rect_at((x, y), (0.11, 0.17, 0.23, 1))
            rect_at(r.dock, (0.12, 0.53, 0.26, 1))
            for wall in r.walls:
                rect_at(wall, (0.40, 0.45, 0.51, 1))
            if r.route:
                Color(1, 0.83, 0.24, 1)
                points = []
                for x, y in [r.pos] + r.route:
                    points.extend((ox+(x+.5)*cell, oy+(y+.5)*cell))
                Line(points=points, width=2)
            for name, (x, y) in r.pending.items():
                Color(*( (0.95, 0.26, 0.35, 1) if name.startswith("Red")
                         else (0.25, 0.48, 1, 1)))
                Ellipse(pos=(ox+(x+.25)*cell, oy+(y+.25)*cell), size=(cell*.5, cell*.5))
            x, y = r.pos
            Color(*( (1, 0.24, 0.24, 1) if r.stopped else accent))
            Ellipse(pos=(ox+(x+.15)*cell, oy+(y+.15)*cell), size=(cell*.7, cell*.7))
            Color(0.06, 0.12, 0.18, 1)
            Rectangle(pos=(ox+(x+.32)*cell, oy+(y+.48)*cell), size=(cell*.36, cell*.11))

    def refresh(*_):
        r = state["robot"]
        battery.value = r.battery
        telemetry.text = (f"Position: {r.pos}   |   Battery: {r.battery}%\n"
                          f"Delivered: {len(r.delivered)}/{len(r.items)}   |   Steps: {r.ticks}\n"
                          f"Payload: {r.carry or 'None'}\n"
                          f"Simulated vision: {'ONLINE' if r.sensor else 'FAULT'}\n"
                          f"Safety latch: {'STOPPED' if r.stopped else 'READY'}")
        status.text = r.status
        draw()

    def pause(*_):
        if state["event"] is not None:
            state["event"].cancel()
            state["event"] = None

    def step(*_):
        pause()
        state["robot"].tick()
        refresh()

    def automatic(_dt):
        if not state["robot"].tick():
            pause()
        refresh()

    def start(*_):
        r = state["robot"]
        if r.stopped or not r.sensor:
            r.status = "Cannot start: clear the sensor fault and reset the stop."
        elif state["event"] is None:
            state["event"] = Clock.schedule_interval(automatic, 0.38)
            r.status = "Autonomous mission running."
        refresh()

    def emergency(*_):
        pause()
        state["robot"].halt("EMERGENCY STOP latched. Reset required.")
        refresh()

    def restore(*_):
        pause()
        state["robot"].reset_stop()
        refresh()

    def sensor_fault(*_):
        pause()
        r = state["robot"]
        r.sensor = not r.sensor
        if not r.sensor:
            r.halt("SENSOR FAULT: movement stopped.")
        else:
            r.status = "Sensor online. Reset stop before restarting."
        refresh()

    def obstacle(*_):
        state["robot"].toggle_obstacle()
        refresh()

    def reset(*_):
        pause()
        state["robot"] = _CodaAutonomy()
        refresh()

    def action(text, callback, color=None):
        btn = Button(text=text, size_hint_y=None, height=dp(48))
        if color:
            btn.background_color = color
        btn.bind(on_release=callback)
        content.add_widget(btn)

    action("Start autonomous mission", start, (0.3, 0.8, 0.5, 1))
    action("Single step", step)
    def pause_button(*_):
        pause()
        state["robot"].status = "Paused. Start or step to continue."
        refresh()
    action("Pause mission", pause_button)
    action("EMERGENCY STOP (virtual)", emergency, (1, 0.25, 0.25, 1))
    action("Toggle simulated sensor fault", sensor_fault)
    action("Reset safety stop", restore)
    action("Add / remove obstacle", obstacle)
    action("Reset mission", reset)
    content.add_widget(_wrapped_label(
        "Mission: locate both components, plan a collision-free route, pick them up "
        "and return to the dock. Try adding an obstacle while running, or injecting "
        "a sensor fault. The controller must stop on a fault and replan around obstacles. "
        "Vision is simulated from known object locations, not actual image recognition. "
        "Battery units and motion are educational estimates, not hardware specifications.",
        "14sp", body))
    map_view.bind(pos=draw, size=draw)
    screen.bind(on_leave=pause)
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    def leave(button):
        pause()
        go_back(button)
    back.bind(on_release=leave)
    panel.add_widget(back)
    screen.add_widget(panel)
    refresh()
    return screen



class _CodaVision:
    """Offline grid simulation: map built from synthetic line-of-sight readings."""
    width, height = 9, 7
    dock = (0, 0)
    fixed = frozenset({(2, 0), (2, 1), (2, 2), (4, 3), (4, 4),
                       (6, 1), (6, 2), (6, 3), (1, 5), (7, 5)})
    movable = (3, 4)
    targets = {"Red component": (8, 6), "Blue component": (5, 0)}
    directions = ((1, 0, "East"), (0, 1, "North"),
                  (-1, 0, "West"), (0, -1, "South"))
    capacity = 60
    reserve = 5

    def __init__(self):
        self.pos = self.dock
        self.battery = 24
        self.known = {self.dock: False}
        self.seen_items = {}
        self.remaining = dict(self.targets)
        self.delivered = []
        self.carry = None
        self.extra = False
        self.sensor = True
        self.stopped = False
        self.route = []
        self.readings = []
        self.ticks = 0
        self.status = "Ready to map the room."
        self.scan()

    @property
    def walls(self):
        return self.fixed | ({self.movable} if self.extra else set())

    def inside(self, p):
        return 0 <= p[0] < self.width and 0 <= p[1] < self.height

    def scan(self):
        if not self.sensor:
            self.readings = []
            return
        self.known[self.pos] = False
        visible = {self.pos}
        self.readings = []
        for dx, dy, direction in self.directions:
            for distance in range(1, 4):
                p = (self.pos[0]+dx*distance, self.pos[1]+dy*distance)
                if not self.inside(p):
                    self.readings.append((direction, distance, "boundary"))
                    break
                blocked = p in self.walls
                self.known[p] = blocked
                visible.add(p)
                if blocked:
                    self.readings.append((direction, distance, "obstacle"))
                    break
            else:
                self.readings.append((direction, 3, "clear through range"))
        for name, cell in self.remaining.items():
            if cell in visible:
                self.seen_items[name] = cell

    def path(self, start, goal):
        from collections import deque
        q = deque([(start, [])])
        seen = {start}
        while q:
            p, route = q.popleft()
            if p == goal:
                return route
            for dx, dy, _ in self.directions:
                n = p[0]+dx, p[1]+dy
                if n not in seen and self.known.get(n) is False:
                    seen.add(n)
                    q.append((n, route+[n]))
        return None

    def frontier(self, p):
        # A known clear cell beside an as-yet-unmapped cell.
        return any(self.inside((p[0]+dx, p[1]+dy)) and
                   (p[0]+dx, p[1]+dy) not in self.known
                   for dx, dy, _ in self.directions)

    def halt(self, reason):
        self.stopped = True
        self.route = []
        self.status = reason

    def reset_stop(self):
        if not self.sensor:
            self.status = "Restore the sensor before resetting."
            return
        self.stopped = False
        self.status = "Safety latch reset. Press Start or Step."

    def toggle_obstacle(self):
        if not self.extra and self.pos == self.movable:
            self.status = "Cannot place an obstacle on CODA."
            return
        self.extra = not self.extra
        self.route = []
        self.scan()
        self.status = "Room changed. Rescan and replan on next step."

    def tick(self):
        if self.stopped or not self.sensor:
            self.halt("STOPPED: safety latch or sensor unavailable.")
            return False
        if not self.remaining and not self.carry:
            self.route = []
            self.status = "MISSION COMPLETE: both components at dock."
            return False
        self.ticks += 1
        self.scan()
        home = self.path(self.pos, self.dock)
        if home is None or self.battery < len(home):
            self.halt("STOPPED: no known safe return route.")
            return False
        if self.pos == self.dock:
            if self.carry:
                self.delivered.append(self.carry)
                self.carry = None
                self.status = "Component delivered."
                return True
            if self.battery < self.capacity:
                self.battery = min(self.capacity, self.battery + 12)
                self.status = "Charging at dock."
                return True
        if self.carry:
            route, action = home, "Returning with " + self.carry
        else:
            choices = []
            for name, cell in self.seen_items.items():
                outbound = self.path(self.pos, cell)
                inbound = self.path(cell, self.dock)
                if outbound is not None and inbound is not None:
                    need = len(outbound)+len(inbound)+self.reserve+1
                    if self.battery >= need:
                        choices.append((len(outbound), name, outbound))
            if choices:
                _, name, route = min(choices)
                action = "Navigating to " + name
                if not route:
                    self.carry = name
                    del self.remaining[name]
                    del self.seen_items[name]
                    self.battery -= 1
                    self.route = home
                    self.status = "Synthetic camera identified " + name + "; collected."
                    return True
            else:
                # Explore only already-observed clear cells, keeping return energy.
                frontiers = []
                for cell, blocked in self.known.items():
                    if blocked or not self.frontier(cell):
                        continue
                    outbound = self.path(self.pos, cell)
                    inbound = self.path(cell, self.dock)
                    if outbound and inbound is not None and (
                        len(outbound)+len(inbound)+self.reserve <= self.battery
                    ):
                        frontiers.append((len(outbound), cell, outbound))
                if frontiers:
                    _, _, route = min(frontiers)
                    action = "Exploring the unknown room"
                elif self.pos != self.dock:
                    route, action = home, "Returning to charge or reassess"
                else:
                    self.halt("STOPPED: no reachable target or safe exploration route.")
                    return False
        if not route or self.battery <= 0 or route[0] in self.walls:
            self.halt("STOPPED: next cell is unsafe.")
            return False
        self.pos = route[0]
        self.battery -= 1
        self.route = route[1:]
        self.scan()
        self.status = action
        return True


def _make_coda_vision_screen(go_back):
    from kivy.clock import Clock
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="coda_vision_navigation")
    accent = (0, .875, 1, 1)
    body = (.89, .92, .96, 1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("CODA Vision & Navigation", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Synthetic camera and distance sensors | Offline simulation", "13sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    state = {"robot": _CodaVision(), "event": None}

    map_view = Widget(size_hint_y=None, height=dp(250))
    content.add_widget(map_view)
    content.add_widget(_wrapped_label(
        "Dark: unseen  |  Grey: wall  |  Green: dock\nCyan: CODA  |  Yellow: route  |  Red/blue: detected objects",
        "13sp", body))
    status = _wrapped_label("", "16sp", accent, bold=True)
    content.add_widget(status)
    telemetry = _wrapped_label("", "15sp", body)
    content.add_widget(telemetry)
    battery = ProgressBar(max=100, size_hint_y=None, height=dp(16))
    content.add_widget(battery)
    camera = _wrapped_label("", "15sp", body)
    content.add_widget(camera)
    sensors = _wrapped_label("", "15sp", body)
    content.add_widget(sensors)

    def draw(*_):
        r = state["robot"]
        cell = min(map_view.width/r.width, map_view.height/r.height)
        ox = map_view.x+(map_view.width-r.width*cell)/2
        oy = map_view.y+(map_view.height-r.height*cell)/2
        def square(p, color):
            x, y = p
            Color(*color)
            Rectangle(pos=(ox+x*cell+1, oy+y*cell+1),
                      size=(max(0, cell-2), max(0, cell-2)))
        def dot(p, color, inset):
            x, y = p
            Color(*color)
            Ellipse(pos=(ox+(x+inset)*cell, oy+(y+inset)*cell),
                    size=(cell*(1-2*inset), cell*(1-2*inset)))
        map_view.canvas.clear()
        with map_view.canvas:
            for x in range(r.width):
                for y in range(r.height):
                    p = (x, y)
                    square(p, (.06,.08,.12,1) if p not in r.known else
                           (.43,.49,.55,1) if r.known[p] else (.13,.25,.33,1))
            square(r.dock, (.13,.55,.29,1))
            if r.route:
                Color(1,.83,.24,1)
                points = []
                for x,y in [r.pos]+r.route:
                    points.extend((ox+(x+.5)*cell, oy+(y+.5)*cell))
                Line(points=points, width=2)
            for name,p in r.seen_items.items():
                dot(p, (1,.25,.32,1) if name.startswith("Red") else (.30,.55,1,1), .26)
            dot(r.pos, (1,.25,.25,1) if r.stopped else accent, .12)

    def refresh(*_):
        r = state["robot"]
        status.text = r.status
        battery.value = 100*r.battery/r.capacity
        telemetry.text = (
            f"Mapped: {len(r.known)}/{r.width*r.height} cells  |  Steps: {r.ticks}\n"
            f"Battery: {battery.value:.0f}%  |  Delivered: {len(r.delivered)}/2\n"
            f"Payload: {r.carry or 'None'}  |  Safety: {'STOPPED' if r.stopped else 'READY'}")
        camera.text = ("Camera memory: " + (", ".join(sorted(r.seen_items)) or "No objects detected")
                       if r.sensor else "Camera offline")
        sensors.text = ("Distance sensor (1 cell = 1 simulated metre)\n" +
                        "  |  ".join(f"{direction}: {distance} m ({kind})"
                                     for direction,distance,kind in r.readings)
                        if r.sensor else "Distance sensor FAULT")
        draw()

    def pause(*_):
        if state["event"] is not None:
            state["event"].cancel()
            state["event"] = None

    def run_step(*_):
        if not state["robot"].tick():
            pause()
        refresh()

    def step(*_):
        pause()
        run_step()

    def start(*_):
        r = state["robot"]
        if r.stopped or not r.sensor:
            r.status = "Restore sensor and reset safety latch before starting."
        elif state["event"] is None:
            state["event"] = Clock.schedule_interval(run_step, .35)
            r.status = "Autonomous exploration running."
        refresh()

    def pause_button(*_):
        pause()
        state["robot"].status = "Paused. Start or Step to continue."
        refresh()

    def stop(*_):
        pause()
        state["robot"].halt("EMERGENCY STOP latched.")
        refresh()

    def reset_stop(*_):
        pause()
        state["robot"].reset_stop()
        refresh()

    def fault(*_):
        pause()
        r = state["robot"]
        r.sensor = not r.sensor
        if not r.sensor:
            r.readings = []
            r.halt("Sensor failure: motion stopped.")
        else:
            r.scan()
            r.status = "Sensor restored. Reset safety latch."
        refresh()

    def obstacle(*_):
        state["robot"].toggle_obstacle()
        refresh()

    def reset(*_):
        pause()
        state["robot"] = _CodaVision()
        refresh()

    def button(label, callback, color=None):
        b = Button(text=label, size_hint_y=None, height=dp(48))
        if color:
            b.background_color = color
        b.bind(on_release=callback)
        content.add_widget(b)

    button("Start exploration", start, (.3,.8,.5,1))
    button("Single step", step)
    button("Pause", pause_button)
    button("EMERGENCY STOP (virtual)", stop, (1,.25,.25,1))
    button("Toggle sensor fault", fault)
    button("Reset safety latch", reset_stop)
    button("Add / remove obstacle", obstacle)
    button("Reset room", reset)
    content.add_widget(_wrapped_label(
        "CODA builds a map from four simulated rays, each reaching up to three cells. "
        "It searches only observed clear cells, remembers synthetic object detections and "
        "reserves energy for the return journey. Try adding an obstacle or failing a sensor. "
        "This is a teaching model, not real computer vision, SLAM or a hardware safety controller.",
        "14sp", body))
    map_view.bind(pos=draw, size=draw)
    screen.bind(on_leave=pause)
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    def leave(b):
        pause()
        go_back(b)
    back.bind(on_release=leave)
    panel.add_widget(back)
    screen.add_widget(panel)
    refresh()
    return screen



class _CodaManipulator:
    """Synthetic rail-mounted mobile manipulator with planar inverse kinematics."""
    upper, fore = 30.0, 25.0
    home = (18.0, 24.0)
    pick = (38.0, 4.0)
    drop = (34.0, 8.0)
    stations = {"Red A": 1, "Blue B": 3, "Red C": 4}
    colors = {"Red A": "Red", "Blue B": "Blue", "Red C": "Red"}
    bins = {"Red": 0, "Blue": 2}
    # Fictional calibrated force windows, in simulation units only.
    force_limits = {"Red A": (3, 7), "Blue B": (2, 5), "Red C": (4, 8)}

    def __init__(self):
        self.base = 0
        self.hand = self.home
        self.pending = dict(self.stations)
        self.sorted = {"Red": [], "Blue": []}
        self.target = None
        self.payload = None
        self.phase = "scan"
        self.camera = True
        self.obstruction = False
        self.stopped = False
        self.auto_force = True
        self.force = 4.0
        self.actual_force = 0.0
        self.ticks = 0
        self.status = "Ready to scan the component stations."

    @classmethod
    def ik(cls, point):
        from math import acos, atan2, cos, sin, degrees
        x, y = point
        c = (x*x + y*y - cls.upper**2 - cls.fore**2)/(2*cls.upper*cls.fore)
        if not -1-1e-9 <= c <= 1+1e-9:
            return None
        elbow = acos(max(-1, min(1, c)))
        shoulder = atan2(y,x)-atan2(cls.fore*sin(elbow),cls.upper+cls.fore*cos(elbow))
        joint = (cls.upper*cos(shoulder), cls.upper*sin(shoulder))
        end = (joint[0]+cls.fore*cos(shoulder+elbow),
               joint[1]+cls.fore*sin(shoulder+elbow))
        return degrees(shoulder), degrees(elbow), joint, end

    def halt(self, message):
        self.stopped = True
        self.status = message

    def reset_stop(self):
        if not self.camera or self.obstruction:
            self.status = "Reset blocked: restore camera and clear obstruction."
            return
        self.stopped = False
        self.status = "Safety latch reset. Start or Step to resume."

    def _travel(self, destination):
        if self.hand != self.home:
            self.halt("STOPPED: retract arm before moving the base.")
            return False
        if self.base != destination:
            self.base += 1 if destination > self.base else -1
        return self.base == destination

    def _reach(self, destination):
        from math import hypot
        dx, dy = destination[0]-self.hand[0], destination[1]-self.hand[1]
        distance = hypot(dx, dy)
        point = destination if distance <= 5 else (
            self.hand[0]+5*dx/distance, self.hand[1]+5*dy/distance)
        if self.ik(point) is None:
            self.halt("STOPPED: target beyond arm reach.")
            return False
        self.hand = point
        return self.hand == destination

    def tick(self):
        if self.stopped or not self.camera or self.obstruction:
            self.halt("STOPPED: safety latch, sensor fault or obstruction.")
            return False
        if self.phase == "complete":
            return False
        self.ticks += 1
        if self.phase == "scan":
            if not self.pending:
                self.phase = "complete"
                self.status = "MISSION COMPLETE: all parts sorted and arm stowed."
                return False
            self.target = min(self.pending, key=lambda name: (abs(self.pending[name]-self.base), name))
            self.phase = "approach"
            self.status = "Camera identified " + self.target
        elif self.phase == "approach":
            self.status = "Moving base to " + self.target
            if self._travel(self.pending[self.target]):
                self.phase = "extend"
        elif self.phase == "extend":
            self.status = "Solving joint angles and extending arm"
            if self._reach(self.pick):
                self.phase = "grip"
        elif self.phase == "grip":
            low, high = self.force_limits[self.target]
            self.actual_force = (low+high)/2 if self.auto_force else self.force
            if self.actual_force < low:
                self.halt("Grip rejected: simulated slip. Increase force or enable Auto.")
                return False
            if self.actual_force > high:
                self.halt("Grip rejected: simulated pressure limit. Reduce force or enable Auto.")
                return False
            self.payload = self.target
            del self.pending[self.target]
            self.phase = "retract"
            self.status = "Grip verified: " + self.payload
        elif self.phase == "retract":
            self.status = "Retracting arm before base movement"
            if self._reach(self.home):
                self.phase = "transport"
        elif self.phase == "transport":
            color = self.colors[self.payload]
            self.status = "Transporting to " + color + " bin"
            if self._travel(self.bins[color]):
                self.phase = "place"
        elif self.phase == "place":
            self.status = "Extending arm over matching bin"
            if self._reach(self.drop):
                self.phase = "release"
        elif self.phase == "release":
            color = self.colors[self.payload]
            if self.base != self.bins[color] or self.hand != self.drop:
                self.halt("STOPPED: placement not verified.")
                return False
            self.sorted[color].append(self.payload)
            self.status = "Placed " + self.payload + " in " + color + " bin"
            self.payload = None
            self.actual_force = 0.0
            self.phase = "stow"
        elif self.phase == "stow":
            self.status = "Stowing arm"
            if self._reach(self.home):
                self.target = None
                self.phase = "scan"
        return not self.stopped


def _make_coda_manipulator_screen(go_back):
    from kivy.clock import Clock
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="coda_mobile_manipulator")
    accent = (0, .875, 1, 1)
    body = (.89, .92, .96, 1)
    red, blue = (.96,.29,.36,1), (.26,.55,1,1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("CODA Mobile Manipulator", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Vision-guided pick and place | Offline simulation", "13sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    state = {"robot": _CodaManipulator(), "event": None}

    rail = Widget(size_hint_y=None, height=dp(100))
    arm = Widget(size_hint_y=None, height=dp(205))
    content.add_widget(rail)
    content.add_widget(_wrapped_label("Rail: cyan = mobile base; coloured parts and outlined sorting bins.", "13sp", body))
    content.add_widget(arm)
    status = _wrapped_label("", "16sp", accent, bold=True)
    content.add_widget(status)
    telemetry = _wrapped_label("", "15sp", body)
    content.add_widget(telemetry)

    mode = Spinner(text="Automatic grip", values=("Automatic grip", "Manual grip"),
                   size_hint_y=None, height=dp(44))
    content.add_widget(mode)
    force_label = _wrapped_label("", "15sp", body)
    force = Slider(min=0, max=10, value=4, step=.5, size_hint_y=None, height=dp(42))
    content.add_widget(force_label)
    content.add_widget(force)

    def draw(*_):
        r = state["robot"]
        unit = max(1, rail.width/5)
        def center(i):
            return rail.x+(i+.5)*unit
        rail.canvas.clear()
        with rail.canvas:
            y = rail.y+rail.height*.34
            Color(.32,.42,.53,1)
            Line(points=[center(0),y,center(4),y],width=2)
            for i in range(5):
                Color(.35,.46,.56,1)
                Line(points=[center(i),y-5,center(i),y+5],width=1)
            for color, i in r.bins.items():
                Color(*(red if color=="Red" else blue))
                Line(rectangle=(center(i)-unit*.31,y+dp(12),unit*.62,dp(26)),width=2)
                for k in range(len(r.sorted[color])):
                    Ellipse(pos=(center(i)-unit*.22+k*unit*.22,y+dp(18)),
                            size=(unit*.18,unit*.18))
            for name, i in r.pending.items():
                Color(*(red if r.colors[name]=="Red" else blue))
                Ellipse(pos=(center(i)-unit*.14,y+dp(14)),size=(unit*.28,unit*.28))
            Color(*(red if r.stopped else accent))
            Rectangle(pos=(center(r.base)-unit*.31,y-dp(18)),size=(unit*.62,dp(16)))

        scale = max(.1,min(arm.width/75,arm.height/80))
        ox,oy = arm.x+arm.width*.23,arm.y+arm.height*.44
        def point(p):
            return ox+p[0]*scale,oy+p[1]*scale
        arm.canvas.clear()
        with arm.canvas:
            Color(.30,.41,.52,1)
            Line(points=[arm.x,oy,arm.right,oy],width=1)
            Line(points=[ox,arm.y,ox,arm.top],width=1)
            # Target markers and current two-link arm.
            for p,color in ((r.pick,(.95,.75,.25,1)),(r.drop,(.38,.85,.52,1))):
                x,y = point(p)
                Color(*color)
                Line(circle=(x,y,dp(5)),width=1.3)
            solution = r.ik(r.hand)
            if solution:
                _,_,joint,end = solution
                jx,jy = point(joint)
                ex,ey = point(end)
                Color(*(red if r.stopped else accent))
                Line(points=[ox,oy,jx,jy,ex,ey],width=4)
                for x,y in ((ox,oy),(jx,jy)):
                    Ellipse(pos=(x-dp(6),y-dp(6)),size=(dp(12),dp(12)))
                Color(1,.83,.30,1)
                Line(points=[ex-dp(5),ey+dp(5),ex-dp(5),ey-dp(5),
                             ex+dp(5),ey-dp(5),ex+dp(5),ey+dp(5)],width=2)
                if r.payload:
                    Color(*(red if r.colors[r.payload]=="Red" else blue))
                    Ellipse(pos=(ex-dp(5),ey-dp(7)),size=(dp(10),dp(10)))

    def refresh(*_):
        r = state["robot"]
        status.text = r.status
        solution = r.ik(r.hand)
        angles = f"{solution[0]:.1f} / {solution[1]:.1f} degrees" if solution else "Unavailable"
        telemetry.text = (f"Station: {r.base}  |  Cycle: {r.phase}\n"
                          f"Camera: {'ONLINE' if r.camera else 'FAULT'}  |  Safety: {'STOPPED' if r.stopped else 'READY'}\n"
                          f"Target: {r.target or 'None'}  |  Held: {r.payload or 'None'}\n"
                          f"Shoulder / elbow: {angles}\n"
                          f"Grip: {r.actual_force:.1f} simulated units\n"
                          f"Sorted: {sum(map(len,r.sorted.values()))}/3  |  Red: {len(r.sorted['Red'])}  Blue: {len(r.sorted['Blue'])}")
        force_label.text = f"Manual grip setting: {force.value:.1f} simulated units"
        draw()

    def controls(*_):
        r = state["robot"]
        r.auto_force = mode.text == "Automatic grip"
        r.force = force.value
        refresh()

    mode.bind(text=controls)
    force.bind(value=controls)

    def pause(*_):
        if state["event"] is not None:
            state["event"].cancel()
            state["event"] = None

    def step(dt=0):
        if not state["robot"].tick():
            pause()
        refresh()

    def single(*_):
        pause()
        step()

    def start(*_):
        r = state["robot"]
        if r.stopped or not r.camera or r.obstruction:
            r.status = "Clear fault and reset safety latch first."
        elif r.phase == "complete":
            r.status = "Mission complete. Reset cell to repeat."
        elif state["event"] is None:
            state["event"] = Clock.schedule_interval(step,.18)
        refresh()

    def pause_button(*_):
        pause()
        state["robot"].status = "Paused. Start or Single Step to resume."
        refresh()

    def stop(*_):
        pause()
        state["robot"].halt("EMERGENCY STOP latched.")
        refresh()

    def fault(*_):
        pause()
        r = state["robot"]
        r.camera = not r.camera
        if not r.camera:
            r.halt("Camera fault: movement stopped.")
        else:
            r.status = "Camera restored. Reset safety latch."
        refresh()

    def obstruction(*_):
        pause()
        r = state["robot"]
        r.obstruction = not r.obstruction
        if r.obstruction:
            r.halt("Obstruction detected: movement stopped.")
        else:
            r.status = "Obstruction clear. Reset safety latch."
        refresh()

    def reset_stop(*_):
        pause()
        state["robot"].reset_stop()
        refresh()

    def reset(*_):
        pause()
        state["robot"] = _CodaManipulator()
        controls()

    def button(label, callback, color=None):
        b = Button(text=label,size_hint_y=None,height=dp(48))
        if color:
            b.background_color = color
        b.bind(on_release=callback)
        content.add_widget(b)

    button("Start sorting mission",start,(.3,.8,.5,1))
    button("Single step",single)
    button("Pause",pause_button)
    button("EMERGENCY STOP (virtual)",stop,(1,.25,.25,1))
    button("Toggle camera fault",fault)
    button("Toggle obstruction",obstruction)
    button("Reset safety latch",reset_stop)
    button("Reset sorting cell",reset)
    content.add_widget(_wrapped_label(
        "Inverse kinematics calculates two joint angles from a desired hand position. "
        "The base may travel only when the arm is retracted. Try Manual grip at 0 or 10 "
        "to see how the virtual grip check prevents collection; then select Automatic grip "
        "and reset the safety latch. Camera recognition, pressure limits and collision inputs "
        "are synthetic. This planar training model is not a physical robot controller.",
        "14sp",body))
    rail.bind(pos=draw,size=draw)
    arm.bind(pos=draw,size=draw)
    screen.bind(on_leave=pause)
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back",size_hint_y=None,height=dp(48))
    def leave(b):
        pause()
        go_back(b)
    back.bind(on_release=leave)
    panel.add_widget(back)
    screen.add_widget(panel)
    refresh()
    return screen



class _CodaWalker:
    """Quasi-static teaching gait: synthetic sensors, no hardware commands."""
    dt = .10
    thigh = .46
    shin = .46
    foot_half = .11
    step_length = .24
    goal_steps = 16

    def __init__(self):
        self.terrain = "Uneven"
        self.assist = True
        self.sensor = True
        self.stopped = False
        self.fallen = False
        self.complete = False
        self.roll = 0.0
        self.gyro = 0.0
        self.accel = 0.0
        self.velocity = 0.0
        self.steps = 0
        self.left = -.12
        self.right = .12
        self.swing = "left"
        self.phase = "shift"
        self.frame = 0
        self.hip_x = 0.0
        self.hip_y = self.height(0)+.81
        self.foot_z = 0.0
        self.origin = self.left
        self.target = self.right + self.step_length
        self.shift_from = self.hip_x
        self.shift_height = self.hip_y
        self.status = "Ready: transfer weight before lifting a foot."

    def height(self, x):
        from math import sin
        if self.terrain == "Flat":
            return 0.0
        # Gentle synthetic undulations; no discontinuous obstacles.
        return .045*sin(4*x)+.025*sin(9*x)

    @property
    def stance_x(self):
        return self.right if self.swing == "left" else self.left

    @property
    def foot_positions(self):
        return ((self.left,self.height(self.left)+(self.foot_z if self.swing=="left" else 0)),
                (self.right,self.height(self.right)+(self.foot_z if self.swing=="right" else 0)))

    @property
    def support(self):
        if self.phase == "swing":
            return self.stance_x-self.foot_half,self.stance_x+self.foot_half
        return min(self.left,self.right)-self.foot_half,max(self.left,self.right)+self.foot_half

    @property
    def com(self):
        # Projection of a simplified body COM; roll is represented in this 2D plane.
        from math import sin, radians
        return self.hip_x+.52*sin(radians(self.roll))

    @property
    def margin(self):
        a,b = self.support
        return min(self.com-a,b-self.com)

    def leg(self, foot):
        """Two-link knee position from hip and ankle (circle intersection)."""
        from math import hypot, sqrt, atan2, degrees
        dx,dy = foot[0]-self.hip_x,foot[1]-self.hip_y
        d = hypot(dx,dy)
        if not abs(self.thigh-self.shin)<d<=self.thigh+self.shin+1e-8:
            return None
        along = (self.thigh**2-self.shin**2+d*d)/(2*d)
        bend = sqrt(max(0,self.thigh**2-along**2))
        ux,uy = dx/d,dy/d
        knee = (self.hip_x+along*ux-bend*uy,self.hip_y+along*uy+bend*ux)
        a = atan2(knee[0]-self.hip_x,self.hip_y-knee[1])
        b = atan2(foot[0]-knee[0],knee[1]-foot[1])
        # Ankle angle relative to a horizontal foot; not a motor command.
        return knee,degrees(a),degrees(b-a),-degrees(b)

    def halt(self, reason, fallen=False):
        self.stopped = True
        self.fallen = self.fallen or fallen
        self.status = reason

    def push(self, direction=1):
        if self.stopped or self.complete:
            return
        self.roll += 8.0*direction
        self.status = "Synthetic disturbance applied."

    def recover(self):
        if not self.sensor:
            self.status = "Restore IMU before recovery."
            return False
        if self.fallen:
            # Virtual recovery: restage both feet, no physical stand-up algorithm.
            center = (self.left+self.right)/2
            self.left,self.right = center-.12,center+.12
            self.hip_x = center
            self.hip_y = max(self.height(self.left),self.height(self.right))+.78
            self.swing = "left"
            self.phase = "shift"
            self.frame = 0
            self.foot_z = 0.0
            self.origin = self.left
            self.target = self.right+self.step_length
            self.shift_from = self.hip_x
            self.shift_height = self.hip_y
        self.roll = self.gyro = self.accel = self.velocity = 0.0
        self.stopped = self.fallen = False
        self.status = "Stable virtual stance restored. Start or Step to resume."
        return True

    def tick(self):
        from math import sin, pi
        if self.stopped or not self.sensor:
            self.halt("STOPPED: safety latch or IMU fault.")
            return False
        if self.complete:
            return False
        previous_x, previous_roll = self.hip_x, self.roll
        if self.assist:
            self.roll *= .55
        else:
            # A deterministic residual lean, especially on uneven ground.
            self.roll += .45 if self.terrain=="Uneven" else .12
        self.gyro = (self.roll-previous_roll)/self.dt
        if abs(self.roll)>18 or self.margin<-.025:
            self.halt("FALL DETECTED: COM outside support. Recover to continue.",True)
            return False
        self.frame += 1
        if self.phase == "shift":
            t = self.frame/6
            smooth = t*t*(3-2*t)
            self.hip_x = self.shift_from+(self.stance_x-self.shift_from)*smooth
            height = self.height(self.stance_x)+.79
            self.hip_y = self.shift_height+(height-self.shift_height)*smooth
            self.status = "Double support: shifting weight."
            if self.frame == 6:
                self.frame = 0
                self.phase = "swing"
                self.origin = self.left if self.swing=="left" else self.right
                self.target = self.stance_x+self.step_length
        else:
            t = self.frame/8
            smooth = t*t*(3-2*t)
            x = self.origin+(self.target-self.origin)*smooth
            self.foot_z = .13*sin(pi*t)
            if self.swing=="left":
                self.left = x
            else:
                self.right = x
            self.status = "Single support: swinging " + self.swing + " leg."
            if self.frame==8:
                self.foot_z = 0.0
                self.steps += 1
                self.swing = "right" if self.swing=="left" else "left"
                self.phase = "shift"
                self.frame = 0
                self.shift_from = self.hip_x
                self.shift_height = self.hip_y
                if self.steps>=self.goal_steps:
                    self.complete = True
                    self.status = "COURSE COMPLETE: 16 alternating steps."
        velocity = (self.hip_x-previous_x)/self.dt
        self.accel = (velocity-self.velocity)/self.dt
        self.velocity = velocity
        if self.margin<-.025 or any(self.leg(foot) is None for foot in self.foot_positions):
            self.halt("FALL DETECTED: unstable or unreachable stance.",True)
            return False
        return not self.complete


def _make_coda_walking_screen(go_back):
    from kivy.clock import Clock
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget
    from math import sin, cos, radians

    screen = Screen(name="coda_humanoid_walking")
    accent = (0,.875,1,1)
    body = (.89,.92,.96,1)
    blue = (.27,.53,1,1)
    gold = (1,.76,.25,1)
    panel = BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("CODA Humanoid Walking Lab","22sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Two-link legs, balance and virtual IMU | Offline simulation","13sp",body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical",spacing=dp(8),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    state = {"robot":_CodaWalker(),"event":None}
    scene = Widget(size_hint_y=None,height=dp(280))
    content.add_widget(scene)
    content.add_widget(_wrapped_label("Cyan: left leg  |  Blue: right leg  |  Gold: COM projection  |  Green: support interval","13sp",body))
    status = _wrapped_label("","16sp",accent,bold=True)
    content.add_widget(status)
    telemetry = _wrapped_label("","15sp",body)
    content.add_widget(telemetry)
    progress = ProgressBar(max=16,size_hint_y=None,height=dp(14))
    content.add_widget(progress)
    terrain = Spinner(text="Uneven",values=("Flat","Uneven"),size_hint_y=None,height=dp(44))
    content.add_widget(terrain)
    assistance = Spinner(text="Balance assist ON",values=("Balance assist ON","Balance assist OFF"),
                         size_hint_y=None,height=dp(44))
    content.add_widget(assistance)

    def draw(*_):
        r = state["robot"]
        scale = max(.1,min(scene.height/2.05,scene.width/1.9))
        cx = scene.center_x
        cy = scene.y+scene.height*.20
        def point(p):
            return cx+(p[0]-r.hip_x)*scale,cy+p[1]*scale
        def joint(p,color,radius=4):
            x,y=point(p)
            Color(*color)
            Ellipse(pos=(x-dp(radius),y-dp(radius)),size=(dp(2*radius),dp(2*radius)))
        def line(ps,color,width=3):
            coords=[]
            for p in ps:
                coords.extend(point(p))
            Color(*color)
            Line(points=coords,width=width)
        scene.canvas.clear()
        with scene.canvas:
            Color(.06,.11,.18,1)
            Rectangle(pos=scene.pos,size=scene.size)
            left=r.hip_x-scene.width/(2*scale)
            right=r.hip_x+scene.width/(2*scale)
            ground=[(left+(right-left)*i/80,r.height(left+(right-left)*i/80)) for i in range(81)]
            line(ground,(.39,.52,.61,1),2)
            a,b=r.support
            line([(a,-.10),(b,-.10)],(.30,.85,.46,1) if r.margin>=0 else (1,.25,.25,1),5)
            hip=(r.hip_x,r.hip_y)
            for foot,color in reversed(list(zip(r.foot_positions,(accent,blue)))):
                leg=r.leg(foot)
                if leg:
                    knee=leg[0]
                    line([hip,knee,foot],color,5)
                    joint(knee,body,4)
                else:
                    line([hip,foot],color,3)
                line([(foot[0]-.08,foot[1]),(foot[0]+.13,foot[1])],color,4)
                joint(foot,color,3)
            tilt=radians(r.roll if not r.fallen else (48 if r.roll>=0 else -48))
            shoulder=(hip[0]+.44*sin(tilt),hip[1]+.44*cos(tilt))
            head=(shoulder[0]+.16*sin(tilt),shoulder[1]+.16*cos(tilt))
            trunk=(1,.28,.28,1) if r.fallen else body
            line([hip,shoulder],trunk,6)
            joint(hip,body,5)
            joint(shoulder,body,4)
            joint(head,trunk,12)
            # Counter-swing arms, schematic only.
            swing=.13*sin(r.frame/8*3.14159)*(1 if r.swing=="left" else -1)
            for sign,color in ((-1,blue),(1,accent)):
                elbow=(shoulder[0]+sign*swing,shoulder[1]-.20)
                hand=(elbow[0]-sign*.07,elbow[1]-.19)
                line([shoulder,elbow,hand],color,3)
            com=(r.com,r.hip_y+.25)
            joint(com,gold,5)
            line([com,(r.com,-.10)],gold,1.3)
            joint((r.com,-.10),gold,4)

    def refresh(*_):
        r=state["robot"]
        status.text=r.status
        progress.value=r.steps
        angles=[]
        for name,foot in zip(("Left","Right"),r.foot_positions):
            leg=r.leg(foot)
            angles.append(f"{name} H/K/A: {leg[1]:+.0f} / {leg[2]:+.0f} / {leg[3]:+.0f} deg" if leg else name+": unreachable")
        imu=(f"Lean: {r.roll:+.1f} deg | gyro: {r.gyro:+.1f} deg/s\n"
             f"Horizontal accel: {r.accel:+.2f} m/s2" if r.sensor else "IMU FAULT")
        telemetry.text=(f"Steps: {r.steps}/16  |  Approx. distance: {r.steps*r.step_length:.2f} m\n"
                        f"Support: {'one foot' if r.phase=='swing' else 'two feet'}  |  Margin: {r.margin*100:+.1f} cm\n"
                        +imu+"\n"+"\n".join(angles)+"\n"
                        +f"Safety: {'FALL' if r.fallen else 'STOPPED' if r.stopped else 'READY'}")
        draw()

    def pause(*_):
        if state["event"] is not None:
            state["event"].cancel()
            state["event"]=None

    def reset(*_):
        pause()
        r=_CodaWalker()
        r.terrain=terrain.text
        r.hip_y=max(r.height(r.left),r.height(r.right))+.78
        r.shift_height=r.hip_y
        r.assist=assistance.text=="Balance assist ON"
        state["robot"]=r
        refresh()

    def assist(*_):
        state["robot"].assist=assistance.text=="Balance assist ON"
        refresh()

    terrain.bind(text=reset)
    assistance.bind(text=assist)

    def tick(*_):
        if not state["robot"].tick():
            pause()
        refresh()

    def single(*_):
        pause()
        tick()

    def start(*_):
        r=state["robot"]
        if r.stopped or not r.sensor:
            r.status="Restore IMU and recover before starting."
        elif r.complete:
            r.status="Course complete. Reset to walk again."
        elif state["event"] is None:
            state["event"]=Clock.schedule_interval(tick,r.dt)
        refresh()

    def pause_button(*_):
        pause()
        state["robot"].status="Paused. Start or Step to continue."
        refresh()

    def push(*_):
        state["robot"].push()
        refresh()

    def stop(*_):
        pause()
        state["robot"].halt("EMERGENCY STOP latched.")
        refresh()

    def fault(*_):
        pause()
        r=state["robot"]
        r.sensor=not r.sensor
        if not r.sensor:
            r.halt("Virtual IMU fault: movement stopped.")
        else:
            r.status="IMU restored. Recover to continue."
        refresh()

    def recover(*_):
        pause()
        state["robot"].recover()
        refresh()

    def button(label,callback,color=None):
        b=Button(text=label,size_hint_y=None,height=dp(48))
        if color:
            b.background_color=color
        b.bind(on_release=callback)
        content.add_widget(b)

    button("Start walking",start,(.3,.8,.5,1))
    button("Single step frame",single)
    button("Pause",pause_button)
    button("Apply virtual push",push)
    button("EMERGENCY STOP (virtual)",stop,(1,.25,.25,1))
    button("Toggle IMU fault",fault)
    button("Recover stable stance",recover)
    button("Reset walking course",reset)
    content.add_widget(_wrapped_label(
        "Try Flat or Uneven, then turn balance assist off and apply a virtual push. "
        "CODA shifts its weight before each foot lifts. The gold marker is a simplified center-of-mass projection. "
        "Hip, knee and ankle angles come from planar geometry; simulated IMU readings come from lean and hip motion. "
        "Recovery restages the virtual feet rather than simulating a real stand-up motion. "
        "This is a quasi-static educational model, not full 3D dynamics or a real biped controller.",
        "14sp",body))
    scene.bind(pos=draw,size=draw)
    screen.bind(on_leave=pause)
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    def leave(b):
        pause()
        go_back(b)
    back.bind(on_release=leave)
    panel.add_widget(back)
    screen.add_widget(panel)
    refresh()
    return screen



def _propulsion_kinematics(exhaust_fraction, mass_ratio, distance_ly, brake):
    """Ideal relativistic rocket exercise, independent of any specific engine."""
    from math import log, tanh, sqrt
    if not (0 < exhaust_fraction <= 1 and mass_ratio > 1 and distance_ly > 0):
        raise ValueError("Use a positive sublight exhaust fraction, ratio > 1 and distance > 0")
    # Split the total log mass ratio equally between accelerating and braking.
    rapidity = exhaust_fraction * log(mass_ratio) / (2 if brake else 1)
    beta = tanh(rapidity)
    gamma = 1 / sqrt(1-beta*beta)
    earth_years = distance_ly / beta
    return beta, gamma, earth_years, earth_years/gamma


def _make_antimatter_propulsion_screen(go_back):
    from kivy.graphics import Color, Rectangle, Ellipse, Line, Triangle
    from kivy.uix.widget import Widget

    screen = Screen(name="antimatter_propulsion_lab")
    accent=(0,.875,1,1)
    body=(.89,.92,.96,1)
    gold=(1,.77,.29,1)
    panel=BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("Antimatter Propulsion Concepts","22sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Theoretical spaceflight | Offline educational model","13sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(label):
        content.add_widget(_wrapped_label(label,"18sp",accent,bold=True))
    def paragraph(label):
        content.add_widget(_wrapped_label(label,"15sp",body))

    heading("Could antimatter power a spacecraft?")
    paragraph("Matter and antimatter can annihilate into other particles, including high-energy radiation. "
              "Mass-energy is conserved. A spacecraft must also exchange momentum with its exhaust to accelerate. "
              "Converting released energy into useful, directed propulsion is an unsolved engineering challenge.")
    paragraph("Antimatter is not a source of free energy. Producing it, containing it, handling radiation, "
              "and rejecting waste heat are major barriers. No working antimatter spacecraft is demonstrated here.")

    heading("Ideal relativistic flight experiment")
    paragraph("Compare hypothetical rocket performance without modelling an antimatter engine, "
              "fuel inventory or reactor. The exhaust speed below is an assumed effective speed, not an experimental result.")
    destinations={"1 AU (orbital scale)":1/63241.077,
                  "5 AU (outer solar system scale)":5/63241.077,
                  "Proxima Centauri (~4.24 ly)":4.24,
                  "10 light-years":10.0}
    destination=Spinner(text="Proxima Centauri (~4.24 ly)",values=tuple(destinations),
                        size_hint_y=None,height=dp(48))
    content.add_widget(destination)
    mode=Spinner(text="Accelerate and brake",values=("Accelerate and brake","Flyby without braking"),
                 size_hint_y=None,height=dp(48))
    content.add_widget(mode)
    speed_label=_wrapped_label("","15sp",body)
    content.add_widget(speed_label)
    exhaust=Slider(min=.01,max=.5,value=.2,step=.01,size_hint_y=None,height=dp(44))
    content.add_widget(exhaust)
    ratio_label=_wrapped_label("","15sp",body)
    content.add_widget(ratio_label)
    ratio=Slider(min=1.1,max=10,value=3,step=.1,size_hint_y=None,height=dp(44))
    content.add_widget(ratio)
    result=_wrapped_label("","16sp",accent,bold=True)
    content.add_widget(result)
    scene=Widget(size_hint_y=None,height=dp(145))
    content.add_widget(scene)
    legend=_wrapped_label("Cyan: spacecraft Earth-frame coast speed | Gold: speed of light limit","13sp",body)
    content.add_widget(legend)
    clock_label=_wrapped_label("","15sp",body)
    content.add_widget(clock_label)

    def format_years(years):
        hours=years*365.25*24
        if hours<2:
            return f"{hours*60:.1f} min"
        if hours<48:
            return f"{hours:.2f} hours"
        if years<1:
            return f"{years*365.25:.2f} days"
        return f"{years:.3f} years"

    def draw(beta):
        x,y=scene.x,scene.y
        w,h=scene.width,scene.height
        margin=dp(16)
        track=max(1,w-2*margin)
        scene.canvas.clear()
        with scene.canvas:
            Color(.07,.13,.21,1)
            Rectangle(pos=scene.pos,size=scene.size)
            Color(.24,.35,.44,1)
            Rectangle(pos=(x+margin,y+h*.28),size=(track,dp(12)))
            Color(*accent)
            Rectangle(pos=(x+margin,y+h*.28),size=(track*beta,dp(12)))
            Color(*gold)
            Line(points=[x+margin+track,y+h*.20,x+margin+track,y+h*.49],width=2)
            # Stylised spacecraft, not a propulsion system diagram.
            sx=x+margin+track*beta
            sx=max(x+dp(28),min(x+w-dp(28),sx))
            sy=y+h*.67
            Color(.72,.84,.95,1)
            Triangle(points=[sx+dp(23),sy,sx-dp(14),sy+dp(10),sx-dp(14),sy-dp(10)])
            Color(*accent)
            Ellipse(pos=(sx-dp(5),sy-dp(4)),size=(dp(8),dp(8)))
            Color(.25,.44,.59,1)
            Line(points=[x+margin,y+h*.53,sx-dp(14),sy],width=1)

    def update(*_):
        dist=destinations[destination.text]
        brake=mode.text=="Accelerate and brake"
        beta,gamma,earth,ship=_propulsion_kinematics(exhaust.value,ratio.value,dist,brake)
        speed_label.text=f"Assumed effective exhaust speed: {exhaust.value*100:.0f}% of c"
        ratio_label.text=f"Ideal initial / final total rest mass ratio: {ratio.value:.1f} : 1"
        result.text=(f"Coast speed: {beta*100:.2f}% of light speed\n"
                     f"Earth-frame speed: {beta*299792.458:,.0f} km/s\n"
                     +("Arrival: ideal braking to rest" if brake else "Arrival: high-speed flyby (does not stop)"))
        clock_label.text=(f"Ideal coast duration, Earth frame: {format_years(earth)}\n"
                          f"Elapsed time on spacecraft during coast: {format_years(ship)}\n"
                          f"Light travel time: {format_years(dist)}\n"
                          f"Time dilation factor: {gamma:.4f}")
        draw(beta)

    for widget,prop in ((destination,"text"),(mode,"text"),(exhaust,"value"),(ratio,"value")):
        widget.bind(**{prop:update})
    scene.bind(pos=update,size=update)
    heading("How the calculation works")
    paragraph("The ideal relativistic rocket equation gives v/c = tanh((u/c) ln(R)), "
              "where u is effective exhaust speed and R is total initial mass divided by final mass. "
              "For a symmetric acceleration and braking exercise, the logarithmic mass budget is split equally. "
              "Cruise time uses special relativity. Burns are treated as instantaneous to illustrate the mathematics; "
              "no thrust, power, fuel quantity, acceleration duration, shielding, gravity or actual orbital trajectory is modelled.")
    heading("Engineering reality")
    paragraph("Concept families: transferring energy to exhaust, directing particle momentum, "
              "or photon-based thrust. These are broad theoretical ideas, not construction instructions. "
              "Real performance depends on whether momentum can be directed efficiently and whether "
              "radiation, thermal loads, containment and energy costs can be managed. The slider settings "
              "are purely hypothetical; none establishes a feasible antimatter propulsion system.")
    heading("Learning references")
    paragraph("CERN – Antimatter: https://home.cern/science/physics/antimatter/\n"
              "NASA – Astrorelativity, relativistic rocket equations: "
              "https://ntrs.nasa.gov/citations/19640002246")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    update()
    return screen



def _ftl_expansion(distance_bly, hubble=70.0):
    """Present-epoch recession rate for an assumed proper distance."""
    if distance_bly < 0 or hubble <= 0:
        raise ValueError("Invalid distance or expansion rate")
    c = 299792.458
    mpc = distance_bly*1000/3.261563777
    return hubble*mpc/c, c/hubble*3.261563777/1000


def _ftl_medium(n, beta):
    """Phase speed in an ideal nondispersive transparent medium."""
    from math import acos, degrees
    if n < 1 or not 0 <= beta < 1:
        raise ValueError("Invalid refractive index or sublight particle speed")
    threshold=1/n
    angle=degrees(acos(1/(n*beta))) if beta>threshold else None
    return threshold,angle


def _ftl_shortcut(distance, beta, fraction):
    """Fictional route-length exercise, not a spacetime metric."""
    if distance<=0 or not 0<beta<1 or not 0<fraction<=1:
        raise ValueError("Invalid route parameters")
    return distance/beta,distance*fraction/beta,beta/fraction


def _make_ftl_screen(go_back):
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget

    screen=Screen(name="faster_than_light_lab")
    accent=(0,.875,1,1)
    body=(.89,.92,.96,1)
    gold=(1,.77,.29,1)
    panel=BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("Faster-than-Light & Spacetime","22sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Established physics vs speculative travel | Offline","13sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(s):
        content.add_widget(_wrapped_label(s,"18sp",accent,bold=True))
    def paragraph(s):
        content.add_widget(_wrapped_label(s,"15sp",body))
    def slider(lo,hi,value,step):
        label=_wrapped_label("","15sp",body)
        s=Slider(min=lo,max=hi,value=value,step=step,size_hint_y=None,height=dp(44))
        content.add_widget(label)
        content.add_widget(s)
        return label,s
    def result():
        lab=_wrapped_label("","16sp",accent,bold=True)
        content.add_widget(lab)
        return lab
    def graph(height=105):
        v=Widget(size_hint_y=None,height=dp(height))
        content.add_widget(v)
        return v
    def draw_bars(view, values, maxval=1, threshold=None):
        # Values are labelled by adjacent text; rows correspond to that order.
        colors=(accent,gold)
        view.canvas.clear()
        with view.canvas:
            Color(.07,.13,.21,1)
            Rectangle(pos=view.pos,size=view.size)
            left=view.x+dp(12)
            width=max(1,view.width-dp(24))
            row=view.height/(len(values)+1)
            for i,value in enumerate(values):
                y=view.top-row*(i+1)
                Color(.22,.32,.42,1)
                Rectangle(pos=(left,y),size=(width,dp(12)))
                Color(*colors[i%len(colors)])
                Rectangle(pos=(left,y),size=(width*max(0,min(1,value/maxval)),dp(12)))
            if threshold is not None:
                Color(.95,.95,.95,1)
                x=left+width*threshold/maxval
                Line(points=[x,view.y+dp(8),x,view.top-dp(8)],width=1.2)

    paragraph("In a vacuum, light travels at exactly 299,792,458 m/s. "
              "No established experiment allows a massive object or usable message to travel locally faster than c.")

    heading("1. Expansion of space — established")
    paragraph("The distance between faraway galaxies increases as space expands. "
              "At the present epoch, sufficiently distant comoving galaxies can have recession rates above c. "
              "This is not a local speed through space.")
    dlab,distance=slider(0,30,15,.5)
    hlab,hubble=slider(60,80,70,1)
    expansion=result()
    expansion_view=graph(130)
    def update_expansion(*_):
        speed,radius=_ftl_expansion(distance.value,hubble.value)
        dlab.text=f"Present proper distance: {distance.value:.1f} billion light-years"
        hlab.text=f"Assumed Hubble constant: {hubble.value:.0f} km/s/Mpc"
        expansion.text=(f"Recession rate: {speed:.3f} c\n"
                        f"Distance where recession rate = c: {radius:.2f} billion light-years\n"
                        +("Above c due to expanding space" if speed>1 else
                          "At or below c in this model"))
        v=expansion_view
        v.canvas.clear()
        with v.canvas:
            Color(.07,.13,.21,1)
            Rectangle(pos=v.pos,size=v.size)
            left=v.x+dp(16)
            w=max(1,v.width-dp(32))
            y=v.center_y
            Color(.37,.49,.60,1)
            Line(points=[left,y,left+w,y],width=1.3)
            for i in range(7):
                x=left+w*i/6
                Color(.36,.49,.60,1)
                Line(points=[x,y-dp(4),x,y+dp(4)],width=1)
            x=left+w*radius/30
            Color(*gold)
            Line(points=[x,y-dp(22),x,y+dp(22)],width=2)
            Color(*body)
            Ellipse(pos=(left-dp(5),y-dp(5)),size=(dp(10),dp(10)))
            x=left+w*distance.value/30
            Color(*accent)
            Ellipse(pos=(x-dp(7),y-dp(7)),size=(dp(14),dp(14)))
    distance.bind(value=update_expansion)
    hubble.bind(value=update_expansion)
    expansion_view.bind(pos=update_expansion,size=update_expansion)
    paragraph("White: observer | Cyan: selected galaxy | Gold: c-recession distance. "
              "This uses v = H0 × proper distance now; it is not a redshift-to-distance calculator or a full expansion history.")

    heading("2. Cherenkov radiation — established")
    paragraph("In a transparent material, light's phase speed is c/n. "
              "A charged particle can exceed this phase speed while remaining slower than c in a vacuum.")
    nlab,n=slider(1,1.8,1.33,.01)
    plab,particle=slider(.1,.99,.9,.01)
    medium=result()
    medium_view=graph()
    def update_medium(*_):
        threshold,angle=_ftl_medium(n.value,particle.value)
        nlab.text=f"Refractive index: {n.value:.2f} (water is about 1.33)"
        plab.text=f"Charged particle speed: {particle.value*100:.0f}% of vacuum c"
        medium.text=(f"Light phase speed: {threshold*100:.1f}% of c\n"
                     + (f"Cherenkov condition met | emission angle: {angle:.1f} degrees"
                        if angle is not None else "No Cherenkov emission at this speed"))
        draw_bars(medium_view,(particle.value,threshold),1,1)
    n.bind(value=update_medium)
    particle.bind(value=update_medium)
    medium_view.bind(pos=update_medium,size=update_medium)
    paragraph("Top cyan: particle speed. Bottom gold: light phase speed in material. "
              "White edge: vacuum light speed. The angle is measured relative to the particle's direction.")

    heading("3. Quantum entanglement — established")
    paragraph("Entangled particles can give correlated measurements. For an ideal spin singlet, "
              "measurements along the same axis are individually random and opposite when compared. "
              "Neither observer can choose their random result to send a message. Comparing records "
              "requires ordinary communication, limited by c. Entanglement is not a faster-than-light transmitter.")

    heading("4. Spacetime shortcuts — hypothetical")
    paragraph("A traversable wormhole would be a hypothetical shortcut between distant regions. "
              "Warp-drive spacetime geometries are mathematical proposals, not demonstrated engines. "
              "There is no confirmed traversable wormhole or practical warp-drive technology.")
    paragraph("This fictional path-length exercise asks what would happen IF a shorter route existed. "
              "It does not calculate a spacetime geometry, required energy, or whether such a route can exist.")
    rlab,route=slider(1,20,10,.5)
    slab,speed=slider(.1,.9,.5,.05)
    flab,fraction=slider(.05,1,.2,.05)
    shortcut=result()
    path_view=graph()
    def update_shortcut(*_):
        ordinary,short,apparent=_ftl_shortcut(route.value,speed.value,fraction.value)
        rlab.text=f"Ordinary route: {route.value:.1f} light-years"
        slab.text=f"Local ship speed: {speed.value*100:.0f}% of c"
        flab.text=f"Fictional shortcut length: {fraction.value*100:.0f}% of ordinary route"
        shortcut.text=(f"Ordinary travel time: {ordinary:.2f} years\n"
                       f"Fictional shortcut time: {short:.2f} years\n"
                       f"Distance / shortcut time: {apparent:.2f} c (effective only)")
        draw_bars(path_view,(ordinary,short),ordinary)
    route.bind(value=update_shortcut)
    speed.bind(value=update_shortcut)
    fraction.bind(value=update_shortcut)
    path_view.bind(pos=update_shortcut,size=update_shortcut)
    paragraph("Top cyan: ordinary journey time. Bottom gold: invented shortcut time. "
              "Both use sublight local speed, a simplified shared clock and constant velocity; "
              "a real general-relativistic geometry might not behave this way.")

    heading("5. Tachyons — unconfirmed")
    paragraph("Tachyons are hypothetical faster-than-light particles. No confirmed tachyon particle "
              "or usable faster-than-light communication system has been observed.")
    heading("Reference reading")
    paragraph("NASA – Cosmological expansion: https://imagine.gsfc.nasa.gov/ask_astro/cosmology.html\n"
              "CERN – How a detector works (Cherenkov radiation): "
              "https://home.cern/science/experiments/how-detector-works")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    update_expansion()
    update_medium()
    update_shortcut()
    return screen



# New Horizons: self-contained educational simulation, no live telemetry.
_NH_STAGES = (
    ("19 Jan 2006 | Earth departure",
     "An Atlas V launched the probe towards the outer Solar System.", 1.0),
    ("28 Feb 2007 | Jupiter",
     "A gravity assist increased its Sun-relative speed and shortened the journey to Pluto by about three years.", 5.2),
    ("14 Jul 2015 | Pluto and Charon",
     "The probe observed icy mountains, nitrogen ice plains and Pluto's thin atmosphere, and mapped its moons.", 33.0),
    ("1 Jan 2019 | Arrokoth",
     "The spacecraft visited a two-lobed Kuiper Belt object, a clue to how small bodies formed.", 44.0),
    ("Beyond | Kuiper Belt",
     "The probe can study distant objects, dust and the space environment as it travels outward.", 60.0),
)

_NH_INSTRUMENTS = {
    "LORRI": "Long-range visible-light camera for detailed monochrome images.",
    "Ralph": "Visible and infrared observations of surface colour and composition.",
    "Alice": "Ultraviolet spectrometer for studying gases and atmospheres.",
    "REX": "Radio science experiment that probes atmospheric properties and measures radio brightness.",
    "SWAP": "Studies the solar wind and its interaction with planetary atmospheres.",
    "PEPSSI": "Measures populations of energetic particles.",
    "Student Dust Counter": "Measures impacts from interplanetary dust grains.",
}


def _nh_communication(distance_au, kilobytes, bits_per_second):
    """Geometric Earth-to-probe range, decimal KB, fixed rate and ideal link."""
    one_way = distance_au * 149597870.7 / 299792.458 / 3600
    transmission = kilobytes * 8000 / bits_per_second / 3600
    return one_way, 2 * one_way, transmission, 2 * one_way + transmission


def _make_new_horizons_screen(go_back):
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="new_horizons_mission")
    accent, body, gold = (0,.875,1,1), (.89,.92,.96,1), (1,.77,.29,1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("New Horizons", "23sp", accent, bold=True))
    panel.add_widget(_wrapped_label("NASA mission | Offline learning simulation", "13sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(9), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def heading(s):
        content.add_widget(_wrapped_label(s, "18sp", accent, bold=True))

    def paragraph(s):
        label = _wrapped_label(s, "15sp", body)
        content.add_widget(label)
        return label

    def slider(lo, hi, value, step):
        label = paragraph("")
        control = Slider(min=lo, max=hi, value=value, step=step,
                         size_hint_y=None, height=dp(44))
        content.add_widget(control)
        return label, control

    heading("1. Explore the trajectory")
    paragraph("Step through mission milestones. The diagram shows approximate distance from the Sun in AU, not the real 3D flight path or live position. One AU is about 150 million km.")
    stage_index = [0]
    stage_title = _wrapped_label("", "17sp", gold, bold=True)
    content.add_widget(stage_title)
    stage_info = paragraph("")
    diagram = Widget(size_hint_y=None, height=dp(110))
    content.add_widget(diagram)
    bar = ProgressBar(max=len(_NH_STAGES)-1, value=0, size_hint_y=None, height=dp(12))
    content.add_widget(bar)
    buttons = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
    previous = Button(text="Previous")
    following = Button(text="Next stage")
    buttons.add_widget(previous)
    buttons.add_widget(following)
    content.add_widget(buttons)

    def redraw(*_):
        index = stage_index[0]
        title, explanation, radius = _NH_STAGES[index]
        stage_title.text = title
        stage_info.text = explanation + f"\nIllustrative Sun distance: {radius:g} AU"
        bar.value = index
        previous.disabled = index == 0
        following.disabled = index == len(_NH_STAGES)-1
        left, right = diagram.x + dp(15), diagram.right - dp(15)
        width = max(1, right-left)
        y = diagram.center_y
        diagram.canvas.clear()
        with diagram.canvas:
            Color(.06,.12,.20,1)
            Rectangle(pos=diagram.pos, size=diagram.size)
            Color(.36,.48,.58,1)
            Line(points=[left,y,right,y], width=1.3)
            # Approximate heliocentric distances, displayed on a linear scale.
            for tick in (0,10,20,30,40,50,60):
                x = left + width*tick/60
                Line(points=[x,y-dp(5),x,y+dp(5)], width=1)
            Color(*gold)
            Ellipse(pos=(left-dp(7),y-dp(7)), size=(dp(14),dp(14)))
            Color(.5,.64,.77,1)
            for au in (5.2,33,44):
                x = left + width*au/60
                Ellipse(pos=(x-dp(4),y-dp(4)),size=(dp(8),dp(8)))
            x = left + width*radius/60
            Color(*accent)
            Line(points=[left,y-dp(18),x,y-dp(18),x,y-dp(7)],width=2)
            Ellipse(pos=(x-dp(5),y-dp(5)),size=(dp(10),dp(10)))

    def move(delta, *_):
        stage_index[0] = min(len(_NH_STAGES)-1,max(0,stage_index[0]+delta))
        redraw()

    previous.bind(on_release=partial(move,-1))
    following.bind(on_release=partial(move,1))
    diagram.bind(pos=redraw,size=redraw)
    paragraph("Gold = Sun | Grey = encounter distance markers | Cyan = selected milestone. Scale: 0 to 60 AU.")

    heading("2. Science instruments")
    paragraph("Choose an instrument to discover what it measures.")
    instruments = Spinner(text="LORRI", values=tuple(_NH_INSTRUMENTS),
                          size_hint_y=None,height=dp(48))
    content.add_widget(instruments)
    instrument_info = paragraph(_NH_INSTRUMENTS["LORRI"])
    instruments.bind(text=lambda _, value: setattr(instrument_info,"text",_NH_INSTRUMENTS[value]))

    heading("3. Deep-space communication")
    paragraph("Signals travel at light speed. Select the Earth-to-probe distance, photo size and model data rate. These inputs are hypothetical and are not current spacecraft values.")
    dl, distance = slider(1,80,32,.5)
    sl, photo = slider(10,1000,500,10)
    rl, rate = slider(100,2000,1000,100)
    results = _wrapped_label("", "16sp", accent, bold=True)
    content.add_widget(results)
    def update_link(*_):
        dl.text = f"Earth-to-probe distance: {distance.value:g} AU ({distance.value*149.5978707:,.0f} million km)"
        sl.text = f"Photo size: {photo.value:g} KB"
        rl.text = f"Downlink rate: {rate.value:g} bits/second"
        outbound, round_trip, transfer, total = _nh_communication(distance.value,photo.value,rate.value)
        results.text = (f"Command reaches probe: {outbound:.2f} hours\n"
                        f"Earliest immediate acknowledgement: {round_trip:.2f} hours\n"
                        f"Photo transmission duration: {transfer:.2f} hours\n"
                        f"Earliest complete photo: {total:.2f} hours")
    for control in (distance,photo,rate):
        control.bind(value=update_link)
    paragraph("The total assumes the probe can start sending the photo immediately after receiving a command. Real missions must schedule observations, antenna access, data processing, and error correction.")

    heading("4. Spacecraft engineering")
    paragraph("A radioisotope thermoelectric generator converts heat from radioactive decay into electricity. Power was about 250 W at launch and about 200 W at the Pluto encounter. The high-gain antenna sends data to Earth; stored commands and onboard fault protection are vital because controllers cannot respond instantly.")
    heading("5. Quick knowledge check")
    paragraph("Why couldn't mission controllers steer New Horizons in real time during the Pluto flyby?")
    feedback = paragraph("Choose an answer.")
    for answer, correct in (
        ("Signals take hours to travel.", True),
        ("Radio waves cannot travel in space.", False),
        ("Pluto blocks gravity everywhere.", False),
    ):
        b = Button(text=answer, size_hint_y=None,height=dp(48))
        def check(_, choice=correct):
            feedback.text = ("Correct! The spacecraft must execute planned commands autonomously."
                             if choice else "Try again: think about the speed of radio signals.")
        b.bind(on_release=check)
        content.add_widget(b)
    heading("Reference")
    paragraph("NASA New Horizons mission: https://science.nasa.gov/mission/new-horizons/\n"
              "Historical milestones are factual; distances, trajectory and link calculations are simplified teaching models.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    redraw()
    update_link()
    return screen


# Voyager historical milestones and educational engineering models.
_VOYAGER_ROUTES = {
    "Voyager 1": (
        ("5 Sep 1977", "Earth", "Launched on a faster trajectory than its twin.", 1),
        ("5 Mar 1979", "Jupiter", "Studied Jupiter, its moons and active volcanoes on Io.", 5.2),
        ("12 Nov 1980", "Saturn", "Encountered Saturn and Titan; its path then left the plane of the planets.", 9.5),
        ("Dec 2004", "Termination shock", "The solar wind slowed abruptly as it met the outer heliosphere.", 94),
        ("Aug 2012", "Interstellar space", "Crossed the heliopause, the boundary between solar-wind plasma and interstellar plasma.", 122),
    ),
    "Voyager 2": (
        ("20 Aug 1977", "Earth", "Launched before Voyager 1.", 1),
        ("9 Jul 1979", "Jupiter", "Explored the planet, rings and moons.", 5.2),
        ("25 Aug 1981", "Saturn", "A gravity assist sent the spacecraft towards Uranus.", 9.5),
        ("24 Jan 1986", "Uranus", "Studied the planet's rings, moons and unusually tilted magnetic field.", 19.2),
        ("25 Aug 1989", "Neptune", "Observed Neptune's storms and its moon Triton.", 30.1),
        ("Aug 2007", "Termination shock", "Entered the region of slowed solar wind.", 84),
        ("2018", "Interstellar space", "Crossed the heliopause in a different direction from Voyager 1.", 119),
    ),
}


def _voyager_signal_hours(range_au):
    return range_au * 149597870.7 / 299792.458 / 3600


def _voyager_power_margin(supply, essential, optional_loads):
    used = essential + sum(optional_loads)
    return used, supply - used


def _make_voyager_screen(go_back):
    from kivy.graphics import Color, Rectangle, Ellipse, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="voyager_interstellar_lab")
    accent, body, gold = (0,.875,1,1), (.89,.92,.96,1), (1,.77,.29,1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("Voyager 1 & 2", "24sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Interstellar Mission Lab | Offline", "14sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(9), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def label(message, color=body, bold=False, fontsize="15sp"):
        widget = _wrapped_label(message, fontsize, color, bold=bold)
        content.add_widget(widget)
        return widget

    def heading(message):
        return label(message, accent, True, "18sp")

    def slider(lo, hi, value, step):
        widget = Slider(min=lo, max=hi, value=value, step=step,
                        size_hint_y=None, height=dp(44))
        content.add_widget(widget)
        return widget

    def button(message, callback):
        widget = Button(text=message, size_hint_y=None, height=dp(48))
        widget.bind(on_release=callback)
        content.add_widget(widget)
        return widget

    heading("1. Choose a mission")
    label("Follow the historic flybys of the twin spacecraft, then cross the heliopause.")
    probe = Spinner(text="Voyager 1", values=tuple(_VOYAGER_ROUTES),
                    size_hint_y=None, height=dp(48))
    content.add_widget(probe)
    index = [0]
    milestone_title = label("", gold, True, "17sp")
    milestone_text = label("")
    route_picture = Widget(size_hint_y=None, height=dp(125))
    content.add_widget(route_picture)
    controls = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
    previous = Button(text="Previous")
    next_stage = Button(text="Next stage")
    controls.add_widget(previous)
    controls.add_widget(next_stage)
    content.add_widget(controls)
    label("Schematic radial scale: Sun (gold), selected craft (cyan), travelled extent (line). Scale 0–130 AU. Planet spacing is approximate, not a real trajectory.")

    def update_route(*_):
        stages = _VOYAGER_ROUTES[probe.text]
        date, target, description, radius = stages[index[0]]
        milestone_title.text = f"{date} | {target}"
        milestone_text.text = f"{description}\nApproximate solar distance: {radius:g} AU\nStage {index[0]+1} of {len(stages)}"
        previous.disabled = index[0] == 0
        next_stage.disabled = index[0] == len(stages)-1
        left, y = route_picture.x+dp(12), route_picture.center_y
        width = max(1, route_picture.width-dp(24))
        x = left+width*radius/130
        route_picture.canvas.clear()
        with route_picture.canvas:
            Color(.06,.12,.20,1)
            Rectangle(pos=route_picture.pos,size=route_picture.size)
            Color(.32,.46,.60,1)
            Line(points=[left,y,left+width,y],width=1)
            for au in (0,20,40,60,80,100,120,130):
                tick = left+width*au/130
                Line(points=[tick,y-dp(4),tick,y+dp(4)],width=1)
            Color(.50,.58,.65,1)
            for au in (5.2,9.5,19.2,30.1):
                pos = left+width*au/130
                Ellipse(pos=(pos-dp(3),y-dp(3)),size=(dp(6),dp(6)))
            Color(*gold)
            Ellipse(pos=(left-dp(6),y-dp(6)),size=(dp(12),dp(12)))
            Color(*accent)
            Line(points=[left,y-dp(22),x,y-dp(22),x,y],width=2)
            Ellipse(pos=(x-dp(5),y-dp(5)),size=(dp(10),dp(10)))

    def move(delta, *_):
        index[0] = min(len(_VOYAGER_ROUTES[probe.text])-1,max(0,index[0]+delta))
        update_route()

    def switch_probe(*_):
        index[0] = 0
        update_route()

    probe.bind(text=switch_probe)
    previous.bind(on_release=partial(move,-1))
    next_stage.bind(on_release=partial(move,1))
    route_picture.bind(pos=update_route,size=update_route)

    heading("2. Radio communication")
    label("Set a hypothetical Earth-to-spacecraft range. Signals travel at light speed; engineers cannot receive instantaneous replies.")
    distance_text = label("")
    distance = slider(1,250,160,1)
    delay_text = label("",accent,True,"16sp")
    command_result = label("")

    def update_delay(*_):
        delay = _voyager_signal_hours(distance.value)
        distance_text.text = f"Range: {distance.value:g} AU ({distance.value*0.1495978707:.2f} billion km)"
        delay_text.text = f"One-way delay: {delay:.2f} hours\nEarliest two-way reply: {2*delay:.2f} hours"
        command_result.text = "Choose SEND to simulate a command."

    def send(*_):
        delay = _voyager_signal_hours(distance.value)
        command_result.text = (f"SIMULATED COMMAND TIMELINE\nT+0: Earth sends command\n"
                               f"T+{delay:.2f} h: spacecraft receives command\n"
                               f"T+{2*delay:.2f} h: earliest reply arrives on Earth.\n"
                               "No actual radio signal was transmitted.")
    distance.bind(value=update_delay)
    button("Send simulated command",send)

    heading("3. RTG power management")
    label("Voyager converts heat from radioactive decay into electrical power. Output gradually falls, so engineering teams must reduce electrical loads. Try a fictional power budget; wattages below are teaching examples, not real spacecraft readings.")
    supply_text = label("")
    supply = slider(150,250,210,1)
    label("Essential computer, radio and thermal systems: fixed model load of 170 W.")
    load_controls = []
    for name, watts in (("Particle instrument",18),("Magnetic field instrument",12),("Backup heater",22)):
        control = Button(size_hint_y=None,height=dp(48))
        content.add_widget(control)
        load_controls.append([name,watts,True,control])
    power_result = label("",accent,True,"16sp")
    power_bar = ProgressBar(max=250,value=0,size_hint_y=None,height=dp(20))
    content.add_widget(power_bar)

    def update_power(*_):
        for name,watts,enabled,widget in load_controls:
            widget.text = f"{name} ({watts} W): {'ON' if enabled else 'OFF'}"
        used,margin = _voyager_power_margin(supply.value,170,[entry[1] for entry in load_controls if entry[2]])
        supply_text.text = f"Available electrical power: {supply.value:.0f} W"
        power_bar.value = used
        power_result.text = f"Power used: {used:.0f} W\nMargin: {margin:+.0f} W\n"
        if margin < 0:
            power_result.color = (1,.38,.38,1)
            power_result.text += "OVER BUDGET — reduce optional loads or increase supply in this model."
        else:
            power_result.color = accent
            power_result.text += "Within model budget." if margin > 0 else "No spare power."

    def toggle(entry,*_):
        entry[2] = not entry[2]
        update_power()

    for entry in load_controls:
        entry[3].bind(on_release=partial(toggle,entry))
    supply.bind(value=update_power)
    label("Note: actual mission decisions depend on science goals, temperature, redundancy and spacecraft condition.")

    heading("4. The Golden Record")
    label("Both spacecraft carry a gold-plated record with encoded images, sounds, music and greetings from Earth. It is a physical message for any civilization that might someday encounter the spacecraft, not a radio beacon.")
    heading("5. What is interstellar space?")
    label("The heliopause is the outer boundary of the solar wind bubble. Crossing it means reaching the interstellar plasma environment. It does not mean leaving the entire Sun's gravitational domain or travelling to another star.")
    heading("6. Test your knowledge")
    label("Which probe visited Uranus and Neptune?")
    feedback = label("Choose one.")
    def answer(correct,*_):
        feedback.text = "Correct! Voyager 2 visited all four giant planets." if correct else "Try again. Voyager 1 passed Jupiter and Saturn."
    button("Voyager 1",partial(answer,False))
    button("Voyager 2",partial(answer,True))
    heading("NASA references")
    label("Mission: https://science.nasa.gov/mission/voyager/\n"
          "Interstellar science: https://science.nasa.gov/mission/voyager/interstellar-mission/\n"
          "Historical timeline; schematic distances and model power only, not live telemetry.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    update_route()
    update_delay()
    update_power()
    return screen


# Cassini-Huygens: historical replay and simplified atmospheric model.
_CASSINI_EVENTS = (
    ("15 Oct 1997", "Launch", "Cassini and ESA's Huygens probe began their journey to Saturn."),
    ("30 Jun 2004 (PDT)", "Saturn orbit", "Cassini entered orbit around Saturn after gravity assists and years of travel."),
    ("25 Dec 2004", "Probe separation", "Huygens separated from Cassini and coasted towards Titan."),
    ("14 Jan 2005", "Titan landing", "Huygens descended by parachute and sent its observations through Cassini."),
    ("2005 onward", "Enceladus", "Cassini discovered material erupting from the south polar region; evidence later established a subsurface ocean."),
    ("April–September 2017", "Grand Finale", "Cassini made 22 passes between Saturn and the rings."),
    ("15 Sep 2017", "End of mission", "Cassini entered Saturn's atmosphere intentionally to protect its potentially habitable moons from contamination."),
)

_CASSINI_DESCENT = (
    ("ENTRY", "Heat shield protects the probe during atmospheric entry."),
    ("MAIN PARACHUTE", "The parachute slows descent and enables atmospheric measurements."),
    ("SMALLER PARACHUTE", "A smaller parachute permits a quicker descent as the atmosphere thickens."),
    ("SURFACE", "The lander reaches Titan. It continues transmitting surface science to Cassini while the relay is available."),
)


def _cassini_terminal_speed(mass_kg, area_m2, density, gravity, drag_coefficient=1.5):
    """Ideal vertical terminal speed with constant local atmospheric properties."""
    return sqrt(2 * mass_kg * gravity / (density * drag_coefficient * area_m2))


def _make_cassini_screen(go_back):
    from kivy.graphics import Color, Ellipse, Rectangle, Line
    from kivy.uix.widget import Widget

    screen = Screen(name="cassini_huygens_lab")
    accent, body, gold = (0,.875,1,1), (.89,.92,.96,1), (1,.77,.29,1)
    panel = BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("Cassini-Huygens","23sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Saturn System Mission Lab | Offline","14sp",body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def label(s, c=body, bold=False, size="15sp"):
        w = _wrapped_label(s,size,c,bold=bold)
        content.add_widget(w)
        return w
    def heading(s):
        return label(s,accent,True,"18sp")
    def slider(lo,hi,value,step):
        w=Slider(min=lo,max=hi,value=value,step=step,size_hint_y=None,height=dp(44))
        content.add_widget(w)
        return w
    def button(s,cb):
        w=Button(text=s,size_hint_y=None,height=dp(48))
        w.bind(on_release=cb)
        content.add_widget(w)
        return w
    def picture(height):
        w=Widget(size_hint_y=None,height=dp(height))
        content.add_widget(w)
        return w

    heading("1. Mission history")
    saturn=picture(150)
    def draw_saturn(*_):
        cx,cy=saturn.center_x,saturn.center_y
        r=max(1,min(saturn.width*.16,saturn.height*.28))
        saturn.canvas.clear()
        with saturn.canvas:
            Color(.06,.10,.18,1)
            Rectangle(pos=saturn.pos,size=saturn.size)
            Color(.76,.66,.46,1)
            for k in (2.7,2.5,2.3,2.05):
                Line(ellipse=(cx-k*r,cy-.34*k*r,2*k*r,.68*k*r),width=1.4)
            Color(.90,.74,.45,1)
            Ellipse(pos=(cx-r,cy-r),size=(2*r,2*r))
            Color(.68,.51,.32,1)
            for f in (-.45,-.18,.16,.4):
                half=r*sqrt(1-f*f)
                Line(points=[cx-half,cy+f*r,cx+half,cy+f*r],width=1.1)
            Color(.85,.75,.55,1)
            for k in (2.7,2.5,2.3,2.05):
                Line(ellipse=(cx-k*r,cy-.34*k*r,2*k*r,.68*k*r,180,360),width=1.4)
    saturn.bind(pos=draw_saturn,size=draw_saturn)
    label("Saturn and its ring system (schematic, not to scale).")
    event=[0]
    evt_title=label("",gold,True,"17sp")
    evt_info=label("")
    row=BoxLayout(size_hint_y=None,height=dp(48),spacing=dp(8))
    prev=Button(text="Previous")
    nxt=Button(text="Next milestone")
    row.add_widget(prev)
    row.add_widget(nxt)
    content.add_widget(row)
    def update_event(*_):
        date,title,info=_CASSINI_EVENTS[event[0]]
        evt_title.text=date+" | "+title
        evt_info.text=info+f"\nMilestone {event[0]+1} of {len(_CASSINI_EVENTS)}"
        prev.disabled=event[0]==0
        nxt.disabled=event[0]==len(_CASSINI_EVENTS)-1
    def move_event(delta,*_):
        event[0]=min(len(_CASSINI_EVENTS)-1,max(0,event[0]+delta))
        update_event()
    prev.bind(on_release=partial(move_event,-1))
    nxt.bind(on_release=partial(move_event,1))

    heading("2. Huygens descent replay")
    label("The historic descent lasted about 147 minutes. Cassini received data for about 70 more minutes after landing. Step through the four simplified mission phases.")
    phase=[0]
    phase_title=label("",gold,True,"17sp")
    phase_text=label("")
    descent=picture(170)
    def update_descent(*_):
        i=phase[0]
        title,description=_CASSINI_DESCENT[i]
        phase_title.text=title
        phase_text.text=description
        x=descent.center_x
        floor=descent.y+dp(22)
        y=floor+(descent.height-dp(68))*(3-i)/3+dp(8)
        descent.canvas.clear()
        with descent.canvas:
            Color(.24,.15,.10,1)
            Rectangle(pos=descent.pos,size=descent.size)
            Color(.72,.43,.18,1)
            Rectangle(pos=(descent.x,descent.y),size=(descent.width,dp(22)))
            Color(*gold)
            Ellipse(pos=(x-dp(12),y-dp(6)),size=(dp(24),dp(12)))
            if i in (1,2):
                span=dp(58 if i==1 else 35)
                Color(.92,.85,.69,1)
                Line(ellipse=(x-span/2,y+dp(16),span,dp(24),0,180),width=2)
                Line(points=[x-span/2,y+dp(28),x,y+dp(4),x+span/2,y+dp(28)],width=1)
            elif i==0:
                Color(1,.43,.15,1)
                Line(points=[x-dp(15),y-dp(8),x,y-dp(20),x+dp(15),y-dp(8)],width=2)
            if i==3:
                Color(*accent)
                Line(points=[x+dp(13),y+dp(5),x+dp(38),y+dp(35)],width=1.6)
        advance.disabled=i==3
    def advance_phase(*_):
        phase[0]=min(3,phase[0]+1)
        update_descent()
    def reset_descent(*_):
        phase[0]=0
        update_descent()
    advance=button("Advance descent phase",advance_phase)
    button("Reset descent",reset_descent)
    descent.bind(pos=update_descent,size=update_descent)
    label("Illustration: phase steps are not elapsed time or real altitude.")

    heading("3. Parachute engineering lab")
    label("Compare the same hypothetical falling probe on Earth and Titan near the surface. Use gravity and atmospheric density to explore how a parachute affects terminal speed.")
    mass_label=label("")
    mass=slider(50,400,200,10)
    area_label=label("")
    area=slider(5,100,30,5)
    output=label("",accent,True,"16sp")
    graph=picture(92)
    def update_chute(*_):
        m,a=mass.value,area.value
        titan=_cassini_terminal_speed(m,a,5.43,1.35)
        earth=_cassini_terminal_speed(m,a,1.225,9.81)
        mass_label.text=f"Probe mass: {m:.0f} kg"
        area_label.text=f"Parachute area: {a:.0f} m²"
        output.text=(f"Titan terminal speed: {titan:.2f} m/s ({titan*3.6:.1f} km/h)\n"
                     f"Earth terminal speed: {earth:.2f} m/s ({earth*3.6:.1f} km/h)\n"
                     f"Titan impact energy at that speed: {0.5*m*titan*titan:.0f} J")
        graph.canvas.clear()
        with graph.canvas:
            Color(.06,.10,.18,1)
            Rectangle(pos=graph.pos,size=graph.size)
            width=max(1,graph.width-dp(20))
            for speed,color,y in ((titan,accent,graph.y+dp(52)),(earth,gold,graph.y+dp(18))):
                Color(.22,.29,.36,1)
                Rectangle(pos=(graph.x+dp(10),y),size=(width,dp(13)))
                Color(*color)
                Rectangle(pos=(graph.x+dp(10),y),size=(width*min(1,speed/35),dp(13)))
    mass.bind(value=update_chute)
    area.bind(value=update_chute)
    graph.bind(pos=update_chute,size=update_chute)
    label("Bars: cyan = Titan, gold = Earth; fixed 0–35 m/s scale, bars saturate above 35 m/s. The model assumes constant near-surface density, vertical motion, drag coefficient 1.5 and no winds. It is not a real landing design or a full atmospheric trajectory.")

    heading("4. Explore the moons")
    subjects={
        "Titan":"Thick nitrogen atmosphere, methane weather and hydrocarbon lakes. Huygens directly measured the atmosphere and imaged the surface.",
        "Enceladus":"Jets release ice grains and vapour from the south polar region. Cassini found evidence for a subsurface salty ocean and chemistry relevant to habitability. No life was detected.",
        "Saturn's rings":"Mostly water ice, with particles spanning many sizes. Cassini investigated ring structure and particles during the mission."
    }
    target=Spinner(text="Titan",values=tuple(subjects),size_hint_y=None,height=dp(48))
    content.add_widget(target)
    science=label(subjects["Titan"])
    target.bind(text=lambda _,s:setattr(science,"text",subjects[s]))
    heading("5. Astrobiology knowledge check")
    label("Does finding an ocean and organic molecules prove that life exists on Enceladus?")
    feedback=label("Choose an answer.")
    def check(correct,*_):
        feedback.text=("Correct. Habitability and evidence of life are distinct; more measurements are needed."
                       if correct else "Not necessarily. An ocean and organic molecules can exist without life.")
    button("Yes, it proves life exists",partial(check,False))
    button("No, more evidence is needed",partial(check,True))
    heading("References")
    label("NASA Cassini: https://science.nasa.gov/mission/cassini/\n"
          "ESA Cassini-Huygens operations: https://www.esa.int/articles/about-us/directorates/operations/cassini-huygens-operations\n"
          "Atmospheric assumptions: NASA/TM-20220016292. Historic mission, not live telemetry.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    draw_saturn()
    update_event()
    update_descent()
    update_chute()
    return screen


# James Webb Space Telescope - offline optics and astronomy lesson.
def _webb_redshift(rest_um, z):
    return rest_um * (1 + z)


def _webb_resolution(wavelength_um, diameter_m):
    """Rayleigh criterion for an ideal circular aperture, in arcseconds."""
    return 1.22 * wavelength_um * 1e-6 / diameter_m * 206264.806247


def _webb_interference(opd_nm, wavelength_um):
    """Normalised on-axis intensity for two equal coherent beams."""
    from math import cos, pi
    return cos(pi * opd_nm / (wavelength_um * 1000)) ** 2


def _webb_transit_depth(planet_radius, star_radius):
    return 100 * (planet_radius / star_radius) ** 2


def _make_webb_screen(go_back):
    from math import sin, cos, pi
    from kivy.graphics import Color, Rectangle, Line, Ellipse, Triangle
    from kivy.uix.widget import Widget

    screen=Screen(name="webb_telescope_lab")
    accent,body,gold=(0,.875,1,1),(.89,.92,.96,1),(1,.77,.29,1)
    panel=BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("James Webb Telescope","23sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Infrared Astronomy & Optics Lab | Offline","13sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def label(s,c=body,b=False,size="15sp"):
        w=_wrapped_label(s,size,c,bold=b)
        content.add_widget(w)
        return w
    def heading(s):
        return label(s,accent,True,"18sp")
    def slider(lo,hi,value,step):
        w=Slider(min=lo,max=hi,value=value,step=step,size_hint_y=None,height=dp(44))
        content.add_widget(w)
        return w
    def picture(height):
        w=Widget(size_hint_y=None,height=dp(height))
        content.add_widget(w)
        return w
    def button(s,cb):
        w=Button(text=s,size_hint_y=None,height=dp(48))
        w.bind(on_release=cb)
        content.add_widget(w)
        return w

    heading("1. Observatory engineering")
    mirror=picture(175)
    def draw_mirror(*_):
        r=max(1,min(mirror.width/11,mirror.height/10))
        cx,cy=mirror.center_x,mirror.center_y
        mirror.canvas.clear()
        with mirror.canvas:
            Color(.06,.10,.17,1)
            Rectangle(pos=mirror.pos,size=mirror.size)
            # Two concentric rings of hexagons: six plus twelve.
            for q in range(-2,3):
                for s in range(-2,3):
                    if max(abs(q),abs(s),abs(q+s))>2 or (q==0 and s==0):
                        continue
                    x=cx+r*sqrt(3)*(q+s/2)
                    y=cy+r*1.5*s
                    corners=[(x+.94*r*cos(pi/6+j*pi/3),y+.94*r*sin(pi/6+j*pi/3)) for j in range(6)]
                    Color(.80,.57,.19,1) if (q+s)%2 else Color(.95,.72,.28,1)
                    for j in range(6):
                        a,b=corners[j],corners[(j+1)%6]
                        Triangle(points=[x,y,a[0],a[1],b[0],b[1]])
                    Color(.98,.86,.56,1)
                    Line(points=[coord for corner in corners for coord in corner],close=True,width=1)
            Color(.60,.63,.70,1)
            Line(points=[cx-r,cy,cx+r,cy],width=1)
    mirror.bind(pos=draw_mirror,size=draw_mirror)
    label("Webb's 6.5-metre primary mirror has 18 gold-coated hexagonal segments. This schematic shows the segmented aperture, not the full telescope.")
    label("Webb launched on 25 December 2021. It operates around the Sun–Earth L2 region, about 1.5 million km from Earth. Its five-layer sunshield keeps the optics cold and reduces interfering heat.")

    heading("2. Align the mirror")
    label("Mirror alignment makes light from separate segments add coherently. This two-beam exercise varies the optical path difference (OPD) between two ideal segments. It is not a full 18-segment wavefront model.")
    opd_label=label("")
    opd=slider(-1000,1000,500,25)
    wave_label=label("")
    wave=slider(.6,5,2,.1)
    focus=picture(105)
    alignment_result=label("",accent,True,"16sp")
    def update_alignment(*_):
        value=_webb_interference(opd.value,wave.value)
        opd_label.text=f"Optical path difference: {opd.value:+.0f} nm"
        wave_label.text=f"Wavelength: {wave.value:.1f} micrometres"
        alignment_result.text=f"Two-beam central intensity: {value*100:.1f}% of ideal"
        focus.canvas.clear()
        with focus.canvas:
            Color(.06,.10,.17,1)
            Rectangle(pos=focus.pos,size=focus.size)
            x,y=focus.center_x,focus.center_y
            Color(.2+.8*value,.18+.68*value,.1+.52*value,1)
            Ellipse(pos=(x-dp(16),y-dp(16)),size=(dp(32),dp(32)))
            Color(*gold)
            Line(circle=(x,y,dp(22)),width=1)
            Color(.23,.32,.42,1)
            Rectangle(pos=(focus.x+dp(10),focus.y+dp(8)),size=(max(1,focus.width-dp(20)),dp(9)))
            Color(*accent)
            Rectangle(pos=(focus.x+dp(10),focus.y+dp(8)),size=(max(1,focus.width-dp(20))*value,dp(9)))
    opd.bind(value=update_alignment)
    wave.bind(value=update_alignment)
    focus.bind(pos=update_alignment,size=update_alignment)
    button("Set optical paths equal",lambda *_:setattr(opd,"value",0))
    label("Intensity can also peak when the paths differ by a whole wavelength. Real Webb alignment corrects the wavefront over many segments and wavelengths; a single bright spot alone does not prove perfect alignment.")

    heading("3. Redshift laboratory")
    label("As the universe expands, light from distant galaxies can arrive with a longer wavelength than it had when emitted.")
    rest_label=label("")
    rest=slider(.1,.8,.2,.01)
    z_label=label("")
    z=slider(0,15,8,.1)
    spectrum=picture(100)
    spectrum_result=label("",accent,True,"16sp")
    def update_redshift(*_):
        observed=_webb_redshift(rest.value,z.value)
        rest_label.text=f"Emitted wavelength: {rest.value:.2f} micrometres"
        z_label.text=f"Cosmological redshift z = {z.value:.1f}"
        band="Within Webb's nominal wavelength coverage" if .6<=observed<=28.5 else "Outside Webb's nominal wavelength coverage"
        spectrum_result.text=(f"Observed wavelength: {observed:.2f} micrometres\n"
                              f"Stretch factor: {1+z.value:.1f} times\n{band}")
        spectrum.canvas.clear()
        with spectrum.canvas:
            Color(.06,.10,.17,1)
            Rectangle(pos=spectrum.pos,size=spectrum.size)
            left=spectrum.x+dp(12)
            width=max(1,spectrum.width-dp(24))
            y=spectrum.center_y
            Color(.18,.29,.40,1)
            Rectangle(pos=(left+width*.6/13,y-dp(15)),size=(width*(13-.6)/13,dp(30)))
            Color(.50,.58,.66,1)
            Line(points=[left,y,left+width,y],width=1)
            for v,c,h in ((rest.value,gold,18),(observed,accent,28)):
                x=left+width*v/13
                Color(*c)
                Line(points=[x,y-dp(h),x,y+dp(h)],width=2)
    rest.bind(value=update_redshift)
    z.bind(value=update_redshift)
    spectrum.bind(pos=update_redshift,size=update_redshift)
    label("Gold = emitted wavelength; cyan = observed wavelength. Shaded region starts at 0.6 micrometres; chart spans 0–13 micrometres. Webb's full nominal range extends to 28.5 micrometres. Detectability also depends on brightness and instrument sensitivity.")

    heading("4. Angular resolution")
    label("Compare nominal diffraction limits for ideal circular 6.5 m and 2.4 m telescopes at the same wavelength. Smaller angles mean finer detail; real optics and detectors also matter.")
    res_label=label("")
    reswave=slider(.6,5,2,.1)
    resout=label("",accent,True,"16sp")
    def update_resolution(*_):
        res_label.text=f"Wavelength: {reswave.value:.1f} micrometres"
        a=_webb_resolution(reswave.value,6.5)
        b=_webb_resolution(reswave.value,2.4)
        resout.text=(f"6.5 m aperture: {a:.3f} arcseconds\n2.4 m aperture: {b:.3f} arcseconds\n"
                     f"Nominal angular resolution improvement: {b/a:.2f} times")
    reswave.bind(value=update_resolution)
    heading("5. Observe an exoplanet transit")
    label("A planet passing in front of a star blocks a fraction of its light. Model a uniform star and a central transit; ignore limb darkening and atmosphere.")
    ratio_label=label("")
    ratio=slider(.01,.20,.1,.01)
    transit=picture(110)
    transit_out=label("",accent,True,"16sp")
    def update_transit(*_):
        depth=_webb_transit_depth(ratio.value,1)
        ratio_label.text=f"Planet radius / star radius: {ratio.value:.2f}"
        transit_out.text=f"Transit depth: {depth:.3f}%\nRemaining starlight: {100-depth:.3f}%"
        transit.canvas.clear()
        with transit.canvas:
            Color(.06,.10,.17,1)
            Rectangle(pos=transit.pos,size=transit.size)
            r=max(1,min(transit.height*.4,transit.width*.15))
            cx,cy=transit.center_x,transit.center_y
            Color(*gold)
            Ellipse(pos=(cx-r,cy-r),size=(2*r,2*r))
            Color(.05,.08,.12,1)
            pr=r*ratio.value
            Ellipse(pos=(cx-pr,cy-pr),size=(2*pr,2*pr))
    ratio.bind(value=update_transit)
    transit.bind(pos=update_transit,size=update_transit)

    heading("6. Webb instruments")
    instruments={
        "NIRCam":"Near-infrared images of distant galaxies, stars and other targets.",
        "NIRSpec":"Separates light into spectra, revealing chemical features and redshifts.",
        "MIRI":"Mid-infrared imaging and spectroscopy of relatively cool objects and dusty regions.",
        "NIRISS":"Near-infrared images and spectra, including exoplanet studies.",
        "FGS":"Fine Guidance Sensor keeps the telescope precisely pointed; it is a guidance system."
    }
    chooser=Spinner(text="NIRCam",values=tuple(instruments),size_hint_y=None,height=dp(48))
    content.add_widget(chooser)
    instrument_text=label(instruments["NIRCam"])
    chooser.bind(text=lambda _,s:setattr(instrument_text,"text",instruments[s]))
    heading("7. Knowledge check")
    label("Why does Webb observe primarily in infrared?")
    feedback=label("Choose an answer.")
    def check(correct,*_):
        feedback.text=("Correct. Infrared opens a window on redshifted light, cooler objects and dusty regions."
                       if correct else "Try again: infrared light has a longer wavelength than visible light.")
    button("See redshifted and cooler objects",partial(check,True))
    button("Visible light cannot travel in space",partial(check,False))
    heading("References")
    label("NASA Webb: https://science.nasa.gov/mission/webb/\n"
          "NASA optical telescope element and science instrument documentation. "
          "All calculations are ideal teaching models; no connection to the actual telescope.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    draw_mirror()
    update_alignment()
    update_redshift()
    update_resolution()
    update_transit()
    return screen


# Mars surface exploration - offline engineering activities.
_MARS_GRID_SIZE = (6, 5)
_MARS_START = (0, 0)
_MARS_SAMPLE = (5, 4)
_MARS_OBSTACLES = frozenset({(1,0),(1,1),(3,1),(3,2),(4,3),(2,3)})


def _mars_route(start, goal, obstacles, size):
    """Shortest collision-free four-neighbour route in a fictional grid."""
    from collections import deque
    if start in obstacles or goal in obstacles:
        return []
    if not all(0 <= x < size[0] and 0 <= y < size[1] for x,y in (start,goal)):
        return []
    queue=deque([start])
    previous={start:None}
    while queue:
        x,y=queue.popleft()
        current=(x,y)
        if current==goal:
            path=[]
            while current is not None:
                path.append(current)
                current=previous[current]
            return path[::-1]
        for dx,dy in ((1,0),(0,1),(-1,0),(0,-1)):
            nxt=(x+dx,y+dy)
            if (0 <= nxt[0] < size[0] and 0 <= nxt[1] < size[1]
                    and nxt not in obstacles and nxt not in previous):
                previous[nxt]=current
                queue.append(nxt)
    return []


def _mars_hover(mass_kg, disk_diameter_m, density, gravity=3.71):
    """Ideal actuator-disk induced hover power; excludes all other losses."""
    from math import pi
    thrust=mass_kg*gravity
    area=pi*(disk_diameter_m/2)**2
    return thrust, thrust*sqrt(thrust/(2*density*area))


def _mars_oxygen(rate_g_per_hour, time_hours):
    oxygen=rate_g_per_hour*time_hours
    return oxygen, oxygen*88/32


def _make_mars_rover_screen(go_back):
    from kivy.graphics import Color, Rectangle, Line, Ellipse
    from kivy.uix.widget import Widget

    screen=Screen(name="mars_perseverance_lab")
    accent,body,gold=(0,.875,1,1),(.89,.92,.96,1),(1,.77,.29,1)
    panel=BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("Mars Exploration Lab","23sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Perseverance • Ingenuity • MOXIE | Offline","13sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def label(s,c=body,bold=False,size="15sp"):
        w=_wrapped_label(s,size,c,bold=bold)
        content.add_widget(w)
        return w
    def heading(s):
        return label(s,accent,True,"18sp")
    def slider(lo,hi,value,step):
        w=Slider(min=lo,max=hi,value=value,step=step,size_hint_y=None,height=dp(44))
        content.add_widget(w)
        return w
    def button(s,cb):
        w=Button(text=s,size_hint_y=None,height=dp(48))
        w.bind(on_release=cb)
        content.add_widget(w)
        return w

    heading("1. Explore Jezero Crater")
    label("Perseverance launched in July 2020 and landed on 18 February 2021. It explores the ancient lake and delta in Jezero Crater, looking for clues to past habitability and collecting samples. Finding potentially habitable conditions does not establish that life existed.")
    heading("2. Rover navigation challenge")
    label("Drive the cyan rover to the gold sample site while avoiding dark obstacles. This fictional grid represents a local terrain problem, not real Martian topography.")
    position=[_MARS_START]
    traveled=[_MARS_START]
    sample=[False]
    rover_view=Widget(size_hint_y=None,height=dp(220))
    content.add_widget(rover_view)
    status=label("",accent,True,"16sp")
    notice=label("Choose a direction or ask the onboard planner for one step.")

    def redraw(*_):
        cols,rows=_MARS_GRID_SIZE
        cell=max(1,min((rover_view.width-dp(20))/cols,(rover_view.height-dp(20))/rows))
        left=rover_view.center_x-cols*cell/2
        bottom=rover_view.center_y-rows*cell/2
        def center(p):
            return left+(p[0]+.5)*cell,bottom+(p[1]+.5)*cell
        rover_view.canvas.clear()
        with rover_view.canvas:
            Color(.14,.09,.075,1)
            Rectangle(pos=rover_view.pos,size=rover_view.size)
            for yy in range(rows):
                for xx in range(cols):
                    p=(xx,yy)
                    if p in _MARS_OBSTACLES:
                        Color(.24,.20,.18,1)
                    else:
                        Color(.58,.32,.20,1)
                    Rectangle(pos=(left+xx*cell+1,bottom+yy*cell+1),size=(max(1,cell-2),max(1,cell-2)))
            if len(traveled)>1:
                Color(.90,.79,.61,1)
                Line(points=[v for p in traveled for v in center(p)],width=1.5)
            x,y=center(_MARS_SAMPLE)
            Color(*gold)
            Ellipse(pos=(x-.23*cell,y-.23*cell),size=(.46*cell,.46*cell))
            if sample[0]:
                Color(.30,.95,.45,1)
                Line(circle=(x,y,.32*cell),width=2)
            x,y=center(position[0])
            Color(*accent)
            Rectangle(pos=(x-.26*cell,y-.22*cell),size=(.52*cell,.44*cell))
            Color(.12,.16,.19,1)
            for dx in (-.29,.29):
                for dy in (-.19,0,.19):
                    Ellipse(pos=(x+dx*cell-.06*cell,y+dy*cell-.06*cell),size=(.12*cell,.12*cell))
        route=_mars_route(position[0],_MARS_SAMPLE,_MARS_OBSTACLES,_MARS_GRID_SIZE)
        remaining=f"{len(route)-1} steps" if route else "No accessible route"
        status.text=(f"Steps driven: {len(traveled)-1} | Remaining best route: {remaining}\n"
                     f"Sample: {'Collected' if sample[0] else 'Not collected'}")

    def move(dx,dy,*_):
        x,y=position[0]
        p=(x+dx,y+dy)
        if not (0<=p[0]<_MARS_GRID_SIZE[0] and 0<=p[1]<_MARS_GRID_SIZE[1]):
            notice.text="Boundary reached. Choose another direction."
        elif p in _MARS_OBSTACLES:
            notice.text="Obstacle detected. Movement blocked."
        else:
            position[0]=p
            traveled.append(p)
            notice.text="Movement complete. Collect a sample when you reach the gold site."
        redraw()

    controls=BoxLayout(size_hint_y=None,height=dp(48),spacing=dp(6))
    for title,dx,dy in (("North",0,1),("South",0,-1),("West",-1,0),("East",1,0)):
        w=Button(text=title)
        w.bind(on_release=partial(move,dx,dy))
        controls.add_widget(w)
    content.add_widget(controls)

    def auto_step(*_):
        route=_mars_route(position[0],_MARS_SAMPLE,_MARS_OBSTACLES,_MARS_GRID_SIZE)
        if len(route)>1:
            move(route[1][0]-route[0][0],route[1][1]-route[0][1])
            notice.text="Autonomous planner selected a shortest safe next step."
        elif len(route)==1:
            notice.text="Sample site reached. Tap Collect sample."
        else:
            notice.text="No safe route found."
    def collect(*_):
        if position[0]==_MARS_SAMPLE:
            sample[0]=True
            notice.text="Sample collected! Simulated mission objective complete."
        else:
            notice.text="Drive to the gold sample site first."
        redraw()
    def reset(*_):
        position[0]=_MARS_START
        traveled[:]=[_MARS_START]
        sample[0]=False
        notice.text="Mission reset."
        redraw()
    button("Autonomous next step",auto_step)
    button("Collect sample",collect)
    button("Reset rover",reset)
    rover_view.bind(pos=redraw,size=redraw)

    heading("3. Ingenuity helicopter physics")
    label("Ingenuity performed the first powered, controlled flight on another planet on 19 April 2021. The 1.8 kg helicopter completed 72 flights. Mars has much weaker gravity but an extremely thin atmosphere.")
    label("Experiment with an imaginary aircraft using an ideal hovering rotor disk. Actual rotorcraft need extra power for blade drag, motors, control and other losses.")
    mass_label=label("")
    mass=slider(.5,5,1.8,.1)
    disk_label=label("")
    disk=slider(.5,2,1.2,.1)
    density_label=label("")
    density=slider(.01,.03,.015,.001)
    hover_result=label("",accent,True,"16sp")
    def update_hover(*_):
        thrust,power=_mars_hover(mass.value,disk.value,density.value)
        mass_label.text=f"Aircraft mass: {mass.value:.1f} kg"
        disk_label.text=f"Effective rotor disk diameter: {disk.value:.1f} m"
        density_label.text=f"Air density: {density.value:.3f} kg/m³"
        hover_result.text=(f"Lift required to hover: {thrust:.2f} N\n"
                           f"Ideal induced hover power: {power:.1f} W\n"
                           "Real required electrical power will be higher.")
    for control in (mass,disk,density):
        control.bind(value=update_hover)
    label("Lower air density or a smaller rotor disk increases ideal induced power for the same lift. This is not a flight design tool.")

    heading("4. MOXIE oxygen experiment")
    label("MOXIE demonstrated oxygen production from carbon dioxide. NASA reports 122 grams of oxygen produced in 16 runs, with a peak rate of 12 grams per hour. The experiment ended in 2023.")
    label("A simplified balanced reaction is 2 CO₂ → 2 CO + O₂. Calculate theoretical oxygen production and the minimum mass of pure carbon dioxide converted.")
    rate_label=label("")
    rate=slider(1,12,6,1)
    time_label=label("")
    duration=slider(.5,4,1,.5)
    oxygen_result=label("",accent,True,"16sp")
    def update_oxygen(*_):
        oxygen,co2=_mars_oxygen(rate.value,duration.value)
        rate_label.text=f"Assumed oxygen rate: {rate.value:.0f} g/h"
        time_label.text=f"Run time: {duration.value:.1f} hours"
        oxygen_result.text=(f"Model oxygen yield: {oxygen:.1f} g\n"
                            f"Minimum pure CO₂ converted: {co2:.1f} g\n"
                            "Actual feed, energy and purification depend on efficiency.")
    rate.bind(value=update_oxygen)
    duration.bind(value=update_oxygen)
    label("This is a classroom mass-balance model only; not breathing equipment or a human life-support system.")

    heading("5. Knowledge check")
    label("Why is flying a helicopter on Mars difficult even though gravity is weaker?")
    answer=label("Choose an answer.")
    def check(correct,*_):
        answer.text="Correct! Thin air makes lift more difficult to generate." if correct else "Try again. Mars has an atmosphere, but it is very thin."
    button("Mars has very thin air",partial(check,True))
    button("There is no gravity on Mars",partial(check,False))
    heading("NASA references")
    label("Mars 2020: https://science.nasa.gov/mission/mars-2020-perseverance/\n"
          "Ingenuity: https://science.nasa.gov/mission/mars-2020-perseverance/ingenuity-mars-helicopter/\n"
          "MOXIE: NASA mission completion report, September 2023. All simulations are offline and fictional, not live rover controls.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    redraw()
    update_hover()
    update_oxygen()
    return screen


def _einstein_lens(mass_solar, u):
    """Point-mass thin-lens model; distances 1 and 8 kpc."""
    g, c = 6.67430e-11, 299792458.0
    solar_mass, kpc = 1.98847e30, 3.085677581491367e19
    dl, ds = kpc, 8 * kpc
    theta = sqrt(4 * g * mass_solar * solar_mass * (ds - dl) /
                 (c * c * dl * ds)) * 206264806.247
    if u == 0:
        return theta, None, None, None
    root = sqrt(u * u + 4)
    return theta, theta * (u + root) / 2, theta * (u - root) / 2, (u*u + 2)/(u*root)


def _make_einstein_screen(go_back):
    from kivy.graphics import Color, Rectangle, Line, Ellipse
    from kivy.uix.widget import Widget

    screen = Screen(name="einstein_gravity_lab")
    accent, body = (0,.875,1,1), (.89,.92,.96,1)
    gold, violet, green = (1,.77,.29,1), (.75,.55,1,1), (.35,1,.65,1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("Einstein Gravity Lab", "24sp", accent, bold=True))
    panel.add_widget(_wrapped_label("General relativity • Gravitational lensing", "14sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(9), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def label(s, color=body, bold=False, size="15sp"):
        w = _wrapped_label(s, size, color, bold=bold)
        content.add_widget(w)
        return w

    def heading(s):
        return label(s, accent, True, "18sp")

    def slider(lo, hi, value, step):
        w = Slider(min=lo, max=hi, value=value, step=step,
                   size_hint_y=None, height=dp(44))
        content.add_widget(w)
        return w

    def button(s, callback):
        w = Button(text=s, size_hint_y=None, height=dp(48))
        w.bind(on_release=callback)
        content.add_widget(w)
        return w

    heading("1. How gravity bends light")
    label("Einstein's general relativity describes gravity as the curvature of spacetime. "
          "Light follows paths through that curved spacetime. A foreground mass can "
          "distort and brighten the apparent image of a more distant star.")
    label("This simplified model uses a point-mass lens 1 kiloparsec away and a background "
          "star 8 kiloparsecs away. A kiloparsec is about 3,260 light-years.")
    heading("2. Control the cosmic lens")
    mass_label = label("")
    mass = slider(.1, 10, 1, .1)
    alignment_label = label("")
    alignment = slider(0, 3, .5, .05)
    button("Perfect alignment: Einstein ring", lambda *_: setattr(alignment, "value", 0))
    button("Reset experiment", lambda *_: (setattr(mass, "value", 1), setattr(alignment, "value", .5)))
    picture = Widget(size_hint_y=None, height=dp(200))
    content.add_widget(picture)
    label("Gold dot: lens centre • Green outline: unlensed source position", body)
    label("Purple dots: apparent images • Cyan circle: Einstein radius (ring only at perfect alignment)", body)
    label("Sky-plane view, marker sizes illustrative; scale stays fixed relative to the Einstein radius.", body, size="13sp")
    result = label("", accent, True, "16sp")

    def redraw(*_):
        m, u = mass.value, alignment.value
        theta, plus, minus, mag = _einstein_lens(m, u)
        mass_label.text = f"Lens mass: {m:.1f} solar masses"
        alignment_label.text = f"Source offset: {u:.2f} Einstein radii"
        result.text = f"Einstein radius: {theta:.3f} milliarcseconds\n"
        if mag is None:
            result.text += ("Perfect alignment: an Einstein ring.\n"
                            "The ideal point-source formula diverges here; real stars have finite size and brightness.")
        else:
            result.text += (f"Image positions: +{plus:.3f} and {minus:.3f} mas\n"
                            f"Combined source brightness: {mag:.2f} times normal")
        cx, cy = picture.center_x, picture.center_y
        scale = max(1, min(picture.width / 8.2, picture.height / 3.1))
        picture.canvas.clear()
        with picture.canvas:
            Color(.035,.065,.12,1)
            Rectangle(pos=picture.pos, size=picture.size)
            Color(.20,.27,.37,1)
            Line(points=[picture.x+dp(8),cy,picture.right-dp(8),cy],width=1)
            Color(*accent)
            Line(circle=(cx,cy,scale),width=2 if u == 0 else 1)
            Color(*gold)
            Ellipse(pos=(cx-dp(5),cy-dp(5)),size=(dp(10),dp(10)))
            Color(*green)
            Line(circle=(cx+u*scale,cy+dp(12),dp(5)),width=1.4)
            Line(points=[cx+u*scale,cy+dp(7),cx+u*scale,cy],width=1)
            if mag is not None:
                Color(*violet)
                for pos in (plus, minus):
                    px = cx + pos/theta*scale
                    Ellipse(pos=(px-dp(5),cy-dp(5)),size=(dp(10),dp(10)))
            else:
                Color(*violet)
                Line(circle=(cx,cy,scale),width=3)
    for control in (mass, alignment):
        control.bind(value=redraw)
    picture.bind(pos=redraw,size=redraw)

    heading("3. Perform Einstein's experiment")
    label("Set the mass to 1 solar mass and note the Einstein radius. Then set it to "
          "4 solar masses. The radius doubles because it grows with the square root of mass.")
    label("Move the source closer to alignment: the combined brightness increases. "
          "With perfect alignment the image becomes a ring in the ideal symmetric model.")
    label("A stellar microlens usually produces images too close together for telescopes "
          "to resolve. Astronomers can detect the changing total brightness instead.")
    heading("4. Knowledge check")
    label("What happens when mass, the background star and the observer line up exactly "
          "in this ideal model?")
    feedback = label("Choose your answer.", accent, True)
    def answer(correct, *_):
        feedback.text = ("Correct! An Einstein ring forms." if correct else
                         "Try again. The mass bends the light into a ring; it does not stop light altogether.")
    button("An Einstein ring forms", partial(answer, True))
    button("Light stops completely", partial(answer, False))
    heading("Learn more")
    label("NASA Technical Reports Server: https://ntrs.nasa.gov/citations/20210024293\n"
          "Educational offline model: assumes an isolated point mass, a thin lens, weak-field deflection "
          "and a point source. Real galaxies and stars can produce more complex images.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    redraw()
    return screen


def _gw_arm_difference(length_km, strain_units, phase_degrees):
    """Ideal equal arms, optimally aligned plus-polarized wave."""
    from math import sin, radians
    strain = strain_units * 1e-21 * sin(radians(phase_degrees))
    difference = length_km * 1000 * strain
    return strain, difference / 2, -difference / 2, difference


def _gw_chirp(t, start_hz, end_hz, duration=1.0):
    """Illustrative frequency sweep; not a waveform from a relativistic merger."""
    from math import sin, pi
    slope = (end_hz - start_hz) / duration
    phase = 2 * pi * (start_hz*t + .5*slope*t*t)
    envelope = .12 + .88 * (t/duration)**2
    return envelope * sin(phase), start_hz + slope*t


def _make_gw_observatory_screen(go_back):
    from kivy.graphics import Color, Rectangle, Line, Ellipse
    from kivy.uix.widget import Widget
    from math import sin, radians

    screen = Screen(name="gravitational_wave_observatory")
    accent, body = (0,.875,1,1), (.89,.92,.96,1)
    gold, purple = (1,.77,.29,1), (.75,.55,1,1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("Gravitational Wave Lab", "23sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Einstein • LIGO • spacetime ripples", "14sp", body))
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(9), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    def label(s, color=body, bold=False, size="15sp"):
        w = _wrapped_label(s, size, color, bold=bold)
        content.add_widget(w)
        return w

    def heading(s):
        return label(s, accent, True, "18sp")

    def slider(lo, hi, value, step):
        w = Slider(min=lo,max=hi,value=value,step=step,
                   size_hint_y=None,height=dp(44))
        content.add_widget(w)
        return w

    def picture(height):
        w = Widget(size_hint_y=None, height=dp(height))
        content.add_widget(w)
        return w

    def button(s, callback):
        w = Button(text=s, size_hint_y=None, height=dp(48))
        w.bind(on_release=callback)
        content.add_widget(w)
        return w

    heading("1. Listen to the universe")
    label("Gravitational waves are disturbances in spacetime that travel at light speed. "
          "Accelerating massive objects can produce them, especially pairs of compact stars or black holes.")
    label("On 14 September 2015, LIGO detected the first directly observed gravitational-wave signal, "
          "GW150914, from two merging black holes. This confirmed a major prediction of general relativity.")
    heading("2. Build a virtual laser interferometer")
    label("LIGO uses two perpendicular arms, each 4 km long. Lasers travel along both arms and return "
          "to interfere. A passing wave can change the relative optical path lengths.")
    length_label = label("")
    length = slider(1, 8, 4, .5)
    strain_label = label("")
    strength = slider(0, 5, 1, .1)
    phase_label = label("")
    phase = slider(0, 360, 90, 5)
    arm_view = picture(210)
    label("Cyan: laser paths • Gold: beam splitter • Purple: mirrors. "
          "Motion is enormously exaggerated; the picture shows one arm lengthening while the other shortens.", size="13sp")
    arm_result = label("", accent, True, "16sp")

    def redraw_arms(*_):
        h, dx, dy, diff = _gw_arm_difference(length.value,strength.value,phase.value)
        length_label.text = f"Arm length: {length.value:.1f} km"
        strain_label.text = f"Peak strain: {strength.value:.1f} × 10⁻²¹"
        phase_label.text = f"Wave phase: {phase.value:.0f}°"
        arm_result.text = (f"Instantaneous strain: {h:.2e}\n"
                           f"Horizontal arm change: {dx:.2e} m\n"
                           f"Vertical arm change: {dy:.2e} m\n"
                           f"Differential change: {diff:.2e} m")
        x = arm_view.x + arm_view.width*.22
        y = arm_view.y + arm_view.height*.18
        base = min(arm_view.width*.60, arm_view.height*.61)
        shift = .16 * (strength.value/5) * sin(radians(phase.value))
        lx, ly = base*(1+shift), base*(1-shift)
        arm_view.canvas.clear()
        with arm_view.canvas:
            Color(.035,.065,.12,1)
            Rectangle(pos=arm_view.pos,size=arm_view.size)
            Color(.22,.28,.38,1)
            Line(points=[x+base,y-dp(12),x+base,y+dp(12)],width=1)
            Line(points=[x-dp(12),y+base,x+dp(12),y+base],width=1)
            Color(*accent)
            Line(points=[x,y,x+lx,y],width=2)
            Line(points=[x,y,x,y+ly],width=2)
            Color(*purple)
            Rectangle(pos=(x+lx-dp(3),y-dp(12)),size=(dp(6),dp(24)))
            Rectangle(pos=(x-dp(12),y+ly-dp(3)),size=(dp(24),dp(6)))
            Color(*gold)
            Ellipse(pos=(x-dp(5),y-dp(5)),size=(dp(10),dp(10)))
    for ctrl in (length,strength,phase):
        ctrl.bind(value=redraw_arms)
    arm_view.bind(pos=redraw_arms,size=redraw_arms)
    button("Reset LIGO example",lambda *_: (setattr(length,"value",4),
                                            setattr(strength,"value",1),
                                            setattr(phase,"value",90)))
    label("Strain is a fractional distortion. For optimal orientation, the signed difference between "
          "equal arm-length changes is h × L. At h = 10⁻²¹ and L = 4 km, that is just 4 × 10⁻¹⁸ m. "
          "Real LIGO uses optical cavities, precision calibration and noise analysis.")
    heading("3. Explore a synthetic chirp")
    label("As compact objects spiral closer, their orbital motion speeds up and their gravitational-wave "
          "signal typically grows stronger and rises in frequency. The following simplified sweep illustrates that trend.")
    end_label = label("")
    end_freq = slider(12,60,35,1)
    sample_label = label("")
    sample = slider(0,1,.5,.01)
    graph = picture(185)
    label("Time: 0 to 1 second (left to right). Height: normalized illustrative strain. "
          "Gold line marks the selected time. This is not recorded LIGO data or a physical merger model.", size="13sp")
    def redraw_chirp(*_):
        end_label.text = f"Final sweep frequency: {end_freq.value:.0f} Hz"
        val, f = _gw_chirp(sample.value, 8, end_freq.value)
        sample_label.text = (f"Selected time: {sample.value:.2f} s • Frequency: {f:.1f} Hz\n"
                             f"Normalized signal: {val:+.3f}")
        gx, gy = graph.x+dp(8), graph.y+dp(8)
        w, h = max(1,graph.width-dp(16)), max(1,graph.height-dp(16))
        points = []
        for i in range(1201):
            t=i/1200
            amp,_ = _gw_chirp(t,8,end_freq.value)
            points.extend((gx+t*w,gy+h*(.5+.45*amp)))
        graph.canvas.clear()
        with graph.canvas:
            Color(.035,.065,.12,1)
            Rectangle(pos=graph.pos,size=graph.size)
            Color(.22,.28,.38,1)
            Line(points=[gx,gy+h/2,gx+w,gy+h/2],width=1)
            Color(*accent)
            Line(points=points,width=1.1)
            Color(*gold)
            xx=gx+w*sample.value
            yy=gy+h*(.5+.45*val)
            Line(points=[xx,gy,xx,gy+h],width=1)
            Ellipse(pos=(xx-dp(4),yy-dp(4)),size=(dp(8),dp(8)))
    end_freq.bind(value=redraw_chirp)
    sample.bind(value=redraw_chirp)
    graph.bind(pos=redraw_chirp,size=redraw_chirp)

    heading("4. Knowledge check")
    label("What does LIGO measure to detect a passing gravitational wave?")
    feedback = label("Choose an answer.", accent, True)
    def answer(correct,*_):
        feedback.text = ("Correct! Light interference reveals tiny differences in optical path length."
                         if correct else "Try again. Gravitational waves are not ordinary sound waves.")
    button("Tiny changes in relative light paths",partial(answer,True))
    button("Sound travelling through air",partial(answer,False))
    heading("References")
    label("LIGO: https://www.ligo.caltech.edu/WA/page/what-is-ligo\n"
          "First detection: https://www.ligo.caltech.edu/detection\n"
          "Offline illustration only; no live observations, astrophysical inference or hardware control.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    redraw_arms()
    redraw_chirp()
    return screen


def _pulsar_properties(mass_solar, radius_km, period_ms):
    from math import pi
    mass = mass_solar * 1.98847e30
    radius = radius_km * 1000
    density = mass / (4*pi*radius**3/3)
    return density, 1000/period_ms


def _pulsar_beam_angle(magnetic_deg, observer_deg, phase_deg):
    from math import sin, cos, acos, radians, degrees
    a, z, p = map(radians,(magnetic_deg,observer_deg,phase_deg))
    dot = cos(a)*cos(z)+sin(a)*sin(z)*cos(p)
    return degrees(acos(max(-1,min(1,dot))))


def _make_pulsar_screen(go_back):
    from kivy.graphics import Color, Rectangle, Line, Ellipse
    from kivy.uix.widget import Widget
    from math import sin, cos, radians, exp

    screen = Screen(name="neutron_star_pulsar_lab")
    accent, body = (0,.875,1,1), (.89,.92,.96,1)
    gold, purple = (1,.77,.29,1), (.75,.55,1,1)
    green = (.35,1,.65,1)
    panel = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
    panel.add_widget(_wrapped_label("Neutron Star & Pulsar Lab","23sp",accent,bold=True))
    panel.add_widget(_wrapped_label("Stellar remnants • Cosmic lighthouses","14sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    def label(s,color=body,bold=False,size="15sp"):
        w=_wrapped_label(s,size,color,bold=bold)
        content.add_widget(w)
        return w
    def heading(s):
        return label(s,accent,True,"18sp")
    def slider(lo,hi,v,step):
        w=Slider(min=lo,max=hi,value=v,step=step,size_hint_y=None,height=dp(44))
        content.add_widget(w)
        return w
    def button(s,cb):
        w=Button(text=s,size_hint_y=None,height=dp(48))
        w.bind(on_release=cb)
        content.add_widget(w)
        return w
    def picture(height):
        w=Widget(size_hint_y=None,height=dp(height))
        content.add_widget(w)
        return w

    heading("1. A star packed into a city")
    label("After some massive stars explode, their collapsed cores remain as neutron stars. "
          "A neutron star can contain more mass than the Sun inside an object only tens of kilometres across. "
          "Its matter is extraordinarily dense.")
    mass_label=label("")
    mass=slider(1.2,2.0,1.4,.1)
    radius_label=label("")
    radius=slider(10,14,12,.5)
    period_label=label("")
    period=slider(10,2000,100,10)
    props=label("",accent,True,"16sp")
    def update_props(*_):
        density,frequency=_pulsar_properties(mass.value,radius.value,period.value)
        mass_label.text=f"Model mass: {mass.value:.1f} solar masses"
        radius_label.text=f"Model radius: {radius.value:.1f} km"
        period_label.text=f"Rotation period: {period.value:.0f} milliseconds"
        props.text=(f"Mean density: {density:.2e} kg/m³\n"
                    f"Rotations per second: {frequency:.2f} Hz\n"
                    f"Rotations per minute: {frequency*60:.0f}")
    for ctrl in (mass,radius,period):
        ctrl.bind(value=update_props)
    label("Mean density uses the volume of an ordinary sphere, not a relativistic stellar structure model. "
          "Not every mass and radius combination represents a stable neutron star.")
    heading("2. Aim the cosmic lighthouse")
    label("Pulsars are rotating neutron stars whose radiation beams repeatedly sweep across an observer's line of sight. "
          "Jocelyn Bell Burnell discovered the first pulsar in 1967. Try changing its geometry.")
    mag_label=label("")
    tilt=slider(0,90,45,1)
    obs_label=label("")
    observer=slider(0,90,45,1)
    phase_label=label("")
    phase=slider(0,360,0,5)
    dial=picture(160)
    label("View down the rotation axis: purple ray is the projected magnetic pole, gold ray is the observer's projected direction. "
          "Projection is illustrative; actual detection uses three-dimensional angles.",size="13sp")
    detection=label("",accent,True,"16sp")
    chart=picture(145)
    label("One full rotation, 0° to 360°. Cyan is relative beam intensity, gold is your selected phase. "
          "One magnetic pole and a smooth illustrative emission profile; not real telescope data.",size="13sp")
    def redraw(*_):
        a,z,p=tilt.value,observer.value,phase.value
        angle=_pulsar_beam_angle(a,z,p)
        mag_label.text=f"Magnetic pole tilt: {a:.0f}°"
        obs_label.text=f"Observer angle: {z:.0f}°"
        phase_label.text=f"Rotation phase: {p:.0f}°"
        detection.text=(f"Beam-to-observer angle: {angle:.1f}°\n"+
                        ("PULSE DETECTED in 12° cone" if angle<=12 else "Outside 12° detection cone"))
        detection.color=green if angle<=12 else accent
        cx,cy=dial.center_x,dial.center_y
        r=max(1,min(dial.width,dial.height)*.40)
        px=cx+r*sin(radians(a))*cos(radians(p))
        py=cy+r*sin(radians(a))*sin(radians(p))
        ox=cx+r*sin(radians(z))
        dial.canvas.clear()
        with dial.canvas:
            Color(.035,.065,.12,1)
            Rectangle(pos=dial.pos,size=dial.size)
            Color(.22,.28,.38,1)
            Line(circle=(cx,cy,r),width=1)
            Color(*accent)
            Ellipse(pos=(cx-dp(9),cy-dp(9)),size=(dp(18),dp(18)))
            Color(*gold)
            Line(points=[cx,cy,ox,cy],width=2)
            Line(circle=(ox,cy,dp(5)),width=1.3)
            Color(*purple)
            Line(points=[cx,cy,px,py],width=2)
            Ellipse(pos=(px-dp(4),py-dp(4)),size=(dp(8),dp(8)))
        gx,gy=chart.x+dp(8),chart.y+dp(8)
        w,h=max(1,chart.width-dp(16)),max(1,chart.height-dp(16))
        points=[]
        for i in range(181):
            ang=_pulsar_beam_angle(a,z,i*2)
            strength=exp(-.5*(ang/12)**2)
            points.extend((gx+w*i/180,gy+h*.92*strength))
        selected=exp(-.5*(angle/12)**2)
        xx,yy=gx+w*p/360,gy+h*.92*selected
        chart.canvas.clear()
        with chart.canvas:
            Color(.035,.065,.12,1)
            Rectangle(pos=chart.pos,size=chart.size)
            Color(.22,.28,.38,1)
            Line(points=[gx,gy,gx+w,gy],width=1)
            Color(*accent)
            Line(points=points,width=1.5)
            Color(*gold)
            Line(points=[xx,gy,xx,gy+h],width=1)
            Ellipse(pos=(xx-dp(4),yy-dp(4)),size=(dp(8),dp(8)))
    for w in (tilt,observer,phase):
        w.bind(value=redraw)
    for w in (dial,chart):
        w.bind(pos=redraw,size=redraw)
    button("Advance rotation 45°",lambda *_: setattr(phase,"value",(phase.value+45)%360))
    button("Align beam and observer",lambda *_: (setattr(tilt,"value",45),
                                                setattr(observer,"value",45),setattr(phase,"value",0)))
    label("Set the tilt and observer angle to 45°. At phase 0° you detect the beam; at 180° you do not. "
          "Now move the observer to 90° to see why some rotating neutron stars are not visible as pulsars.")
    heading("3. Knowledge check")
    label("Why do we receive regular pulses from a pulsar?")
    feedback=label("Choose your answer.",accent,True)
    def answer(correct,*_):
        feedback.text=("Correct! The rotating beam repeatedly crosses our line of sight."
                       if correct else "Try again. The pulse pattern can be explained by a rotating natural source.")
    button("A radiation beam sweeps past Earth",partial(answer,True))
    button("The star switches on and off",partial(answer,False))
    heading("NASA references")
    label("https://science.nasa.gov/mission/hubble/science/science-behind-the-discoveries/hubble-pulsars/\n"
          "https://science.nasa.gov/universe/stories/quick-reads/neutron-stars-are-weird/\n"
          "Educational offline simulation, not a real pulsar observation or navigation system.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    update_props()
    redraw()
    return screen


def _mars_base_budget(peak_kw, sun_hours, dust_percent, load_kw, water_kg, recycle_pct,
                      oxygen_rate_g, oxygen_hours):
    """Fictional daily energy and laboratory material balances; no crew safety model."""
    sol_hours = 24 + 39/60 + 35/3600
    generated = peak_kw * sun_hours * (1-dust_percent/100)
    demand = load_kw * sol_hours
    recovered = water_kg * recycle_pct / 100
    oxygen = oxygen_rate_g * oxygen_hours / 1000
    return generated, demand, generated-demand, recovered, water_kg-recovered, oxygen


def _mars_signal_minutes(distance_million_km):
    return distance_million_km * 1e6 / 299792.458 / 60


def _make_mars_base_screen(go_back):
    from kivy.graphics import Color, Rectangle, Line, Ellipse
    from kivy.uix.widget import Widget
    screen=Screen(name="mars_base_lab")
    accent,body=(0,.875,1,1),(.89,.92,.96,1)
    green,orange=(.35,1,.65,1),(1,.65,.30,1)
    panel=BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
    panel.add_widget(_wrapped_label("Mars Base Lab","24sp",accent,bold=True))
    panel.add_widget(_wrapped_label("A fictional surface research station","14sp",body))
    scroll=ScrollView(do_scroll_x=False)
    content=BoxLayout(orientation="vertical",spacing=dp(9),size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    def label(s,c=body,bold=False,size="15sp"):
        w=_wrapped_label(s,size,c,bold=bold)
        content.add_widget(w)
        return w
    def heading(s): return label(s,accent,True,"18sp")
    def slider(lo,hi,v,step):
        w=Slider(min=lo,max=hi,value=v,step=step,size_hint_y=None,height=dp(44))
        content.add_widget(w)
        return w
    def button(s,cb):
        w=Button(text=s,size_hint_y=None,height=dp(48))
        w.bind(on_release=cb)
        content.add_widget(w)
        return w
    def picture(h):
        w=Widget(size_hint_y=None,height=dp(h))
        content.add_widget(w)
        return w

    heading("1. Welcome to Mars")
    label("Mars has a cold, thin atmosphere dominated by carbon dioxide, about 38% of Earth's surface gravity, "
          "and a day (sol) of 24 hours 39 minutes 35 seconds. Water ice and dust storms are important "
          "considerations for future exploration.")
    scene=picture(145)
    def draw_station(*_):
        x,y,w,h=scene.x,scene.y,max(1,scene.width),max(1,scene.height)
        scene.canvas.clear()
        with scene.canvas:
            Color(.12,.06,.12,1)
            Rectangle(pos=(x,y),size=(w,h))
            Color(.74,.29,.17,1)
            Rectangle(pos=(x,y),size=(w,h*.32))
            Color(1,.70,.38,1)
            Ellipse(pos=(x+w*.79,y+h*.68),size=(h*.16,h*.16))
            Color(.85,.87,.91,1)
            Rectangle(pos=(x+w*.37,y+h*.32),size=(w*.30,h*.30))
            Color(.5,.65,.76,1)
            Line(rectangle=(x+w*.37,y+h*.32,w*.30,h*.30),width=1.4)
            Color(.08,.22,.32,1)
            Rectangle(pos=(x+w*.47,y+h*.40),size=(w*.10,h*.10))
            for j in range(3):
                px=x+w*(.05+j*.095)
                Color(.10,.30,.50,1)
                Rectangle(pos=(px,y+h*.36),size=(w*.075,h*.19))
                Color(.44,.75,.95,1)
                Line(rectangle=(px,y+h*.36,w*.075,h*.19),width=1)
            Color(.85,.87,.91,1)
            Line(points=[x+w*.74,y+h*.32,x+w*.74,y+h*.69],width=2)
            Line(points=[x+w*.68,y+h*.64,x+w*.74,y+h*.69,x+w*.80,y+h*.64],width=2)
    scene.bind(pos=draw_station,size=draw_station)
    label("Illustration: solar array, research habitat and communications mast. This fictional station is not a blueprint.",size="13sp")
    heading("2. Power and dust storm experiment")
    label("Solar panel output depends on sunlight and dust. Compare ideal daily energy generation with a constant fictional electrical load.")
    array_label=label("")
    array=slider(5,50,30,1)
    sun_label=label("")
    sun=slider(1,10,6,.5)
    dust_label=label("")
    dust=slider(0,95,10,5)
    load_label=label("")
    load=slider(1,10,5,.5)
    power_result=label("",accent,True,"16sp")
    bars=picture(78)
    label("Upper bar = generated energy; lower bar = model electrical demand. Both share the same scale.",size="13sp")
    button("Clear sky scenario",lambda *_: setattr(dust,"value",0))
    button("Severe dust scenario",lambda *_: setattr(dust,"value",80))
    heading("3. Water recycling and oxygen experiment")
    label("In this purely fictional laboratory process, water is collected and recycled. Model how much makeup water the process needs. "
          "Separately, vary experimental oxygen output and run time, inspired by Mars 2020's MOXIE demonstration.")
    water_label=label("")
    water=slider(5,100,40,5)
    recycle_label=label("")
    recycle=slider(0,95,80,5)
    oxygen_label=label("")
    oxygen=slider(1,12,6,1)
    runtime_label=label("")
    runtime=slider(1,8,2,1)
    material_result=label("",accent,True,"16sp")
    label("These are laboratory material balances, NOT astronaut water or oxygen requirements. "
          "No breathing system, pressure, storage, purification, radiation protection or safety qualification is represented.",
          orange,True,"14sp")
    def update_budget(*_):
        gen,demand,balance,recovered,makeup,produced=_mars_base_budget(
            array.value,sun.value,dust.value,load.value,water.value,recycle.value,oxygen.value,runtime.value)
        array_label.text=f"Array peak power: {array.value:.0f} kW"
        sun_label.text=f"Equivalent full-sun hours per sol: {sun.value:.1f}"
        dust_label.text=f"Assumed dust-related energy loss: {dust.value:.0f}%"
        load_label.text=f"Constant model load: {load.value:.1f} kW"
        power_result.text=(f"Generated: {gen:.1f} kWh/sol\n"
                           f"Demand: {demand:.1f} kWh/sol\n"
                           f"Daily energy balance: {balance:+.1f} kWh/sol")
        power_result.color=green if balance>=0 else orange
        water_label.text=f"Laboratory water throughput: {water.value:.0f} kg/sol"
        recycle_label.text=f"Assumed recovery: {recycle.value:.0f}%"
        oxygen_label.text=f"Assumed oxygen experiment rate: {oxygen.value:.0f} g/h"
        runtime_label.text=f"Lab run time: {runtime.value:.0f} hours"
        material_result.text=(f"Water recovered: {recovered:.1f} kg/sol\n"
                              f"Makeup water: {makeup:.1f} kg/sol\n"
                              f"Experimental oxygen yield: {produced*1000:.0f} g")
        x,y,w,h=bars.x+dp(8),bars.y+dp(8),max(1,bars.width-dp(16)),max(1,bars.height-dp(16))
        scale=max(gen,demand,1)
        bars.canvas.clear()
        with bars.canvas:
            Color(.035,.065,.12,1)
            Rectangle(pos=bars.pos,size=bars.size)
            Color(*accent)
            Rectangle(pos=(x,y+h*.58),size=(w*gen/scale,h*.29))
            Color(*orange)
            Rectangle(pos=(x,y+h*.12),size=(w*demand/scale,h*.29))
    for ctrl in (array,sun,dust,load,water,recycle,oxygen,runtime):
        ctrl.bind(value=update_budget)
    bars.bind(pos=update_budget,size=update_budget)
    label("A daily surplus does not imply an operational habitat: nighttime supply, storage, power losses, redundancy and process energy need separate modelling.")
    heading("4. Contact Earth")
    label("Radio signals cannot travel faster than light. Change the hypothetical Earth–Mars distance and calculate the minimum signal delay.")
    distance_label=label("")
    distance=slider(55,400,225,5)
    delay=label("",accent,True,"16sp")
    def update_delay(*_):
        mins=_mars_signal_minutes(distance.value)
        distance_label.text=f"Earth–Mars distance: {distance.value:.0f} million km"
        delay.text=f"One-way light time: {mins:.2f} minutes\nRound trip: {mins*2:.2f} minutes (excluding processing)"
    distance.bind(value=update_delay)
    label("This distance is a selectable teaching example, not today's orbital separation. Real communications can also be disrupted by solar interference.")
    heading("5. Knowledge check")
    label("What happens to solar energy production when dust blocks more sunlight, with everything else unchanged?")
    feedback=label("Choose an answer.",accent,True)
    def answer(correct,*_):
        feedback.text=("Correct! Less sunlight means less solar energy generation."
                       if correct else "Try again. Dust reduces the available sunlight.")
    button("Solar output falls",partial(answer,True))
    button("Solar output increases",partial(answer,False))
    heading("NASA references")
    label("https://science.nasa.gov/mars/facts/\n"
          "https://ntrs.nasa.gov/citations/20220013418\n"
          "See the Mars Exploration Lab for MOXIE and rover science. Offline classroom model, not real mission data.")
    scroll.add_widget(content)
    panel.add_widget(scroll)
    back=Button(text="Back",size_hint_y=None,height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    draw_station()
    update_budget()
    update_delay()
    return screen


LESSONS = (
    ("SKYGUARD — Space Weather Monitor", "skyguard_monitor", make_skyguard_screen),

    ("Mars Base Lab", "mars_base_lab", _make_mars_base_screen),
    ("Neutron Star & Pulsar Lab", "neutron_star_pulsar_lab", _make_pulsar_screen),
    ("Gravitational Wave Lab", "gravitational_wave_observatory", _make_gw_observatory_screen),
    ("Einstein Gravity Lab", "einstein_gravity_lab", _make_einstein_screen),
    ("Mars Exploration Lab", "mars_perseverance_lab", _make_mars_rover_screen),
    ("James Webb Telescope", "webb_telescope_lab", _make_webb_screen),
    ("Cassini-Huygens Mission", "cassini_huygens_lab", _make_cassini_screen),
    ("Voyager 1 & 2", "voyager_interstellar_lab", _make_voyager_screen),
    ("New Horizons Mission", "new_horizons_mission", _make_new_horizons_screen),
    ("Super Heavy Booster 24", "super_heavy_booster_24", _make_booster24_screen),
    ("Mission Control Live", "live_mission_control", _make_live_mission_screen),
    ("Spacecraft Command Centre", "spacecraft_command_centre", _make_command_centre_screen),
    ("Mini Stargate", "mini_stargate", _make_stargate_screen),
    ("Time Dilation Lab", "time_dilation_lab", _make_time_dilation_screen),
    ("Antimatter Propulsion Concepts", "antimatter_propulsion_lab", _make_antimatter_propulsion_screen),
    ("Faster-than-Light & Spacetime", "faster_than_light_lab", _make_ftl_screen),
    ("Quantum Spacetime Lab", "quantum_spacetime_lab", _make_spacetime_screen),
    ("Information & Chaos Lab", "information_chaos_lab", _make_information_lab_screen),
    ("Neuralink Simulator", "neuralink_simulator", _make_neuralink_screen),
    ("ATLAS9 Cryogenics", "atlas9_cryogenics", _make_cryogenics_screen),
    ("Spacecraft Life Support", "spacecraft_life_support", _make_life_support_screen),
    ("Spacecraft Power Management", "spacecraft_power", _make_power_management_screen),
    ("Navigation & Flight Control", "spacecraft_navigation", _make_navigation_screen),
    ("ATLAS9 Torpor", "atlas9_torpor", _make_torpor_screen),
    ("Stasis Recovery", "stasis_recovery", _make_recovery_screen),
    ("ATLAS9 Capsule", "atlas9_capsule", _make_capsule_screen),

    ("iLENS Vision Assistance", "ilens_vision_assistance", _make_ilens_screen),
)


def _make_hl4_fusion_screen(go_back):
    screen = Screen(name="hl4_fusion_lab")
    panel = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(8),
    )

    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)

    panel.add_widget(_wrapped_label(
        "HL-4 FUSION LABORATORY 2.0",
        "22sp", accent, bold=True
    ))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(
        orientation="vertical",
        size_hint_y=None,
        padding=dp(8),
        spacing=dp(9),
    )
    content.bind(minimum_height=content.setter("height"))

    content.add_widget(_wrapped_label(
        "1. TOKAMAK MAGNETIC CONFINEMENT",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "A tokamak confines extremely hot plasma using magnetic fields. "
        "The toroidal field follows the long direction around the chamber. "
        "The poloidal field loops around its smaller cross-section. "
        "Together they create helical magnetic field lines.",
        "15sp", body
    ))

    content.add_widget(_wrapped_label(
        "2. PLASMA TEMPERATURE EXPLORER",
        "18sp", accent, bold=True
    ))

    temperature_value = Label(
        text="Illustrative plasma temperature: 100 million K",
        size_hint_y=None,
        height=dp(38),
        color=body,
    )
    content.add_widget(temperature_value)

    temperature_slider = Slider(
        min=10, max=200, value=100,
        size_hint_y=None, height=dp(42),
    )
    content.add_widget(temperature_slider)

    temperature_explanation = _wrapped_label(
        "Temperature is one factor influencing fusion reaction rates. "
        "A hot plasma still needs suitable density and confinement time.",
        "14sp", body
    )
    content.add_widget(temperature_explanation)

    def update_temperature(_slider, value):
        temperature_value.text = (
            f"Illustrative plasma temperature: {value:.1f} million K"
        )
        if value < 50:
            temperature_explanation.text = (
                "Lower illustrative temperature setting. Fusion reaction "
                "rates depend strongly on temperature, as well as density "
                "and confinement time."
            )
        elif value < 150:
            temperature_explanation.text = (
                "Intermediate illustrative temperature setting. "
                "Real plasma performance also depends on density, "
                "fuel mixture, energy losses and confinement."
            )
        else:
            temperature_explanation.text = (
                "High illustrative temperature setting. Higher "
                "temperature alone does not guarantee a successful "
                "or energy-producing fusion experiment."
            )

    temperature_slider.bind(value=update_temperature)

    content.add_widget(_wrapped_label(
        "3. MAGNETIC FIELD EXPLORER",
        "18sp", accent, bold=True
    ))

    magnetic_value = Label(
        text="Illustrative magnetic field: 10 tesla",
        size_hint_y=None,
        height=dp(38),
        color=body,
    )
    content.add_widget(magnetic_value)

    magnetic_slider = Slider(
        min=1, max=25, value=10,
        size_hint_y=None, height=dp(42),
    )
    content.add_widget(magnetic_slider)

    magnetic_explanation = _wrapped_label(
        "Superconducting magnets can carry very large currents with "
        "low electrical resistance when maintained at suitable "
        "cryogenic temperatures.",
        "14sp", body
    )
    content.add_widget(magnetic_explanation)

    def update_magnetic(_slider, value):
        magnetic_value.text = (
            f"Illustrative magnetic field: {value:.1f} tesla"
        )
        magnetic_explanation.text = (
            f"The selected educational field setting is {value:.1f} T. "
            "Stronger fields can influence plasma confinement, but "
            "real magnet systems must also withstand enormous forces, "
            "manage heat and remain protected against faults. "
            "This slider is not an HL-4 measurement."
        )

    magnetic_slider.bind(value=update_magnetic)

    content.add_widget(_wrapped_label(
        "4. FUSION ENERGY — E = mc²",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Explore the mass-energy equivalence equation. Entering a mass "
        "does not mean that a reactor can convert all that mass into "
        "usable electricity. This is an ideal theoretical energy "
        "equivalence calculation.",
        "14sp", body
    ))

    mass_value = Label(
        text="Mass equivalent: 0.10 milligrams",
        size_hint_y=None,
        height=dp(38),
        color=body,
    )
    content.add_widget(mass_value)

    mass_slider = Slider(
        min=0.01, max=1.0, value=0.10,
        size_hint_y=None, height=dp(42),
    )
    content.add_widget(mass_slider)

    energy_result = _wrapped_label(
        "Energy equivalent: calculating...",
        "16sp", accent, bold=True
    )
    content.add_widget(energy_result)

    def update_energy(_slider, value):
        mass_value.text = f"Mass equivalent: {value:.2f} milligrams"
        mass_kg = value / 1000000.0
        energy_joules = mass_kg * 299792458.0 ** 2
        energy_result.text = (
            f"Ideal mass-energy equivalent: "
            f"{energy_joules:,.4g} joules"
        )

    mass_slider.bind(value=update_energy)
    update_energy(mass_slider, mass_slider.value)

    content.add_widget(_wrapped_label(
        "5. ENGINEERING CHALLENGES",
        "18sp", accent, bold=True
    ))
    challenges = {
        "Plasma disruptions": (
            "Sudden plasma instabilities can terminate a discharge "
            "and place large loads on reactor components."
        ),
        "Extreme heat loads": (
            "Divertors and plasma-facing components must handle "
            "intense heat and particle flux."
        ),
        "Neutron damage": (
            "High-energy neutrons can damage and activate materials."
        ),
        "Superconducting magnets": (
            "Magnets require cryogenic cooling, structural support "
            "and protection against loss of superconductivity."
        ),
        "Tritium and fuel handling": (
            "A future deuterium-tritium fuel cycle requires careful "
            "fuel handling, breeding and containment systems."
        ),
        "Remote maintenance": (
            "Components inside a highly activated reactor may require "
            "specialised robotic maintenance."
        ),
    }

    challenge_spinner = Spinner(
        text="Plasma disruptions",
        values=tuple(challenges.keys()),
        size_hint_y=None,
        height=dp(48),
    )
    challenge_details = _wrapped_label(
        challenges["Plasma disruptions"], "14sp", body
    )

    def update_challenge(_spinner, selected):
        challenge_details.text = challenges[selected]

    challenge_spinner.bind(text=update_challenge)
    content.add_widget(challenge_spinner)
    content.add_widget(challenge_details)

    content.add_widget(_wrapped_label(
        "6. HUANLIU-4 RESEARCH STATUS",
        "18sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "This laboratory introduces China's Huanliu-4 fusion research. "
        "Specific performance figures and milestones must be checked "
        "against reliable published sources before being described "
        "as demonstrated results.",
        "14sp", body
    ))
    content.add_widget(_wrapped_label(
        "Scientific evidence policy: established physics, measured "
        "experimental results, proposed designs and future targets "
        "must be identified separately. The educational sliders above "
        "are illustrative and must not be mistaken for measured "
        "Huanliu-4 operating parameters.",
        "14sp", body
    ))

    content.add_widget(_wrapped_label(
        "STARCORE SCIENCE LABORATORY",
        "17sp", accent, bold=True
    ))
    content.add_widget(_wrapped_label(
        "Knowledge without financial barriers. "
        "Never sacrifice honesty, accessibility or educational "
        "value for commercial gain.",
        "14sp", body
    ))

    scroll.add_widget(content)
    panel.add_widget(scroll)

    back = Button(
        text="Back to Space Hub",
        size_hint_y=None,
        height=dp(48),
    )
    back.bind(on_release=go_back)
    panel.add_widget(back)

    screen.add_widget(panel)
    return screen

def _open_lesson(menu, name, make_screen, _button):
    manager = menu.manager

    def go_back(_button):
        manager.current = manager.get_screen(name).return_screen

    if not manager.has_screen(name):
        manager.add_widget(make_screen(go_back))
    manager.get_screen(name).return_screen = menu.name
    manager.current = name


def _make_aurora_intelligence_screen(go_back):
    screen = Screen(name="aurora_intelligence")
    panel = BoxLayout(
        orientation="vertical",
        padding=(dp(14), dp(36), dp(14), dp(14)),
        spacing=dp(10),
        size_hint_y=None,
    )
    panel.bind(minimum_height=panel.setter("height"))

    scroll = ScrollView(do_scroll_x=False)
    scroll.add_widget(panel)

    title = Label(
        text="[b]SKYGUARD 2.0 — AURORA INTELLIGENCE[/b]",
        markup=True,
        font_size="20sp",
        size_hint_y=None,
    )
    title.bind(width=lambda obj, value: setattr(obj, "text_size", (value, None)))
    title.bind(texture_size=lambda obj, value: setattr(obj, "height", value[1] + dp(20)))
    panel.add_widget(title)

    status = Label(
        text="Ready to retrieve NOAA solar-wind observations.",
        markup=True,
        size_hint_y=None,
    )
    status.bind(width=lambda obj, value: setattr(obj, "text_size", (value, None)))
    status.bind(texture_size=lambda obj, value: setattr(obj, "height", value[1] + dp(20)))
    panel.add_widget(status)

    report_label = Label(
        text="Solar wind, density and magnetic Bz readings will appear here.",
        size_hint_y=None,
        halign="left",
        valign="top",
    )
    report_label.bind(width=lambda obj, value: setattr(obj, "text_size", (value, None)))
    report_label.bind(texture_size=lambda obj, value: setattr(obj, "height", value[1] + dp(24)))
    panel.add_widget(report_label)

    def open_selkirk_map(_button):
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            url = "https://www.google.com/maps/search/?api=1&query=Selkirk%2C+Scottish+Borders%2C+Scotland"
            intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            PythonActivity.mActivity.startActivity(intent)
        except Exception as error:
            status.text = "Could not open map: " + str(error)

    map_button = Button(
        text="Find Selkirk on map",
        size_hint_y=None,
        height=dp(48),
    )
    map_button.bind(on_release=open_selkirk_map)
    panel.add_widget(map_button)

    refresh = Button(
        text="Refresh Aurora Intelligence",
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

    def show_result(report):
        data = report["observations"]
        assessment = report["assessment"]

        report_label.text = (
            f"Solar wind speed: {data['speed_km_s']:.1f} km/s\n"
            f"Solar wind density: {data['density_cm3']:.1f} cm-3\n"
            f"Magnetic Bz: {data['bz_nt']:.1f} nT\n"
            f"Planetary Kp index: {data['kp_index']:.1f}\n"
            f"Geomagnetic activity: {assessment['kp_activity']}\n\n"
            f"Activity: {assessment['level']}\n"
            f"Indicator score: {assessment['score']}\n\n"
            f"Plasma time: {data['plasma_timestamp']}\n"
            f"Magnetic time: {data['magnetic_timestamp']}\n"
            f"Kp time: {data['kp_timestamp']}\n\n"
            f"{assessment['note']}\n"
            "Kp is a planetary measurement, not a local reading.\n"
            f"Source: {report['source']}"
        )
        status.text = "[b]NOAA observations received[/b]"
        refresh.disabled = False

    def show_error(error):
        status.text = "[b]NOAA data unavailable[/b]"
        report_label.text = escape_markup(str(error))
        refresh.disabled = False

    def update(_button):
        refresh.disabled = True
        status.text = "Connecting to NOAA..."

        def worker():
            try:
                report = get_aurora_report()
                Clock.schedule_once(
                    lambda dt, report=report: show_result(report), 0
                )
            except Exception as error:
                message = str(error)
                Clock.schedule_once(
                    lambda dt, message=message: show_error(message), 0
                )

        Thread(target=worker, daemon=True).start()

    refresh.bind(on_release=update)
    screen.add_widget(scroll)
    return screen


def make_space_hub_screen(go_back, open_atlas):
    screen = Screen(name="space_hub")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Space Hub", "24sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Offline simulations and lessons", "15sp", body))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))

    atlas = Button(text="ATLAS Orbit Calculator", size_hint_y=None, height=dp(52))
    atlas.bind(on_release=open_atlas)
    content.add_widget(atlas)

    for title, name, make_screen in LESSONS:
        if name == "neuralink_simulator":
            continue
        button = Button(text=title, size_hint_y=None, height=dp(52))
        button.bind(on_release=partial(_open_lesson, screen, name, make_screen))
        content.add_widget(button)

    fusion_button = Button(
        text="Energy & Fusion Research — HL-4 Fusion Laboratory",
        size_hint_y=None,
        height=dp(52)
    )
    fusion_button.bind(on_release=partial(
        _open_lesson, screen, "hl4_fusion_lab", _make_hl4_fusion_screen))
    content.add_widget(fusion_button)

    aurora_button = Button(
        text="SKYGUARD 2.0 — Aurora Intelligence",
        size_hint_y=None,
        height=dp(52),
    )
    
    aurora_button.bind(on_release=partial(
        _open_lesson, screen, "aurora_intelligence",
        _make_aurora_intelligence_screen
    ))
    content.add_widget(aurora_button)

    decay_button = Button(
        text="The Decay Clock — Time, Entropy and Finite Systems",
        size_hint_y=None,
        height=dp(52),
    )
    decay_button.bind(on_release=partial(
        _open_lesson, screen, "decay_clock_lab",
        make_decay_clock_screen
    ))
    content.add_widget(decay_button)

    scroll.add_widget(content)

    panel.add_widget(scroll)
    back = Button(text="Back to dashboard", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen


def make_future_developments_screen(go_back):
    screen = Screen(name="future_developments")
    panel = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
    accent = (0, 0.875, 1, 1)
    body = (0.89, 0.92, 0.96, 1)
    panel.add_widget(_wrapped_label("Future Developments", "22sp", accent, bold=True))
    panel.add_widget(_wrapped_label("Tap a category to expand it.", "15sp", body))

    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
    content.bind(minimum_height=content.setter("height"))
    sections = []
    active = [None]

    def add_section(title, count, populate):
        button = Button(text=f"+ {title} ({count})", size_hint_y=None, height=dp(48))
        details = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        details.bind(minimum_height=details.setter("height"))
        populated = [False]
        record = (title, count, button, details)
        sections.append(record)
        content.add_widget(button)
        # Build category contents only when the user first expands it.
        def toggle(_button):
            opened = active[0]
            if opened is not None:
                prev_title, prev_count, prev_button, prev_details = opened
                content.remove_widget(prev_details)
                prev_button.text = f"+ {prev_title} ({prev_count})"
                active[0] = None
            if opened is not record:
                if not populated[0]:
                    populate(details)
                    populated[0] = True
                index = content.children.index(button)
                content.add_widget(details, index=index)
                button.text = f"- {title} ({count})"
                active[0] = record
        button.bind(on_release=toggle)

    def lesson_buttons(target, lessons):
        for title, name, make_screen in lessons:
            button = Button(text=f"Open {title}", size_hint_y=None, height=dp(48))
            button.bind(on_release=partial(_open_lesson, screen, name, make_screen))
            target.add_widget(button)

    # Completed lessons remain available, but no longer repeat in the roadmap.
    space_lessons = tuple(lesson for lesson in LESSONS
                          if lesson[1] != "neuralink_simulator")
    other_lessons = (
        ("CODA Robotics Lab", "coda_robotics_lab", _make_coda_robotics_screen),
        ("CODA Autonomous Robotics", "coda_autonomous_lab", _make_coda_autonomous_screen),
        ("CODA Vision & Navigation", "coda_vision_navigation", _make_coda_vision_screen),
        ("CODA Mobile Manipulator", "coda_mobile_manipulator", _make_coda_manipulator_screen),
        ("CODA Humanoid Walking Lab", "coda_humanoid_walking", _make_coda_walking_screen),
        ("Smart Home", "smart_home_lab", _make_smart_home_screen),
        ("Quantum Computing Lab", "quantum_computing_lab", _make_quantum_lab_screen),
        ("Particle Physics Lab", "particle_physics_lab", _make_particle_physics_screen),
        ("NVIDIA & AI Computing Lab", "nvidia_learning_lab", _make_nvidia_lab_screen),
        ("Mathematics Academy", "mathematics_academy", _make_maths_academy_screen),
        ("Division & Recall Lab", "division_recall_lab", _make_division_recall_screen),
        ("TeraFab Simulator", "terafab_simulator", _make_terafab_screen),
        ("Solar Ring 2.0 Laboratory", "solar_ring_lab", _make_solar_ring_lab_screen),
        ("TERAFAB Semiconductor Laboratory", "terafab_fabrication_lab", _make_terafab_fabrication_screen),
        ("iLENS Vision Assistance", "ilens_vision_assistance", _make_ilens_screen),
    ) + tuple(
        lesson for lesson in LESSONS if lesson[1] == "neuralink_simulator")
    content.add_widget(_wrapped_label("Working simulators", "18sp", accent, bold=True))
    add_section("Space and flight", len(space_lessons),
                lambda target: lesson_buttons(target, space_lessons))
    add_section(
        "Engineering and accessibility",
        len(other_lessons),
        lambda target: lesson_buttons(target, other_lessons),
    )

    fusion_lessons = (
        ("HL-4 Fusion Laboratory", "hl4_fusion_lab",
         _make_hl4_fusion_screen),
    )

    decay_lessons = (
        (
            "The Decay Clock — Time, Entropy and Finite Systems",
            "decay_clock_lab",
            make_decay_clock_screen,
        ),
    )

    add_section(
        "Energy & Fusion Research",
        len(fusion_lessons),
        lambda target: lesson_buttons(target, fusion_lessons),
    )

    add_section(
        "Time, Physics & Decay",
        len(decay_lessons),
        lambda target: lesson_buttons(target, decay_lessons),
    )

    def roadmap_items(target, ideas):
        for title, description in ideas:
            item = f"[b]{escape_markup(title)}[/b]\n{escape_markup(description)}"
            target.add_widget(_wrapped_label(item, "16sp", body, markup=True))

    for heading, ideas in ROADMAP:
        add_section(
            heading,
            len(ideas),
            lambda target, entries=ideas: roadmap_items(target, entries),
        )

    scroll.add_widget(content)
    panel.add_widget(scroll)
    back = Button(text="Back to dashboard", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    panel.add_widget(back)
    screen.add_widget(panel)
    return screen

"""Offline STARCORE lesson: civil nuclear fission and electricity."""

from math import isfinite


def electricity(efficiency, hours):
    """Return electrical MW, electrical MWh and remaining heat MWh."""
    if not isfinite(efficiency) or not 0 <= efficiency <= 100:
        raise ValueError("Efficiency must be between 0 and 100 percent.")
    if not isfinite(hours) or not 0 <= hours <= 24:
        raise ValueError("Duration must be between 0 and 24 hours.")
    heat_mw = 100.0  # Fictional, fixed heat supply; no reactor is modelled.
    electric_mw = heat_mw * (efficiency / 100)
    return electric_mw, electric_mw * hours, (heat_mw - electric_mw) * hours


LESSON = (
    "Fission splits a heavy atomic nucleus and releases energy. In a power "
    "station, heat from controlled fission is used to make steam. The steam "
    "turns a turbine, and the turbine drives an electric generator.\n\n"
    "Fission splits nuclei; fusion joins light nuclei. Spent nuclear fuel "
    "remains radioactive and must be managed safely.\n\n"
    "Try changing efficiency and run time. The example starts with a fixed "
    "100 MW of heat. It models electricity generation only, not a reactor."
)


FLOW = (
    ("Heat", "Controlled fission releases heat."),
    ("Steam", "The heat is used to make steam."),
    ("Turbine", "Moving steam turns the turbine."),
    ("Generator", "The spinning turbine drives the generator, which produces electricity."),
)

CASE = (
    "Confinement: The New Safe Confinement arch was built over the shelter "
    "around damaged Reactor 4 to help contain radioactive material and support "
    "future dismantling. The arch is not a disposal site.\n\n"
    "Interim storage: A separate facility, ISF-2, was built to store spent fuel "
    "from Reactors 1–3 while it still needs management. It is not where the "
    "remains of Reactor 4 are kept.\n\n"
    "Final disposal: This is the planned permanent isolation of waste in an "
    "authorised facility. Keeping material under a shelter or in interim "
    "storage does not mean it has been permanently disposed of."
)


def make_fission_screen(go_back):
    from kivy.metrics import dp
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.label import Label
    from kivy.uix.screenmanager import Screen
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.slider import Slider

    screen = Screen(name="nuclear_fission")
    scroll = ScrollView(do_scroll_x=False)
    content = BoxLayout(
        orientation="vertical", size_hint_y=None, spacing=dp(10),
        padding=(dp(16), dp(24), dp(16), dp(52)),
    )
    content.bind(minimum_height=content.setter("height"))
    scroll.add_widget(content)
    screen.add_widget(scroll)

    def label(text, font_size="17sp", bold=False):
        widget = Label(
            text=text, font_size=font_size, bold=bold,
            halign="left", valign="top", size_hint_y=None,
        )
        widget.bind(
            width=lambda item, value: setattr(item, "text_size", (value, None)),
            texture_size=lambda item, value: setattr(item, "height", value[1] + dp(4)),
        )
        content.add_widget(widget)
        return widget

    label("NUCLEAR FISSION", "22sp", True)
    back = Button(text="Back to dashboard", size_hint_y=None, height=dp(48))
    back.bind(on_release=go_back)
    content.add_widget(back)
    label(LESSON)

    label("From heat to electricity", "20sp", True)
    stage = label("")
    step = Button(text="Next step", size_hint_y=None, height=dp(48))
    content.add_widget(step)
    current = 0

    def show_stage(*_):
        name, explanation = FLOW[current]
        stage.text = f"{current + 1} of {len(FLOW)} · {name}\n{explanation}"
        step.text = "Start again" if current == len(FLOW) - 1 else "Next step"

    def next_stage(*_):
        nonlocal current
        current = (current + 1) % len(FLOW)
        show_stage()

    step.bind(on_release=next_stage)
    show_stage()
    label("Electricity simulator", "20sp", True)
    efficiency_label = label("")
    efficiency = Slider(min=20, max=50, step=1, value=33,
                        size_hint_y=None, height=dp(48))
    content.add_widget(efficiency)
    time_label = label("")
    duration = Slider(min=1, max=24, step=1, value=6,
                      size_hint_y=None, height=dp(48))
    content.add_widget(duration)
    result = label("", "18sp", True)
    label("MW measures power. MWh measures energy over time.", "15sp")
    label("Case study: Chornobyl Reactor 4", "20sp", True)
    label(CASE)
    label("Sources: EIA (Nuclear power plants) and EBRD (Making Chornobyl safe).", "14sp")

    def update(*_):
        percent = int(efficiency.value)
        hours = int(duration.value)
        power, energy, remaining_heat = electricity(percent, hours)
        efficiency_label.text = f"Conversion efficiency: {percent}%"
        time_label.text = f"Time running: {hours} h"
        result.text = (
            f"Electric power: {power:g} MW\n"
            f"Electricity generated: {energy:g} MWh\n"
            f"Heat not converted: {remaining_heat:g} MWh"
        )

    efficiency.bind(value=update)
    duration.bind(value=update)
    update()
    return screen


import math

from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider


CS137_HALF_LIFE_YEARS = 30.05


def make_decay_clock_screen(go_back):
    screen = Screen(name="decay_clock_lab")

    root = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(8)
    )

    scroll = ScrollView()
    content = BoxLayout(
        orientation="vertical",
        spacing=dp(10),
        size_hint_y=None
    )
    content.bind(minimum_height=content.setter("height"))

    def add_label(text, height=dp(65), font_size="16sp"):
        label = Label(
            text=text,
            size_hint_y=None,
            height=height,
            font_size=font_size,
            halign="left",
            valign="top"
        )

        label.bind(
            size=lambda obj, size: setattr(
                obj, "text_size", (size[0] - dp(12), None)
            ),
            texture_size=lambda obj, size: setattr(
                obj, "height", max(height, size[1] + dp(16))
            )
        )

        content.add_widget(label)
        return label

    def add_heading(text):
        add_label(text, dp(48), "20sp")

    add_heading("THE DECAY CLOCK")
    add_label(
        "Time, Entropy and Finite Systems 1.0\n"
        "An interactive exploration of radioactive decay and time."
    )

    add_heading("1. Caesium-137 radioactive clock")
    add_label(
        "Caesium-137 (Cs-137) has a half-life of approximately "
        "30.05 years. A half-life is the time taken for half of "
        "a large radioactive sample's original nuclei to decay."
    )

    add_heading("2. Interactive decay simulator")

    add_label("Starting quantity: 1,000 relative units")
    add_label(
        "Move the slider to change elapsed time, measured in "
        "half-lives."
    )

    half_life_slider = Slider(
        min=0,
        max=10,
        value=0,
        step=0.1,
        size_hint_y=None,
        height=dp(45)
    )
    content.add_widget(half_life_slider)

    result_label = add_label("", dp(115), "17sp")

    def update_simulation(instance, value):
        half_lives = float(value)
        years = half_lives * CS137_HALF_LIFE_YEARS
        remaining = 1000 * math.pow(0.5, half_lives)
        percentage = math.pow(0.5, half_lives) * 100

        result_label.text = (
            f"Elapsed half-lives: {half_lives:.1f}\n"
            f"Elapsed time: {years:.2f} years\n"
            f"Remaining quantity: {remaining:.2f} units\n"
            f"Remaining percentage: {percentage:.4f}%"
        )

    half_life_slider.bind(value=update_simulation)
    update_simulation(half_life_slider, 0)

    add_heading("3. The mathematics of decay")
    add_label(
        "The exponential decay equation is:\n\n"
        "N(t) = N₀ × (1/2)^(t / T)\n\n"
        "N₀ = starting quantity\n"
        "t = elapsed time\n"
        "T = half-life (30.05 years for Cs-137)"
    )

    add_heading("4. Entropy and finite systems")
    add_label(
        "A finite physical system can change. Its particles "
        "interact, energy is transferred, and its state evolves.\n\n"
        "Entropy is a measure associated with the number of "
        "microscopic arrangements compatible with a system's "
        "macroscopic state. The second law describes the "
        "statistical tendency for total entropy to increase "
        "in an isolated system."
    )

    add_heading("5. Does time describe change?")
    add_label(
        "A question for scientific and philosophical discussion:\n\n"
        "If nothing in a system changes, how would we measure "
        "the passage of time?\n\n"
        "Does time describe change, rather than exist as "
        "something independent of change?\n\n"
        "This is a philosophical question, not an established "
        "conclusion of physics."
    )

    add_heading("6. Two different caesium applications")
    add_label(
        "Cs-137 decay is useful for studying radioactive decay "
        "over long periods.\n\n"
        "Modern atomic timekeeping uses the frequency of a "
        "specific transition in caesium-133 (Cs-133), not "
        "the radioactive decay of Cs-137.\n\n"
        "The SI second is defined using 9,192,631,770 periods "
        "of that Cs-133 radiation."
    )

    add_heading("7. Scientific safety and accuracy")
    add_label(
        "This is a mathematical educational simulation using "
        "relative quantities. It does not measure radiation "
        "or represent a real radioactive source.\n\n"
        "Individual radioactive decays are random. The "
        "exponential law describes the statistical behaviour "
        "of large populations of nuclei."
    )

    add_heading("STARCORE learning principle")
    add_label(
        "Knowledge without financial barriers.\n"
        "Never sacrifice honesty, accessibility or educational "
        "value for commercial gain."
    )

    scroll.add_widget(content)
    root.add_widget(scroll)

    back_button = Button(
        text="BACK TO SPACE HUB",
        size_hint_y=None,
        height=dp(50)
    )
    back_button.bind(on_release=lambda instance: go_back())
    root.add_widget(back_button)

    screen.add_widget(root)
    return screen

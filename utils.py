import datetime
import math

##### Constants #####

SUNRISE_TIME_STR = "05:30"  # Time sunrise starts
SUNRISE_LENGTH = 45 * 60  # s

SUNSET_TIME_STR = "21:30"  # Time sunset starts
SUNSET_LENGTH = 45 * 60  # s

K_MIN = 1667
K_MAX = 5500
ALPHA = 3.5

BETA = 1


def parse_to_seconds(time_str: str) -> int:
    dt = datetime.datetime.strptime(time_str, "%H:%M")
    return dt.hour * 3600 + dt.minute * 60


SUNRISE_TIME = parse_to_seconds(SUNRISE_TIME_STR)
SUNSET_TIME = parse_to_seconds(SUNSET_TIME_STR)

SOLAR_NOON = (SUNRISE_TIME + SUNSET_TIME) / 2


def time_to_t():
    now = datetime.datetime.now()
    midnight = datetime.datetime.combine(now.date(), datetime.time())
    seconds = int((now - midnight).total_seconds())
    return max(0, seconds)


def k_to_cie(k: float) -> tuple[float, float, int]:
    """Convert correlated color temperature (1667 K to 25000 K) to CIE 1931 (x, y)."""
    if 1667 <= k < 4000:
        x = (
            -0.2661239e9 / k**3
            - 0.2343580e6 / k**2
            + 0.8776956e3 / k
            + 0.179910
        )
        if k <= 2222:
            y = (
                -1.1063814 * x**3
                - 1.34811020 * x**2
                + 2.18555832 * x
                - 0.20219683
            )
        else:
            y = (
                -0.9549476 * x**3
                - 1.37418593 * x**2
                + 2.09137015 * x
                - 0.16748867
            )
    elif 4000 <= k <= 25000:
        x = (
            -3.0258469e9 / k**3
            + 2.1070379e6 / k**2
            + 0.2226347e3 / k
            + 0.240390
        )
        y = (
            3.0817580 * x**3
            - 5.87338670 * x**2
            + 3.75112997 * x
            - 0.37001483
        )
    else:
        raise ValueError("Color temperature k must be between 1667 K and 25000 K.")

    return (x, y, 0)


def t_to_sunrise_k():
    t = time_to_t()
    k = K_MIN + (K_MAX - K_MIN) * (
        1.0 - math.exp(-ALPHA * ((t - SUNRISE_TIME) / SUNRISE_LENGTH))
    ) / (1.0 - math.exp(-ALPHA))
    return max(K_MIN, min(K_MAX, k))


def t_to_sunset_k(t=None):
    if t is None:
        t = time_to_t()
    k = K_MIN + (K_MAX - K_MIN) * (
        1.0 - math.exp(-ALPHA * ((SUNSET_TIME - t) / SUNSET_LENGTH))
    ) / (1.0 - math.exp(-ALPHA))
    return max(K_MIN, min(K_MAX, k))


def t_to_sunrise_brightness():
    t = time_to_t()
    l = BETA * (101 / BETA) ** ((t - SUNRISE_TIME) / SUNRISE_LENGTH) - BETA
    return max(0, min(100, l))


def t_to_sunset_brightness():
    t = time_to_t()
    l = BETA * (101 / BETA) ** ((SUNSET_TIME - t) / SUNSET_LENGTH) - BETA
    return max(0, min(100, l))


##### Getters #####
def get_nightlight_color(l: float):
    """Return the color for nightlight mode. Warmer light the darker the light is."""
    brightness = max(0, min(25, l))
    temperature = K_MIN + (4000 - K_MIN) * (brightness / 25)
    return k_to_cie(temperature)


def get_sunrise_color():
    """Return the color for sunrise mode."""
    t = time_to_t()
    if t <= SOLAR_NOON:
        temp = t_to_sunrise_k()
    else:
        temp = t_to_sunset_k()

    return k_to_cie(temp)


def get_sunrise_brightness():
    """Return the brightness for sunrise mode."""
    t = time_to_t()

    if t <= SOLAR_NOON:
        return t_to_sunrise_brightness()
    return t_to_sunset_brightness()



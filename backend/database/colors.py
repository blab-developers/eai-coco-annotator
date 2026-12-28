import colorsys
import random


def random_color():
    """A random, fully saturated `#rrggbb` colour."""
    channels = colorsys.hls_to_rgb(random.random(), 0.5, 1.0)
    return "#" + "".join(f"{round(channel * 255):02x}" for channel in channels)

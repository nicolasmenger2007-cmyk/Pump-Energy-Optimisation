"""SI units internally. Public flow rates in cubic metres per hour."""
from math import pi, log10, isfinite

G = 9.81
RHO = 998
MU = 0.001


def friction(re, roughness):
    """Darcy factor with linear interpolation through transition."""
    if re <= 2300:
        return 64 / re

    def turbulent(r):
        return (-1.8 * log10((roughness / 3.7)**1.11 + 6.9 / r))**-2

    if re >= 4000:
        return turbulent(re)
    return 64/2300 + (turbulent(4000) - 64/2300) * (re-2300)/1700


def system(q, diameter, length, lift, rough=0.045, K=4):
    """Diameter and absolute roughness in mm, length and lift in m."""
    if not all(map(isfinite, (q, diameter, length, lift, rough, K))):
        raise ValueError("Inputs must be finite.")
    if min(q, length, lift, rough, K) < 0 or diameter <= 0 or rough >= diameter:
        raise ValueError("Check pipe dimensions, flow, losses and lift.")
    if q == 0:
        return lift
    d = diameter / 1000
    velocity = 4 * q / (3600 * pi * d**2)
    re = RHO * velocity * d / MU
    f = friction(re, rough / diameter)
    return lift + (f * length / d + K) * velocity**2 / (2*G)


def pump(q, speed):
    # Synthetic reference pump, scaled using the affinity laws.
    return 36 * speed**2 - 0.02 * q**2


def operating_point(speed, **pipe):
    if not 0 < speed <= 1:
        raise ValueError("Speed fraction must be in (0, 1].")
    if pump(0, speed) <= system(0, **pipe):
        return 0.0
    low, high = 0, speed * (36/0.02)**0.5
    for _ in range(55):
        q = (low + high) / 2
        if pump(q, speed) > system(q, **pipe):
            low = q
        else:
            high = q
    return (low + high)/2


def compare(target=18, diameter=65, length=150, lift=8, hours=3000, tariff=0.25):
    if not all(map(isfinite, (target, hours, tariff))) or target <= 0 or min(hours, tariff) < 0:
        raise ValueError("Check target, hours and tariff.")
    pipe = dict(diameter=diameter, length=length, lift=lift)
    head = system(target, **pipe)
    full = pump(target, 1)
    if full < head:
        raise ValueError(f"Full speed delivers only {operating_point(1, **pipe):.2f} m³/h.")
    # Minimum speed that meets the target, with no extra valve resistance.
    speed = ((head + 0.02*target**2)/36)**0.5
    factor = RHO * G * target / 3600 / 1000 / 0.70
    valve_kw = factor * full
    drive_kw = factor * head / 0.96
    saving = (valve_kw-drive_kw)*hours
    return dict(head=head, full=full, speed=speed, valve_kw=valve_kw,
                drive_kw=drive_kw, kwh=saving, saving=saving*tariff)

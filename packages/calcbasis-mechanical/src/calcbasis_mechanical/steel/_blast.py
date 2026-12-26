"""Response to a triangular blast pulse, and the source shared by the blast design calculations."""

from __future__ import annotations

from math import atan, cos, floor, hypot, pi, sin, sqrt

from calcbasis import CalcError, Source


def blast_manual(section: str, note: str = "") -> Source:
    return Source(
        title="UFC 3-340-02, Structures to Resist the Effects of Accidental Explosions (5 December 2008)",
        publisher="US Department of Defense",
        url="https://www.wbdg.org/FFC/DOD/UFC/ARCHIVES/ufc_3_340_02.pdf",
        license_status="public_domain",
        section=section,
        note=("Approved for public release; distribution unlimited. Read on 2026-12-23. " + note).strip(),
    )


def _root(function, low: float, high: float) -> float:
    """Root of a function that is negative at low and positive at high."""
    for _ in range(200):
        middle = 0.5 * (low + high)
        if function(middle) < 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def peak_response(load_ratio: float, duration_ratio: float) -> dict:
    """Undamped elastic-plastic system under a load that jumps to its peak and falls linearly to zero.

    load_ratio = peak load over ultimate resistance; duration_ratio = duration over natural period.
    Inside, time is in radians of the elastic vibration and movement in units of the elastic limit.
    """
    force, end = load_ratio, 2.0 * pi * duration_ratio

    def loaded(t):
        return (
            force * (1.0 - cos(t) + sin(t) / end - t / end),
            force * (sin(t) + (cos(t) - 1.0) / end),
        )

    first_stop = 2.0 * atan(end)
    x_end, v_end = loaded(end)
    turn = min(first_stop, end)
    start = None  # time, movement and speed at yield
    if loaded(turn)[0] > 1.0:
        start = _root(lambda t: loaded(t)[0] - 1.0, 0.0, turn)
        speed = loaded(start)[1]
    elif first_stop <= end:
        peak, at = loaded(first_stop)[0], first_stop
    else:
        swing = hypot(x_end, v_end)
        if swing <= 1.0:
            peak, at = swing, end + atan(v_end / x_end) if x_end > 0.0 else end + pi / 2.0
        else:
            stop = atan(v_end / x_end)

            def free(t):
                return x_end * cos(t) + v_end * sin(t)

            after = _root(lambda t: free(t) - 1.0, 0.0, stop)
            start, speed = end + after, v_end * cos(after) - x_end * sin(after)
    if start is not None:
        moved, now = 1.0, start
        peak = None
        if now < end:
            # Speed: speed + a s - b s^2 with s from yield
            a, b = force * (1.0 - now / end) - 1.0, force / (2.0 * end)
            stop = (a + sqrt(a * a + 4.0 * b * speed)) / (2.0 * b)
            s = min(stop, end - now)
            moved += speed * s + a * s * s / 2.0 - b * s**3 / 3.0
            if stop <= end - now:
                peak, at = moved, now + stop
            speed, now = speed + a * s - b * s * s, end
        if peak is None:
            at, peak = now + speed, moved + speed * speed / 2.0
    # Elastic rebound from the peak: resistance starts at min(1, peak) and swings about the load that is left
    held = min(1.0, peak)
    rebound = held
    if at < end:
        left, rate = held - force * (1.0 - at / end), force / end
        rest = end - at
        value = left * cos(rest) + rate * sin(rest)
        rebound = hypot(value, rate * cos(rest) - left * sin(rest) - rate)
        low = 2.0 * (pi - atan(left / rate))
        if rest >= low:
            t = low + 2.0 * pi * floor((rest - low) / (2.0 * pi))
            rebound = max(rebound, -(force * (1.0 - (at + t) / end) + left * cos(t) + rate * sin(t)))
    return {
        "ductility": peak,
        "peak_time": at / (2.0 * pi),
        "yield_time": None if start is None else start / (2.0 * pi),
        "rebound": rebound,
    }


def respond(calc_id: str, load_ratio: float, duration_ratio: float) -> dict:
    """Peak response, refused where the simple model has no meaning."""
    if duration_ratio > 200.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the load lasts {duration_ratio:.3g} natural periods, which is a sustained load. No result is returned.",
            hint="Enter the duration of the blast pulse in milliseconds, or design for a static load.",
        )
    result = peak_response(load_ratio, duration_ratio)
    if result["ductility"] > 100.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the movement would be more than 100 times the elastic one, so the member fails. No result is returned.",
            hint="Choose a stronger member, a shorter span or a smaller spacing.",
        )
    return result


def average_factor(yield_strength: float, given: float | None) -> float:
    """Average over minimum yield strength: 1.1 up to 50 ksi (345 MPa, with room for rounding), 1.0 above."""
    if given is not None:
        return given
    return 1.1 if yield_strength < 345.5 else 1.0


KSI = 6.894757293168361  # MPa
# Greatest half width over thickness of a rolled flange, by yield strength in ksi (Section 5-24)
_FLANGE = ((36.0, 8.5), (42.0, 8.0), (45.0, 7.4), (50.0, 7.0), (55.0, 6.6), (60.0, 6.3), (65.0, 6.0))


def flange_limit(calc_id: str, yield_strength: float) -> float:
    """Greatest half width over thickness of a flange in plastic design, for a yield strength in MPa."""
    strength = round(yield_strength / KSI, 2)
    if strength <= _FLANGE[0][0]:
        return _FLANGE[0][1]
    for (low, first), (high, second) in zip(_FLANGE, _FLANGE[1:], strict=False):
        if strength <= high:
            return first + (second - first) * (strength - low) / (high - low)
    raise CalcError(
        "out_of_scope",
        f"{calc_id}: the yield strength is above 65 ksi (448 MPa). No result is returned.",
        hint="The manual gives flange limits for plastic design only up to this strength.",
    )


def axial_stress(strength: float, modulus: float, slenderness: float) -> float:
    """Allowable buckling stress by equation 5-43 with the dynamic strength, 1/8 in the last term."""
    ratio = slenderness / sqrt(2.0 * pi**2 * modulus / strength)
    return (1.0 - ratio**2 / 2.0) * strength / (5.0 / 3.0 + 3.0 * ratio / 8.0 - ratio**3 / 8.0)

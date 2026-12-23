"""mechanical/G-7649 — HL-93 live load on a continuous girder by influence lines, after the FHWA superstructure manual 3.4.3 and 4.4.3."""

from __future__ import annotations

from itertools import pairwise
from math import copysign, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7649"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KIP, _FT = 4.4482216152605, 0.3048
_LANE = 0.64 * _KIP / _FT
_NEAR, _FAR, _HEADWAY = 14.0 * _FT, 30.0 * _FT, 50.0 * _FT
_CAB = ((8.0 * _KIP, 0.0), (32.0 * _KIP, _NEAR))
_REAR = ((32.0 * _KIP, 0.0),)


def _truck(rear):
    return (*_CAB, (32.0 * _KIP, _NEAR + rear))


def _support_moments(spans, right):
    """Moments over the supports from the three-moment equations with the given right-hand sides."""
    size = len(spans) - 1
    diagonal = [2.0 * (spans[i] + spans[i + 1]) for i in range(size)]
    values = list(right)
    for i in range(1, size):
        part = spans[i] / diagonal[i - 1]
        diagonal[i] -= part * spans[i]
        values[i] -= part * values[i - 1]
    for i in reversed(range(size)):
        if i + 1 < size:
            values[i] -= spans[i + 1] * values[i + 1]
        values[i] /= diagonal[i]
    return [0.0, *values, 0.0]


def _line(spans, weights, simple):
    """Influence line as cubics (from, to, origin, coefficients).

    weights: share of each support moment in the effect. simple: parts of the simple spans.
    """
    share = _support_moments(spans, weights[1:-1])
    pieces, start = [], 0.0
    for k, span in enumerate(spans):
        left, right = share[k], share[k + 1]
        bend = (-(2.0 * left + right) * span, 3.0 * left, (right - left) / span)
        for a, b, c0, c1 in simple.get(k, ((0.0, span, 0.0, 0.0),)):
            if b > a:
                pieces.append((start + a, start + b, start, (c0, c1 + bend[0], bend[1], bend[2])))
        start += span
    return pieces


def _value(c, t):
    return c[0] + t * (c[1] + t * (c[2] + t * c[3]))


def _turns(c, low, high):
    """Places between low and high where the cubic has a horizontal tangent."""
    p, q, r = 3.0 * c[3], 2.0 * c[2], c[1]
    scale = max(abs(p) * high * high, abs(q) * high, abs(r), 1e-300)
    roots = []
    if abs(p) * high * high > 1e-12 * scale:
        root = q * q - 4.0 * p * r
        if root >= 0.0:
            half = -0.5 * (q + copysign(sqrt(root), q))
            roots = [half / p] + ([r / half] if half else [])
    elif q:
        roots = [-r / q]
    return sorted(t for t in roots if low < t < high)


def _one_sign(pieces, sign):
    """The parts of the line with the wanted sign, made positive."""
    parts = []
    for low, high, origin, c in pieces:
        marks = [low - origin, *_turns(c, low - origin, high - origin), high - origin]
        cuts = list(marks)
        for a, b in pairwise(marks):
            # the cubic runs one way between the marks, so there is at most one zero
            if _value(c, a) * _value(c, b) < 0.0:
                for _ in range(80):
                    middle = 0.5 * (a + b)
                    if _value(c, middle) * _value(c, a) > 0.0:
                        a = middle
                    else:
                        b = middle
                cuts.append(0.5 * (a + b))
        for a, b in pairwise(sorted(cuts)):
            if sign * _value(c, 0.5 * (a + b)) > 0.0:
                parts.append((origin + a, origin + b, origin, tuple(sign * x for x in c)))
    return parts


def _area(parts):
    return sum(
        sum(x * ((b - o) ** (i + 1) - (a - o) ** (i + 1)) / (i + 1) for i, x in enumerate(c)) for a, b, o, c in parts
    )


def _whole(pieces):
    """Area of the whole line, exactly zero where the two signs cancel."""
    areas = [_area([p]) for p in pieces]
    total = sum(areas)
    return total if abs(total) > 1e-12 * sum(map(abs, areas)) else 0.0


def _peaks(axles, parts):
    """Places of the group and its effect, wherever the effect can have a peak."""
    edges = sorted({e - offset for a, b, _, _ in parts for e in (a, b) for _, offset in axles})
    found = [(0.0, 0.0)]
    for low, high in pairwise(edges):
        if high - low < 1e-9:
            continue
        total = [0.0, 0.0, 0.0, 0.0]
        for load, offset in axles:
            middle = 0.5 * (low + high) + offset
            for a, b, origin, c in parts:
                if a <= middle <= b:
                    t = low + offset - origin
                    total[0] += load * _value(c, t)
                    total[1] += load * (c[1] + t * (2.0 * c[2] + 3.0 * t * c[3]))
                    total[2] += load * (c[2] + 3.0 * t * c[3])
                    total[3] += load * c[3]
                    break
        for t in (0.0, *_turns(total, 0.0, high - low), high - low):
            found.append((low + t, _value(total, t)))
    return found


def _apart(first, second, least, most):
    """Largest sum of two peaks whose distance lies between the limits."""
    return max((f + s for x, f in first for y, s in second if least <= y - x <= most), default=0.0)


def _directions(axles):
    return axles, tuple((p, -o) for p, o in axles)


def _rigid(axles, parts):
    return max(value for a in _directions(axles) for _, value in _peaks(a, parts))


def _one_truck(parts):
    """The design truck with its rear axle 14 to 30 ft behind the middle one, in both directions."""
    best = max(_rigid(_truck(_NEAR), parts), _rigid(_truck(_FAR), parts))
    rear = _peaks(_REAR, parts)
    cab, turned = (_peaks(a, parts) for a in _directions(_CAB))
    best = max(best, _apart(cab, rear, 2.0 * _NEAR, _NEAR + _FAR))
    return max(best, _apart(rear, turned, 2.0 * _NEAR, _NEAR + _FAR))


def _two_trucks(parts):
    """Two short trucks that follow each other with 50 ft or more between them."""
    truck = _truck(_NEAR)
    shift = 2.0 * _NEAR + _HEADWAY
    best = _rigid((*truck, *((p, o + shift) for p, o in truck)), parts)
    for a in _directions(truck):
        peaks = _peaks(a, parts)
        best = max(best, _apart(peaks, peaks, shift, 1e9))
    return best


def _formula(v, ctx):
    spans = [row["length"] for row in v["spans"]]
    total, place = sum(spans), v["section"]
    if place > total * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the section lies beyond the last support. No result is returned.",
            hint="Measure section from the first support.",
        )
    count = len(spans)
    span, start = 0, 0.0
    while span < count - 1 and place >= start + spans[span] - 1e-6:
        start += spans[span]
        span += 1
    length = spans[span]
    c = min(max(place - start, 0.0), length)
    support = span if c < 1e-6 else count if length - c < 1e-6 else None
    weights = [0.0] * (count + 1)
    weights[span], weights[span + 1] = 1.0 - c / length, c / length
    moment = _line(spans, weights, {span: ((0.0, c, 0.0, 1.0 - c / length), (c, length, c, -c / length))})
    weights = [0.0] * (count + 1)
    weights[span], weights[span + 1] = -1.0 / length, 1.0 / length
    shear = _line(spans, weights, {span: ((0.0, c, 0.0, -1.0 / length), (c, length, 1.0, -1.0 / length))})
    impact = 1.0 + v["dynamic_allowance"]
    fatigue = (*_CAB, (32.0 * _KIP, _NEAR + _FAR))
    allowance = 1.0 + v["fatigue_allowance"]

    def largest(line, sign, pair):
        parts = _one_sign(line, sign)
        if not parts:
            return 0.0, 0.0, 0.0, 0.0
        lane = _LANE * _area(parts)
        vehicle = impact * max(_one_truck(parts), _rigid(((25.0 * _KIP, 0.0), (25.0 * _KIP, 4.0 * _FT)), parts))
        effect = lane + vehicle
        if pair:
            effect = max(effect, 0.9 * (lane + impact * _two_trucks(parts)))
        return effect, vehicle, lane, allowance * _rigid(fatigue, parts)

    uniform = _whole(moment)
    hogging = uniform < 0.0
    high = largest(moment, 1.0, False)
    low = largest(moment, -1.0, hogging)
    up = largest(shear, 1.0, False)
    down = largest(shear, -1.0, False)
    out = {
        "moment_max": high[0],
        "moment_min": 0.0 - low[0],
        "shear_max": up[0],
        "shear_min": 0.0 - down[0],
        "fatigue_moment_range": high[3] + low[3],
        "fatigue_shear_range": up[3] + down[3],
        "vehicle_moment_max": high[1],
        "vehicle_moment_min": 0.0 - low[1],
        "lane_moment_max": high[2],
        "lane_moment_min": 0.0 - low[2],
    }
    if support is not None:
        # the reaction is the jump of the shear at the support
        weights, simple = [0.0] * (count + 1), {}
        if support > 0:
            before = spans[support - 1]
            weights[support - 1] += 1.0 / before
            weights[support] -= 1.0 / before
            simple[support - 1] = ((0.0, before, 0.0, 1.0 / before),)
        if support < count:
            after = spans[support]
            weights[support] -= 1.0 / after
            weights[support + 1] += 1.0 / after
            simple[support] = ((0.0, after, 1.0, -1.0 / after),)
        reaction = _line(spans, weights, simple)
        out["reaction_max"] = largest(reaction, 1.0, 0 < support < count)[0]
        out["reaction_min"] = 0.0 - largest(reaction, -1.0, False)[0]
    if v["uniform_load"] is not None:
        out["uniform_moment"] = v["uniform_load"] * uniform
        out["uniform_shear"] = v["uniform_load"] * _whole(shear)
        if support is not None:
            out["uniform_reaction"] = v["uniform_load"] * _whole(reaction)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="HL-93 live load on a continuous bridge girder: moment, shear and reaction at a section (AASHTO LRFD)",
        version="1.0.0",
        summary="Largest and smallest moment, shear and support reaction at any section of a girder over 1 to 6 spans, from influence lines: design truck with variable axle spacing, tandem, lane load, two trucks over the piers and the fatigue truck.",
        keywords=(
            "HL-93 continuous girder live load moment envelope",
            "influence line continuous bridge girder truck lane",
            "negative moment over pier two trucks 90 percent",
            "continuous bridge pier reaction live load",
            "fatigue truck shear range continuous span",
            "HL-93 连续梁 活载 弯矩 影响线",
            "连续梁桥 中支点 负弯矩 双车",
            "桥墩 支座反力 活载 连续钢梁",
        ),
        inputs=(
            Param(
                "spans",
                "Spans from left to right.",
                kind="table",
                symbol="L",
                fields=(Param("length", "Length of the span.", unit="m", symbol="L_i", hard_max=300.0, **_POS),),
                min_rows=1,
                max_rows=6,
            ),
            Param(
                "section",
                "Distance of the section from the first support. At a pier the reaction is also given.",
                unit="m",
                symbol="x",
                hard_min=0.0,
            ),
            Param(
                "dynamic_allowance",
                "Dynamic load allowance on truck and tandem.",
                unit="1",
                symbol="IM",
                hard_min=0.0,
                hard_max=1.0,
                default=0.33,
                default_reason="AASHTO LRFD for all limit states but fatigue.",
            ),
            Param(
                "fatigue_allowance",
                "Dynamic load allowance on the fatigue truck.",
                unit="1",
                symbol="IM_f",
                hard_min=0.0,
                hard_max=1.0,
                default=0.15,
                default_reason="AASHTO LRFD for fatigue.",
            ),
            Param(
                "uniform_load",
                "Permanent load over all spans, for its moment, shear and reaction.",
                unit="kN/m",
                symbol="w",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("moment_max", "Largest live load moment of one lane, sagging positive.", "kN*m", "M_max"),
            Output("moment_min", "Smallest live load moment of one lane, hogging negative.", "kN*m", "M_min"),
            Output("shear_max", "Largest live load shear of one lane. At a pier, just right of it.", "kN", "V_max"),
            Output("shear_min", "Smallest live load shear of one lane.", "kN", "V_min"),
            Output("reaction_max", "Largest live load reaction of one lane.", "kN", "R_max"),
            Output("reaction_min", "Smallest live load reaction of one lane, negative for uplift.", "kN", "R_min"),
            Output(
                "fatigue_moment_range", "Moment range from the fatigue truck, without load factor.", "kN*m", "M_fat"
            ),
            Output("fatigue_shear_range", "Shear range from the fatigue truck, without load factor.", "kN", "V_fat"),
            Output("uniform_moment", "Moment from the permanent load.", "kN*m", "M_w"),
            Output("uniform_shear", "Shear from the permanent load.", "kN", "V_w"),
            Output("uniform_reaction", "Reaction from the permanent load.", "kN", "R_w"),
            Output(
                "vehicle_moment_max",
                "Largest moment from one truck or tandem, with dynamic allowance.",
                "kN*m",
                "M_t,max",
                intermediate=True,
            ),
            Output(
                "vehicle_moment_min",
                "Smallest moment from one truck or tandem, with dynamic allowance.",
                "kN*m",
                "M_t,min",
                intermediate=True,
            ),
            Output("lane_moment_max", "Largest moment from the lane load.", "kN*m", "M_l,max", intermediate=True),
            Output("lane_moment_min", "Smallest moment from the lane load.", "kN*m", "M_l,min", intermediate=True),
        ),
        formulas=(
            "M_max = (1 + IM)·max(ΣP_i·y_i) + w_l·∫y dx, with y > 0 only",
            "Truck: 35.6, 142.3 and 142.3 kN (8, 32, 32 kip), 4.27 m (14 ft) and 4.27 to 9.14 m apart",
            "Tandem: two axles of 111.2 kN (25 kip), 1.22 m (4 ft) apart",
            "Lane load: w_l = 9.34 kN/m (0.64 kip/ft)",
            "Hogging and pier reactions: also 0.9·[(1 + IM)·two trucks + lane load]",
            "Two trucks: 15.24 m (50 ft) or more apart, axles 4.27 m apart",
            "Fatigue truck: axles 4.27 m and 9.14 m apart, no lane load",
            "y from the three-moment equations",
        ),
        assumptions=(
            "The girder has the same stiffness along its length and rigid supports.",
            "Axles and parts of the lane load that reduce the effect are left out. Trucks run in both directions.",
        ),
        limitations=(
            "The results are for one lane. Multiply by the live load distribution factor of the girder.",
            "A haunched or stepped girder draws more moment to the stiffer parts. Use a model with the real stiffness for the final design.",
            "The two trucks count for hogging only where a uniform load on all spans gives a hogging moment.",
            "The fatigue range uses the worst truck direction for each sign, which is slightly high for one passage.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "3.4.2, 3.4.3.1 (pages 3.13 to 3.15), 3.4.4 and 4.4.3.1 (pages 4.51 to 4.62)",
                "The two-span example gives 1,838 kip-ft and 37.5 kip with straight lines between tenth points.",
            ),
        ),
        related=(
            "mechanical/G-7613",
            "mechanical/G-7611",
        ),
        formula=_formula,
    )
)

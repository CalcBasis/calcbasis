"""mechanical/G-7613 — HL-93 live load on a simple span, AASHTO LRFD 3.6.1.2 with the axle loads from the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7613"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KIP, _FT = 4.4482216152605, 0.3048
_TRUCK = ((8.0 * _KIP, 0.0), (32.0 * _KIP, 14.0 * _FT), (32.0 * _KIP, 28.0 * _FT))
_TANDEM = ((25.0 * _KIP, 0.0), (25.0 * _KIP, 4.0 * _FT))
_FATIGUE = ((8.0 * _KIP, 0.0), (32.0 * _KIP, 14.0 * _FT), (32.0 * _KIP, 44.0 * _FT))
_LANE = 0.64 * _KIP / _FT


def _moment(axles, place, section, span, lane):
    """Moment at the section with the first axle at place. Axles off the span do not count."""
    total = 0.5 * lane * section * (span - section)
    for load, offset in axles:
        x = place + offset
        if 0.0 <= x <= span:
            total += load * min(x, section) * (span - max(x, section)) / span
    return total


def _largest(axles, span, lane):
    """Largest moment anywhere: for each group of axles on the span, the best place of each axle in closed form."""
    best = (0.0, 0.5 * span)
    for first in range(len(axles)):
        for last in range(first, len(axles)):
            group = axles[first : last + 1]
            weight = sum(p for p, _ in group)
            for _, own in group:
                # with the axle at x, M(x) = x·Σp(L − x − d)/L − Σp·max(−d, 0) + w·x·(L − x)/2
                pull = sum(p * (span - (o - own)) for p, o in group) / span + 0.5 * lane * span
                x = min(max(pull / (2.0 * (weight / span + 0.5 * lane)), 0.0), span)
                best = max(best, (_moment(axles, x - own, x, span, lane), x))
    return best


def _at(axles, section, span, lane):
    turned = tuple((p, -o) for p, o in axles)
    return max(_moment(a, section - own, section, span, lane) for a in (axles, turned) for _, own in a)


def _shear(axles, section, span, lane):
    """Largest shear at the section: heaviest axles just beyond it, the lane load on the longer side."""
    near = min(section, span - section)
    best = 0.0
    turned = tuple((p, axles[-1][1] - o) for p, o in reversed(axles))
    for a in (axles, turned):
        for _, own in a:
            places = [(p, near + o - own) for p, o in a if o >= own]
            best = max(best, sum(p * max(span - x, 0.0) / span for p, x in places))
    return best + 0.5 * lane * (span - near) ** 2 / span


def _formula(v, ctx):
    span = v["span"]
    impact = 1.0 + v["dynamic_allowance"]
    truck = tuple((p * impact, o) for p, o in _TRUCK)
    tandem = tuple((p * impact, o) for p, o in _TANDEM)
    truck_moment, truck_place = _largest(truck, span, _LANE)
    tandem_moment, tandem_place = _largest(tandem, span, _LANE)
    fatigue = tuple((p * (1.0 + v["fatigue_allowance"]), o) for p, o in _FATIGUE)
    out = {
        "moment": max(truck_moment, tandem_moment),
        "shear": max(_shear(truck, 0.0, span, _LANE), _shear(tandem, 0.0, span, _LANE)),
        "moment_position": truck_place if truck_moment >= tandem_moment else tandem_place,
        "truck_moment": truck_moment,
        "tandem_moment": tandem_moment,
        "lane_moment": _LANE * span**2 / 8.0,
        "fatigue_moment": _largest(fatigue, span, 0.0)[0],
    }
    x = v["section"]
    if x is not None:
        if x >= span:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the section lies outside the span. No result is returned.",
                hint="Enter a distance from the support below the span.",
            )
        out["section_moment"] = max(_at(truck, x, span, _LANE), _at(tandem, x, span, _LANE))
        out["section_shear"] = max(_shear(truck, x, span, _LANE), _shear(tandem, x, span, _LANE))
        out["section_fatigue_moment"] = _at(fatigue, x, span, 0.0)
    if v["moment_distribution"] is not None:
        out["girder_moment"] = v["moment_distribution"] * out["moment"]
    if v["shear_distribution"] is not None:
        out["girder_shear"] = v["shear_distribution"] * out["shear"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="HL-93 live load moment and shear of a simple span (AASHTO LRFD)",
        version="1.0.0",
        summary="Largest moment and shear of one lane from the design truck or tandem with the lane load and the dynamic allowance, with the fatigue truck, values at a chosen section and the share of one girder.",
        keywords=(
            "HL-93 live load moment simple span",
            "design truck tandem lane load AASHTO",
            "absolute maximum moment moving axles bridge",
            "fatigue truck moment range 30 ft axle",
            "HL-93 活载 简支梁 弯矩",
            "设计卡车 双轴 车道荷载 剪力",
            "美标 桥梁 车辆荷载 最大弯矩",
        ),
        inputs=(
            Param("span", "Span between the bearings.", unit="m", symbol="L", hard_max=200.0, **_POS),
            Param(
                "section",
                "Distance from the support to a section for extra values.",
                unit="m",
                symbol="x",
                required=False,
                **_POS,
            ),
            Param(
                "dynamic_allowance",
                "Dynamic load allowance on truck and tandem.",
                unit="1",
                symbol="IM",
                default=0.33,
                default_reason="AASHTO value for strength and service.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "fatigue_allowance",
                "Dynamic load allowance on the fatigue truck.",
                unit="1",
                symbol="IM_f",
                default=0.15,
                default_reason="AASHTO value for fatigue.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "moment_distribution",
                "Distribution factor for bending, for the moment of one girder.",
                unit="1",
                symbol="g_m",
                required=False,
                **_POS,
            ),
            Param(
                "shear_distribution",
                "Distribution factor for shear, for the shear of one girder.",
                unit="1",
                symbol="g_v",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("moment", "Largest moment of one lane, with the dynamic allowance.", "kN*m", "M"),
            Output("shear", "Largest shear of one lane at the support.", "kN", "V"),
            Output("girder_moment", "Largest moment of one girder.", "kN*m", "M_g"),
            Output("girder_shear", "Largest shear of one girder.", "kN", "V_g"),
            Output("section_moment", "Largest moment at the section.", "kN*m", "M_x"),
            Output("section_shear", "Largest shear at the section.", "kN", "V_x"),
            Output("fatigue_moment", "Largest moment of the fatigue truck.", "kN*m", "M_f"),
            Output("section_fatigue_moment", "Largest moment of the fatigue truck at the section.", "kN*m", "M_fx"),
            Output(
                "moment_position", "Distance of the largest moment from the support.", "m", "x_m", intermediate=True
            ),
            Output("truck_moment", "Moment from truck and lane load.", "kN*m", "M_tr", intermediate=True),
            Output("tandem_moment", "Moment from tandem and lane load.", "kN*m", "M_ta", intermediate=True),
            Output("lane_moment", "Moment from the lane load alone at mid-span.", "kN*m", "M_la", intermediate=True),
        ),
        formulas=(
            "Truck: 35.6, 142.3, 142.3 kN (8, 32, 32 kip), axles 4.27 m (14 ft) apart",
            "Tandem: 2 × 111.2 kN (25 kip), 1.22 m (4 ft) apart",
            "Lane load: w = 9.34 kN/m (0.64 kip/ft)",
            "M = max over places of (1 + IM)·M_axles + w·x·(L − x)/2",
            "Axles: M(x) = Σ P_i·min(x_i, x)·[L − max(x_i, x)]/L",
            "V = max of (1 + IM)·Σ P_i·(L − x_i)/L + w·(L − x)²/(2·L)",
            "Fatigue truck: rear axles 9.14 m (30 ft) apart, no lane load, IM = 15 %",
            "M_g = g_m·M, V_g = g_v·V",
        ),
        assumptions=(
            "The rear axles of the design truck stand 4.27 m apart, the worst case in a simple span.",
            "Axles that leave the span do not count.",
            "The load moves in either direction. Shears are absolute values.",
        ),
        limitations=(
            "Continuous spans need influence lines and the second truck near the piers.",
            "No load factors and no multiple presence factors are applied.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "i_girder",
                "6.2.1, 6.2.3 and 7.3 (axle loads, spacings, lane load and dynamic allowance)",
                "The moments and shears are plain statics.",
            ),
        ),
        related=(
            "mechanical/G-7611",
            "mechanical/G-7190",
            "mechanical/G-7195",
        ),
        formula=_formula,
    )
)

"""mechanical/V-6011 — wind and seismic loads on a horizontal vessel on two saddles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6011"

STATICS = Source(
    title="Statics of a horizontal vessel on two saddles under lateral loads; equivalent static wind and "
    "seismic forces",
    license_status="public_domain_theory",
    note="Wind force = design pressure × shape factor × projected area (D_e·L across the vessel, π·D_e²/4 "
    "along it); seismic force = coefficient × operating weight, acting at the vessel centre line. Across the "
    "vessel each saddle takes half the force and its base sees the overturning moment F·h/2; along the vessel "
    "the fixed saddle takes the whole force and the pair of saddles a vertical couple F·h/L. The procedure "
    "follows common practice (Moss, Pressure Vessel Design Manual; NB/T 47042), neither of which was read; "
    "the wind pressure, shape factor and seismic coefficient come from the loading code.",
)


def _formula(v, ctx):
    weight = v["operating_weight"]
    d, length, h, spacing, base = (
        v["effective_diameter"],
        v["overall_length"],
        v["centreline_height"],
        v["saddle_spacing"],
        v["saddle_base_width"],
    )
    pressure = v["wind_pressure"] * v["shape_factor"] / 1000.0  # kN/m²
    wind_t = pressure * d * length
    wind_l = pressure * math.pi / 4.0 * d * d
    seismic = v["seismic_coefficient"] * weight
    transverse = max(wind_t, seismic)
    longitudinal = max(wind_l, seismic)
    moment_t = transverse * h / 2.0  # per saddle
    edge = moment_t / base
    couple = longitudinal * h / spacing
    out = {
        "transverse_force": transverse,
        "longitudinal_force": longitudinal,
        "saddle_overturning_moment": moment_t,
        "minimum_edge_load": weight / 4.0 - edge,
        "maximum_edge_load": weight / 4.0 + edge,
        "fixed_saddle_moment": longitudinal * h,
        "longitudinal_load_change": couple,
        "transverse_wind_force": wind_t,
        "longitudinal_wind_force": wind_l,
        "seismic_force": seismic,
    }
    ctx.warn(
        "governing_loads",
        f"Across the vessel {'the earthquake' if seismic >= wind_t else 'wind'} governs; along it "
        f"{'the earthquake' if seismic >= wind_l else 'wind'} governs.",
    )
    if out["minimum_edge_load"] < 0.0:
        ctx.warn(
            "anchor_bolt_tension",
            f"One side of each saddle lifts ({out['minimum_edge_load']:.1f} kN): the anchor bolts are in tension.",
        )
    return out


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal vessel: wind and seismic loads on the saddles",
        version="1.0.0",
        summary=(
            "Equivalent static wind and earthquake forces on a horizontal vessel across and along its axis, "
            "the larger of the two in each direction, and what they do to the saddles: overturning moment, "
            "edge loads, moment at the fixed saddle and change of saddle load."
        ),
        keywords=(
            "horizontal vessel wind load",
            "seismic load saddles",
            "saddle overturning",
            "fixed saddle",
            "anchor bolts saddle",
            "卧式容器风载",
            "卧式容器地震载荷",
            "鞍座倾覆力矩",
            "固定鞍座",
            "地脚螺栓",
        ),
        inputs=(
            _positive("operating_weight", "Operating weight of the vessel and contents.", "kN", "W"),
            _positive(
                "effective_diameter",
                "Outside diameter including insulation and an allowance for piping and platforms.",
                "m",
                "D_e",
            ),
            _positive("overall_length", "Overall length exposed to the wind, heads included.", "m", "L_o"),
            _positive("centreline_height", "Height of the vessel centre line above the saddle base.", "m", "h"),
            _positive("saddle_spacing", "Distance between the two saddles.", "m", "L"),
            _positive(
                "saddle_base_width", "Width of the saddle base across the vessel, between anchor bolts.", "m", "b"
            ),
            Param(
                "wind_pressure",
                "Design wind pressure at the height of the vessel, from the loading code (gust and height "
                "factors included).",
                unit="Pa",
                symbol="q",
                hard_min=0.0,
            ),
            Param(
                "shape_factor",
                "Wind shape (force) coefficient of the vessel (about 0.7 to 0.8 for a cylinder in most codes). "
                "No default.",
                unit="1",
                symbol="C_f",
                hard_min=0.0,
                hard_max=2.5,
            ),
            Param(
                "seismic_coefficient",
                "Horizontal seismic force as a fraction of the operating weight, from the loading code.",
                unit="1",
                symbol="C_s",
                hard_min=0.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("transverse_force", "Governing horizontal force across the vessel.", "kN", "F_t"),
            Output("longitudinal_force", "Governing horizontal force along the vessel.", "kN", "F_l"),
            Output("saddle_overturning_moment", "Moment across the vessel at each saddle base.", "kN*m", "M_t"),
            Output(
                "minimum_edge_load", "Lowest load on one side of a saddle base (negative is uplift).", "kN", "E_min"
            ),
            Output("maximum_edge_load", "Highest load on one side of a saddle base.", "kN", "E_max"),
            Output("fixed_saddle_moment", "Moment along the vessel at the base of the fixed saddle.", "kN*m", "M_l"),
            Output("longitudinal_load_change", "Saddle load added to one saddle and taken from the other.", "kN", "ΔR"),
            Output("transverse_wind_force", "Wind force across the vessel.", "kN", "F_wt", intermediate=True),
            Output("longitudinal_wind_force", "Wind force along the vessel.", "kN", "F_wl", intermediate=True),
            Output("seismic_force", "Seismic force.", "kN", "F_e", intermediate=True),
        ),
        formulas=(
            "F_wt = q·C_f·D_e·L_o, F_wl = q·C_f·π·D_e²/4, F_e = C_s·W",
            "F_t = max(F_wt, F_e), F_l = max(F_wl, F_e)",
            "M_t = F_t·h/2, E = W/4 ± M_t/b",
            "M_l = F_l·h, ΔR = F_l·h/L",
        ),
        assumptions=(
            "Rigid vessel with its weight shared equally by the saddles; each saddle takes half the transverse "
            "force; the fixed saddle takes all the longitudinal force (the sliding saddle none).",
            "Wind and earthquake do not act together.",
        ),
        limitations=(
            "Vertical earthquake acceleration, friction at the sliding saddle (mechanical/V-6010) and pipe "
            "loads are not included.",
            "The saddle, its web and ribs, the anchor bolts and the shell stresses at the saddle are checked "
            "with these forces elsewhere.",
        ),
        sources=(STATICS,),
        related=("mechanical/V-6001", "mechanical/V-6010", "mechanical/V-6604", "mechanical/V-6104"),
        formula=_formula,
    )
)

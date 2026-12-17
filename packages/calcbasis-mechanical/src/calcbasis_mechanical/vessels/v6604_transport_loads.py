"""mechanical/V-6604 — transport of a horizontal vessel on two saddles: loads from accelerations."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6604"
G = 9.80665

STATICS = Source(
    title="Statics of a rigid body on two supports under inertia loads",
    license_status="public_domain",
    note="The transport accelerations act at the centre of gravity as fractions of g. Longitudinal: the force "
    "a_l·W at height h shifts W·a_l·h/L between the saddles. Transverse: the force a_t·W at height h is "
    "resisted on each saddle by its base of width b. Vertical: the weight varies by ±a_v. The acceleration "
    "factors depend on the mode of transport and the carrier's rules and are inputs.",
)


def _formula(v, ctx):
    w = v["mass"] * G / 1e3  # kN
    h, span, base = v["centre_of_gravity_height"], v["saddle_spacing"], v["saddle_base_width"]
    a_l, a_t, a_v = v["longitudinal_acceleration"], v["transverse_acceleration"], v["vertical_acceleration"]
    longitudinal, transverse = a_l * w, a_t * w
    shift = longitudinal * h / span
    heavy = w * (1.0 + a_v) / 2.0 + shift
    light = w * (1.0 - a_v) / 2.0 - shift
    # transverse: each saddle carries half the force; edge reactions on the base width
    overturning = transverse * h / 2.0
    edge_max = w * (1.0 + a_v) / 4.0 + overturning / base
    edge_min = w * (1.0 - a_v) / 4.0 - overturning / base
    out = {
        "longitudinal_force": longitudinal,
        "transverse_force": transverse,
        "maximum_saddle_load": heavy,
        "minimum_saddle_load": light,
        "maximum_edge_load": edge_max,
        "minimum_edge_load": edge_min,
    }
    if transverse > 0.0:
        out["overturning_stability"] = w * (1.0 - a_v) * base / 2.0 / (transverse * h)
    if light < 0.0:
        ctx.warn(
            "saddle_uplift_longitudinal", "One saddle lifts under the longitudinal acceleration; it must be held down."
        )
    if edge_min < 0.0:
        ctx.warn(
            "saddle_uplift_transverse",
            f"The transverse acceleration lifts one side of the saddles ({edge_min:.1f} kN): tie-downs must take "
            "this tension.",
        )
    return out


def _factor(name: str, text: str, symbol: str) -> Param:
    return Param(name, text + " As a fraction of g. No default.", unit="1", symbol=symbol, hard_min=0.0, hard_max=5.0)


def _length(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="m", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Transport loads on a horizontal vessel on two saddles",
        version="1.0.0",
        summary=(
            "Forces on the two transport saddles of a vessel from longitudinal, transverse and vertical "
            "accelerations: horizontal forces to lash, highest and lowest saddle load, edge loads on the saddle "
            "base and the margin against overturning."
        ),
        keywords=(
            "transport loads",
            "shipping saddles",
            "transport acceleration",
            "sea fastening",
            "tie-down force",
            "overturning",
            "运输工况",
            "运输加速度",
            "运输鞍座",
            "绑扎力",
            "倾覆稳定",
        ),
        inputs=(
            Param(
                "mass", "Mass of the vessel as shipped.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            _length("centre_of_gravity_height", "Height of the centre of gravity above the base of the saddles.", "h"),
            _length("saddle_spacing", "Distance between the two saddles.", "L"),
            _length(
                "saddle_base_width",
                "Width of the saddle base across the vessel, between the points that bear or are tied down.",
                "b",
            ),
            _factor(
                "longitudinal_acceleration",
                "Acceleration along the vessel (braking, shunting, pitching; roughly 0.5 to 1 by road, up to "
                "several g for rail shunting, per the carrier's rules).",
                "a_l",
            ),
            _factor("transverse_acceleration", "Acceleration across the vessel (cornering, rolling).", "a_t"),
            _factor("vertical_acceleration", "Vertical acceleration added to and taken from gravity.", "a_v"),
        ),
        outputs=(
            Output("longitudinal_force", "Force along the vessel to be restrained.", "kN", "F_l"),
            Output("transverse_force", "Force across the vessel to be restrained.", "kN", "F_t"),
            Output("maximum_saddle_load", "Highest vertical load on a saddle.", "kN", "R_max"),
            Output("minimum_saddle_load", "Lowest vertical load on a saddle (negative means uplift).", "kN", "R_min"),
            Output("maximum_edge_load", "Highest load on one side of a saddle base.", "kN", "E_max"),
            Output(
                "minimum_edge_load", "Lowest load on one side of a saddle base (negative means uplift).", "kN", "E_min"
            ),
            Output("overturning_stability", "Resisting over overturning moment across the vessel.", "1", "M_r/M_o"),
        ),
        formulas=(
            "F_l = a_l·W, F_t = a_t·W, W = m·g",
            "R_max = W·(1 + a_v)/2 + F_l·h/L, R_min = W·(1 − a_v)/2 − F_l·h/L",
            "E = W·(1 ± a_v)/4 ± F_t·h/(2·b)",
            "M_r/M_o = W·(1 − a_v)·b/(2·F_t·h)",
        ),
        assumptions=(
            "Rigid vessel, centre of gravity midway between the saddles and on the centre line; each saddle "
            "takes half of the transverse force.",
            "Longitudinal and transverse accelerations are applied separately, each with the vertical one.",
        ),
        limitations=(
            "Forces only: the saddle, its welds, the shell at the saddle and the lashings are checked "
            "separately. The acceleration factors are not given here.",
        ),
        sources=(STATICS,),
        related=("mechanical/V-6001", "mechanical/V-6010", "mechanical/V-6603", "mechanical/V-6502"),
        formula=_formula,
    )
)

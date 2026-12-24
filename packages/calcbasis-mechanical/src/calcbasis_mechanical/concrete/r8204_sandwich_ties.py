"""mechanical/R-8204 — Ties of a sandwich wall panel with insulation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)
from ._prestress import signed

CALC_ID = "mechanical/R-8204"


def _formula(v, ctx):
    wide, high = v["panel_width"], v["panel_height"]
    gap, layer = v["insulation"] + 2.0 * v["embed_extra"], v["outer_thickness"]
    area = wide * high
    weight = v["dead_factor"] * v["unit_weight"] * layer / 1000.0 * area
    count, d = v["pin_count"], v["pin_diameter"]
    section, inertia = math.pi * d**2 / 4.0, math.pi * d**4 / 64.0
    modulus = v["pin_modulus"] * 1000.0
    suction = v["wind_factor"] * v["wind_suction"] * area
    # the outer layer hangs beside the inner one: the pins at the top are pulled and those at the bottom pushed
    # the pins take a part of this moment in their own bending, so the lever arm ends in the middle of the insulation
    arm = (v["insulation"] + layer) / 2.0
    tilt = weight * arm / (v["row_distance"] * 1000.0)
    move = v["expansion"] * abs(v["layer_difference"]) * v["far_distance"] * 1000.0
    each = 1000.0 * weight / count
    bend = each * gap / 2.0
    sag = each * gap**3 / (12.0 * modulus * inertia)
    own_push = 6.0 * modulus * inertia * move / gap**2
    top = v["top_count"]
    axial = 1000.0 * (suction / count + tilt / top)
    if top > count:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: top_count is larger than pin_count.",
            hint="It is the number of pins in the top row.",
        )
    modul = 2.0 * inertia / d
    stress = axial / section + (bend + own_push) / modul
    shear = each + 2.0 * own_push / gap
    allowed = v["pin_strength"]
    pull = v["pull_out_strength"]
    push = 1000.0 * tilt / top
    buckle = math.pi**2 * modulus * inertia / gap**2
    result = {
        "utilization": 100.0 * stress / allowed,
        "stress": stress,
        "axial_force": axial / 1000.0,
        "shear_force": shear / 1000.0,
        "weight_force": weight,
        "bending_moment": (bend + own_push) / 1e6,
        "sag": sag,
        "move": move,
        "wind_force": suction,
        "tilt_force": tilt,
        "buckling_utilization": 100.0 * push / buckle,
        "pin_area_share": 100.0 * count * section / (area * 1e6),
    }
    if pull is not None:
        result["pull_out_utilization"] = 100.0 * axial / 1000.0 / pull
        if axial / 1000.0 > pull:
            ctx.warn("pull_out", "The pull in a top pin is larger than the strength of its anchorage.")
    if stress > allowed:
        ctx.warn(
            "overstress",
            "The pins are too weak. Use more or thicker pins, or trusses that carry the weight along their axis.",
        )
    if sag > v["sag_limit"]:
        ctx.warn("sag", "The outer layer sinks more than the limit. Pins alone are too soft for this panel.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ties of a sandwich wall panel with insulation",
        version="1.0.0",
        summary="Forces, stresses and sag of the pins, or of the trusses, that hold the outer layer of a concrete sandwich panel, from its own weight, the wind and different temperatures of the layers.",
        keywords=(
            "sandwich panel",
            "wall ties",
            "insulated panel",
            "connector",
            "outer layer",
            "夹心保温墙板",
            "拉结件",
            "外叶墙板",
            "保温层",
            "预制外墙",
        ),
        inputs=(
            positive("panel_width", "Width of the panel.", "m", "B"),
            positive("panel_height", "Height of the panel.", "m", "H"),
            positive("outer_thickness", "Thickness of the outer layer.", "mm", "t_o"),
            positive("insulation", "Thickness of the insulation.", "mm", "t_i"),
            Param("pin_count", "Number of pins.", whole=True, unit="1", symbol="n", hard_min=4),
            Param(
                "top_count",
                "Number of pins in the top row. They take the pull from the tilt.",
                whole=True,
                unit="1",
                symbol="n_t",
                hard_min=1,
            ),
            positive("row_distance", "Distance between the top and the bottom row.", "m", "h_r"),
            positive(
                "far_distance",
                "Largest distance of a pin from the point where the layers do not move against each other.",
                "m",
                "r_m",
            ),
            positive("pin_diameter", "Diameter of a pin.", "mm", "d"),
            positive("pin_strength", "Design strength of the pin, from its approval.", "MPa", "f_d"),
            Param(
                "pin_modulus",
                "Elastic modulus of the pin.",
                unit="GPa",
                symbol="E_t",
                default=195.0,
                default_reason="stainless steel; about 40 for glass fibre, use the approval",
                hard_min=10.0,
                hard_max=220.0,
            ),
            positive(
                "pull_out_strength",
                "Design strength of the anchorage of one pin against pull-out, from its approval.",
                "kN",
                "N_Rd",
                False,
            ),
            positive("wind_suction", "Wind suction on the outer layer, characteristic value.", "kPa", "w_k"),
            signed(
                "layer_difference",
                "Mean temperature of the outer layer less that of the inner layer.",
                "delta_degC",
                "Δ T",
                0.0,
                "left out",
            ),
            Param(
                "embed_extra",
                "Extra bending length at each concrete face, because the concrete yields a little there.",
                unit="mm",
                symbol="e_x",
                default=0.0,
                default_reason="clamped at the face of the concrete",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "sag_limit",
                "Largest sag of the outer layer that you accept.",
                unit="mm",
                symbol="s_lim",
                default=1.0,
                default_reason="common choice, not from a code",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "wind_factor",
                "Partial factor of the wind.",
                unit="1",
                symbol="γ_w",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ_c",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "expansion",
                "Thermal expansion of concrete.",
                unit="1/K",
                symbol="α_c",
                default=1e-05,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Stress over the strength of the pin.", "percent", "η"),
            Output("stress", "Largest stress in a top pin.", "MPa", "σ"),
            Output("axial_force", "Pull in a top pin from wind and tilt.", "kN", "N_t"),
            Output("shear_force", "Shear force in the farthest pin from weight and temperature.", "kN", "V_t"),
            Output("weight_force", "Design weight of the outer layer.", "kN", "G"),
            Output("bending_moment", "Moment at the ends of the farthest pin.", "kN*m", "M_t"),
            Output("sag", "Sag of the outer layer under its design weight.", "mm", "s"),
            Output("move", "Movement of the layers against each other at the farthest pin.", "mm", "u"),
            Output("wind_force", "Design wind suction on the outer layer.", "kN", "W"),
            Output(
                "tilt_force",
                "Pull at the top and push at the bottom because the outer layer hangs beside the inner one.",
                "kN",
                "F_h",
            ),
            Output(
                "buckling_utilization",
                "Push in a bottom pin over its buckling load, with as many pins at the bottom as at the top.",
                "percent",
                "η_k",
            ),
            Output("pull_out_utilization", "Pull over the strength of the anchorage.", "percent", "η_a"),
            Output("pin_area_share", "Area of the pins over the area of the panel.", "percent", "p_A"),
        ),
        formulas=(
            "G = γ_G·γ_c·t_o·B·H, W = γ_w·w_k·B·H",
            "s_c = t_i + 2·e_x, F_h = G·(t_i + t_o)/(2·h_r)",
            "N_t = W/n + F_h/n_t",
            "u = α_c·|Δ T|·r_m",
            "M_t = G·s_c/(2·n) + 6·E_t·I·u/s_c², I = π·d⁴/64",
            "V_t = G/n + 12·E_t·I·u/s_c³",
            "s = G·s_c³/(12·n·E_t·I)",
            "σ = N_t/(π·d²/4) + M_t·d/(2·I), η = σ/f_d",
            "η_k = (F_h/n_t)/(π²·E_t·I/s_c²)",
            "p_A = n·π·d²/(4·B·H), η_a = N_t/N_Rd",
        ),
        assumptions=(
            "The pins are clamped in both layers. The insulation carries nothing, which is on the safe side.",
            "All pins share the weight evenly. The farthest pin is also a top pin.",
            "Both layers stay flat. The movement from temperature is added as if it went the same way as the sag.",
        ),
        limitations=(
            "Follows beam theory. JGJ 1-2014, 4.2.7 asks for tests of the ties, so take their strength from an approval.",
            "Trusses and plate ties carry the weight along their axis and are much stiffer. They need the rules of their maker.",
            "Lifting from the mould, transport, earthquakes and fire need their own checks.",
            "Glass fibre pins lose strength under lasting load and in wet concrete.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-9508",
            "mechanical/R-8301",
        ),
        formula=_formula,
    )
)

"""mechanical/J-8404 — stress-laminated timber deck (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_BRIDGE_SCOPE, en1995_bridge, on_line, wrong

CALC_ID = "mechanical/J-8404"


_FRICTION = {  # Table 6.1: across and along the grain, each at 12 % and at 16 % of moisture
    "sawn": ((0.30, 0.45), (0.23, 0.35)),
    "planed": ((0.20, 0.40), (0.17, 0.30)),
    "sawn_planed": ((0.30, 0.45), (0.23, 0.35)),
    "concrete": ((0.40, 0.40), (0.40, 0.40)),
}


def _formula(v, ctx):
    moisture = min(max(v["moisture"], 12.0), 16.0)
    friction = on_line(moisture, (12.0, 16.0), _FRICTION[v["surface"]][v["direction"] == "along"])
    residual = v["residual_stress"]
    if v["initial_stress"] is not None:
        if residual > v["initial_stress"]:
            raise wrong(CALC_ID, "the residual stress is above the initial one.", "Prestress falls with time.")
        if v["initial_stress"] < 1.0:
            ctx.warn("low_initial_stress", "The standard asks for at least 1.0 MPa at prestressing.")
    if residual < 0.35 * (1.0 - 1e-9):
        ctx.warn("low_residual_stress", "Below concentrated loads at least 0.35 MPa must remain.")
    if v["moisture"] > 16.0:
        ctx.warn("wet_laminations", "Laminations above 16 % shrink later and lose prestress.")
    capacity = friction * residual * v["deck_depth"]
    need = max(v["shear_force"] / (friction * v["deck_depth"]), 0.35)
    if v["shear_force"] > capacity * (1.0 + 1e-9):
        ctx.warn("slip", "The laminations slip. Raise the prestress or the depth.")
    out = {
        "utilization": need / residual,
        "slip_capacity": capacity,
        "friction": friction,
        "least_residual_stress": need,
    }
    if v["bar_spacing"] is not None and v["lamination_thickness"] is not None:
        out["joint_length"] = min(2.0 * v["bar_spacing"], 0.03 * v["lamination_thickness"], 1.2)
    if v["butt_interval"] is not None:
        if v["butt_interval"] < 4.0:
            ctx.warn("many_joints", "At most one of four laminations side by side may have a joint there.")
        out["section_factor"] = (v["butt_interval"] - 1.0) / v["butt_interval"]
        if v["butt_interval"] < 2.0:
            raise wrong(CALC_ID, "every lamination would have a joint.", "Give 4 or more laminations for a joint.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stress-laminated timber deck (Eurocode 5)",
        version="1.0.0",
        summary="Checks that prestressing keeps the laminations of a timber deck from slipping, with friction by surface and moisture, and gives the rules for butt joints.",
        keywords=(
            "stress-laminated deck",
            "prestressing",
            "friction coefficient",
            "butt joints",
            "预应力木桥面板",
            "层间滑移",
            "摩擦系数",
            "对接接头",
            "EN 1995-2",
            "timber bridge",
            "木桥",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("deck_depth", "Depth of the deck.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "shear_force",
                "Design shear force between two laminations, per metre.",
                unit="kN/m",
                symbol="F_v,Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "direction",
                "across: the force acts at right angles to the grain, from loads on the deck. along: parallel to the grain.",
                kind="choice",
                choices=("across", "along"),
                required=False,
                default="across",
                default_reason="wheel loads",
            ),
            Param(
                "surface",
                "Surfaces in contact.",
                kind="choice",
                choices=("sawn", "planed", "sawn_planed", "concrete"),
                required=False,
                default="planed",
                default_reason="the least friction",
            ),
            Param(
                "moisture",
                "Moisture content of the laminations.",
                unit="%",
                symbol="ω",
                required=False,
                default=12.0,
                default_reason="the least friction",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "residual_stress",
                "Compression between the laminations that is left in the long run.",
                unit="MPa",
                symbol="σ_p,min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "initial_stress",
                "Compression between the laminations at prestressing.",
                unit="MPa",
                symbol="σ_p,0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_spacing",
                "Distance between the prestressing bars.",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lamination_thickness",
                "Thickness of a lamination.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "butt_interval",
                "One butt joint in this many laminations side by side, within the length l_1.",
                symbol="n_b",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("slip_capacity", "Shear between laminations that friction can carry.", "kN/m", "F_v,Rd"),
            Output("friction", "Design coefficient of friction.", "1", "μ_d"),
            Output("least_residual_stress", "Least residual stress for this force, 0.35 MPa at least.", "MPa", "σ_req"),
            Output("joint_length", "Length in which only one of four laminations may have a butt joint.", "m", "l_1"),
            Output("section_factor", "Factor for the section with butt joints.", "1", "k_b"),
        ),
        formulas=(
            "F_v,Ed ≤ F_v,Rd = μ_d·σ_p,min·h",
            "σ_req = max(F_v,Ed/(μ_d·h), 0.35 MPa)",
            "l_1 = min(2·d, 30·t, 1.2 m)",
            "k_b = (n_b - 1)/n_b",
        ),
        assumptions=("The laminations are softwood and the prestress acts in the middle of the depth.",),
        limitations=(
            EC5_BRIDGE_SCOPE,
            "Friction from Table 6.1. Between 12 and 16 % of moisture it follows a straight line.",
            "About half of the prestress is lost with time. Tension the bars again as the maker says.",
            "Check the pressure across the grain below the anchor plates with k_c,90 = 1.3.",
            "For the bending strength count joints within four thicknesses of a lamination as a loss of section.",
        ),
        sources=(en1995_bridge("6.1.2", "Equations 6.5 and 6.6, Table 6.1, and the limits of 0.35 and 1.0 MPa."),),
        related=(
            "mechanical/J-8403",
            "mechanical/J-8405",
            "mechanical/J-6007",
        ),
        formula=_formula,
    )
)

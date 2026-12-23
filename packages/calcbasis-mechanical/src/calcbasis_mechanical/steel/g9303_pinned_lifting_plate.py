"""mechanical/G-9303 — pin-connected plate of a lifting device: net section, splitting, tear-out, bearing and dishing."""

from __future__ import annotations

from math import cos, radians, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9303"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    width, hole, pin, plate, edge = (
        v["plate_width"],
        v["hole_diameter"],
        v["pin_diameter"],
        v["plate_thickness"],
        v["edge_distance"],
    )
    fy, fu, safe = v["yield_strength"], v["tensile_strength"], v["design_factor"]
    if pin > hole:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pin is larger than the hole. No result is returned.",
            hint="Check the two diameters.",
        )
    side = (width - hole) / 2.0
    if side <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole is wider than the plate. No result is returned.",
            hint="Check the plate width.",
        )
    clearance = 1.0 - 0.275 * sqrt(1.0 - (pin / hole) ** 2)
    effective = min(side * 0.6 * fu / fy * sqrt(hole / side), side)
    net = 2.0 * effective * plate * fu * clearance
    split = fu * clearance * plate * (1.13 * edge + 0.92 * side / (1.0 + side / hole))
    angle = radians(55.0 * pin / hole)
    plane = edge + pin / 2.0 * (1.0 - cos(angle))
    tear = 2.0 * 0.7 * fu * plane * plate
    press = (0.625 if v["rotates_often"] == "yes" else 1.25) * fy * pin * plate
    modes = {
        "net_section_strength": net,
        "splitting_strength": split,
        "tear_out_strength": tear,
        "bearing_strength": press,
    }
    out = {name: value / 1e3 for name, value in modes.items()}
    least = min(modes.values())
    out["allowable_load"] = least / safe / 1e3
    out["mode"] = 1.0 + list(modes.values()).index(least)
    limit = 0.19 * pin / hole * sqrt(v["elastic_modulus"] / fy)
    out["dishing_ratio"] = edge / plate / limit
    out |= {"clearance_factor": clearance, "effective_width": effective, "shear_plane": plane}
    if out["dishing_ratio"] >= 1.0:
        ctx.warn(
            "dishing",
            f"The plate is thin for its edge distance. It can buckle out of plane behind the pin. Use at least {edge / limit:.1f} mm.",
        )
    if hole > 1.1 * pin:
        ctx.warn(
            "loose_pin",
            "The pin is much smaller than the hole. This lowers the strength, and the pin can move under load.",
        )
    if v["load"] is not None:
        out["use"] = v["load"] / out["allowable_load"]
        if out["use"] > 1.0:
            ctx.warn("load_exceeded", "The load is above the allowable load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pinned plate of a lifting device: net section, splitting, tear-out, bearing",
        version="1.0.0",
        summary="Allowable load of a pin-connected plate such as the lug of a lifting beam or a hanger plate, for four failure modes and a limit against dishing, by the strength equations of Duerr, on which most of the ASME BTH-1 rules for pinned connections are based.",
        keywords=(
            "lifting lug pin hole strength",
            "pinned connection strength",
            "below the hook lifting device lug",
            "ASME BTH-1 pinned connection",
            "pin connected plate",
            "hanger plate splitting behind hole",
            "double plane shear lug",
            "dishing of lug",
            "吊具 销接板",
            "吊梁 耳板 强度",
            "销孔 劈裂",
            "销接板 双面剪切",
            "耳板 失稳",
        ),
        inputs=(
            Param("plate_width", "Width of the plate at the hole, across the load.", unit="mm", symbol="W", **_POS),
            Param("plate_thickness", "Thickness of the plate.", unit="mm", symbol="t", **_POS),
            Param("hole_diameter", "Diameter of the hole.", unit="mm", symbol="D_h", **_POS),
            Param("pin_diameter", "Diameter of the pin.", unit="mm", symbol="D_p", **_POS),
            Param(
                "edge_distance",
                "Distance from the edge of the hole to the edge of the plate, in the direction of the load.",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the plate.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Tensile strength of the plate.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "design_factor",
                "Safety factor from the standard for the lifting device or from the project. The static strength is divided by it.",
                unit="1",
                symbol="N_d",
                hard_min=1.0,
            ),
            Param(
                "load",
                "Load on the plate, with the allowance for impact.",
                unit="kN",
                symbol="P",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "rotates_often",
                "yes: the joint turns more than 20,000 times under load. The bearing stress is then cut in half.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Usual lifting device.",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Carbon steel, 29,000 ksi.",
                **_POS,
            ),
        ),
        outputs=(
            Output("allowable_load", "Allowable load of the plate.", "kN", "P_a"),
            Output("use", "Load over allowable load.", "1", "U"),
            Output(
                "mode",
                "Mode that governs: 1 net section, 2 splitting behind the hole, 3 tear-out, 4 bearing.",
                "1",
                "mode",
            ),
            Output("net_section_strength", "Strength of the net section beside the hole.", "kN", "P_t"),
            Output("splitting_strength", "Strength against splitting behind the hole.", "kN", "P_b"),
            Output("tear_out_strength", "Strength against shear on two planes behind the pin.", "kN", "P_v"),
            Output(
                "bearing_strength", "Limit for the bearing pressure of the pin, before the safety factor.", "kN", "P_p"
            ),
            Output(
                "dishing_ratio", "Slenderness of the plate behind the pin over its limit. Keep it below 1.", "1", "s_d"
            ),
            Output("clearance_factor", "Factor for the gap between pin and hole.", "1", "C_r", intermediate=True),
            Output("effective_width", "Effective width on each side of the hole.", "mm", "b_eff", intermediate=True),
            Output("shear_plane", "Length of one shear plane.", "mm", "l_v", intermediate=True),
        ),
        formulas=(
            "b_e = (W − D_h)/2",
            "C_r = 1 − 0.275·√(1 − D_p²/D_h²)",
            "b_eff = 0.6·b_e·F_u/F_y·√(D_h/b_e) ≤ b_e",
            "P_t = 2·b_eff·t·F_u·C_r",
            "P_b = F_u·C_r·t·(1.13·a + 0.92·b_e/(1 + b_e/D_h))",
            "φ = 55°·D_p/D_h, l_v = a + D_p/2·(1 − cos φ)",
            "P_v = 2·0.7·F_u·l_v·t",
            "P_p = 1.25·F_y·D_p·t, half of it above 20,000 turns",
            "P_a = min(P_t; P_b; P_v; P_p)/N_d",
            "s_d = (a/t)/(0.19·(D_p/D_h)·√(E/F_y))",
        ),
        assumptions=(
            "The load is in the plane of the plate and in line with the hole.",
            "The shear planes start at the angle φ on the pin. For a loose pin this is a little shorter than from the edge of the hole.",
            "The same design factor is used for all modes. If your standard has a larger factor for fracture, enter the larger one.",
        ),
        limitations=(
            "The pin itself, the welds and fatigue are not covered.",
            "Side load on the plate is not covered.",
            "The tests had plates of 2.5 to 51 mm and pins of 13 to 305 mm.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="Capacities of pin and hanger assemblies, phase 1, report CA18-3023",
                publisher="California Department of Transportation",
                url="https://dot.ca.gov/-/media/dot-media/programs/research-innovation-system-information/documents/final-reports/ca18-3023-finalreport-a11y.pdf",
                license_status="method_cited",
                section="Sections 2.4.1.8, 2.4.1.9, 3.5 and 3.6; equations 2-65 to 2-76, 3-10 to 3-12 and 3-26",
                note="Review of the strength equations of Duerr (2006, 2008) with test data. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-9301",
            "mechanical/G-9306",
            "mechanical/G-9307",
        ),
        formula=_formula,
    )
)

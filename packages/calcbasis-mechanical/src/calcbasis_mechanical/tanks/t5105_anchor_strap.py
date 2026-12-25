"""mechanical/T-5105 — anchor straps of a storage tank (API 650, 5.12)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-5105"
# Allowable tension by load case; text is a multiple of the yield strength (Table 5-21a).
STRESS = {
    "design_pressure": 105.0,
    "test_pressure": 140.0,
    "pressure_wind": 140.0,
    "wind": "0.8",
    "seismic": "0.8",
    "pressure_seismic": "0.8",
    "failure_pressure": "1.0",
}
A360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    year=2022,
    section="J2.4 (J2-4) with k_ds = 1.0, Table J2.5",
    note="Fillet weld strength 0.60·F_EXX on the throat, with Ω = 2.00 for the load and φ = 0.75 for the "
    "yield force. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def _formula(v, ctx):
    rule, fy, corrosion = STRESS[v["load_case"]], v["strap_yield"], v["corrosion_allowance"]
    allowable = float(rule) * fy if isinstance(rule, str) else rule
    thick, wide = v["thickness"] - corrosion, v["width"] - corrosion
    if min(thick, wide) <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: corrosion takes the whole strap.", hint="Use a thicker strap.")
    if v["weld_size"] > v["thickness"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the fillet weld is larger than the strap is thick.",
            hint="The leg of the weld is at most the thickness of the strap.",
        )
    area = thick * wide
    load = v["net_uplift"] / v["straps"]
    stress = 1000.0 * load / area
    burst = area * fy / 1000.0
    full = v["thickness"] * v["width"] * fy / 1000.0
    line = 0.60 * v["electrode_strength"] * v["weld_size"] / math.sqrt(2.0) / 1000.0
    weld = max(2.0 * load / line, full / 0.75 / line)
    if v["straps"] < 4:
        ctx.warn("too_few_straps", "API 650, 5.12.2 asks for at least four anchors.")
    if stress > allowable * (1.0 + 1e-9):
        ctx.warn("strap_overstressed", "The tension is above the allowable stress of this load case.")
    return {
        "utilization": 100.0 * stress / allowable,
        "strap_load": load,
        "strap_stress": stress,
        "allowable_stress": allowable,
        "required_thickness": 1000.0 * load / allowable / wide + corrosion,
        "net_area": area,
        "yield_force": burst,
        "embedment_force": full,
        "weld_length": weld,
        "side_weld_length": max(weld - v["width"], 0.0) / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 anchor strap of a storage tank",
        version="1.1.0",
        summary="Tension in the anchor straps of a storage tank against the allowable stress of API 650, thickness with corrosion allowance, weld length to the shell and the force that the concrete must hold.",
        keywords=(
            "tank anchor strap",
            "hold-down strap storage tank",
            "API 650 anchor strap design",
            "anchor strap weld length",
            "储罐锚带",
            "锚固板带",
            "锚带厚度",
        ),
        inputs=(
            positive("net_uplift", "Net uplift of the load case, from mechanical/T-5103.", "kN", "U"),
            positive("straps", "Number of straps, equally spaced.", None, "N", whole=True, hard_max=1000.0),
            Param("load_case", "Load case of the uplift.", kind="choice", choices=tuple(STRESS)),
            positive("width", "Width of the strap.", "mm", "b"),
            positive("thickness", "Thickness of the strap.", "mm", "t"),
            positive("strap_yield", "Yield strength of the strap.", "MPa", "F_y"),
            optional_zero(
                "corrosion_allowance",
                "Corrosion allowance on thickness and width.",
                "mm",
                "CA",
                "no corrosion allowance",
            ),
            positive("weld_size", "Leg of the fillet weld between strap and shell.", "mm", "a_w"),
            positive(
                "electrode_strength",
                "Tensile strength of the weld metal.",
                "MPa",
                "F_EXX",
                required=False,
                default=483.0,
                default_reason="E70 electrode, 70 ksi",
            ),
        ),
        outputs=(
            Output("utilization", "Tension over allowable tension.", "percent", "η"),
            Output("strap_load", "Load of one strap.", "kN", "t_b"),
            Output("strap_stress", "Tension in the corroded strap.", "MPa", "σ"),
            Output("allowable_stress", "Allowable tension.", "MPa", "σ_all"),
            Output("required_thickness", "Smallest thickness with corrosion allowance.", "mm", "t_req"),
            Output("net_area", "Area of the corroded strap.", "mm**2", "A_n"),
            Output("yield_force", "Force at which the corroded strap yields.", "kN", "F_1"),
            Output("embedment_force", "Yield force of the new strap, for weld and concrete.", "kN", "F_2"),
            Output("weld_length", "Length of fillet weld on each strap.", "mm", "L_w"),
            Output("side_weld_length", "Weld on each side if the end is welded too.", "mm", "L_s"),
        ),
        formulas=(
            "t_b = U/N, A_n = (t − CA)·(b − CA), σ = t_b/A_n, η = σ/σ_all",
            "σ_all = 105 MPa for design pressure, 140 MPa for test pressure or pressure with wind, 0.8·F_y for wind or earthquake, F_y for failure pressure",
            "t_req = t_b/(σ_all·(b − CA)) + CA, F_1 = F_y·A_n, F_2 = F_y·t·b",
            "q = 0.60·F_EXX·a_w/√2, L_w = max(2.00·t_b/q, F_2/(0.75·q)), L_s = (L_w − b)/2, not below 0",
        ),
        assumptions=(
            "All straps carry the same load and pull straight up.",
            "Shell and pad are at least as strong as the weld.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 lets the purchaser decide whether straps are allowed. They must reach the shell over a chair or an anchor ring, without extra bending.",
            "Weld the straps while the tank is full of test water and before any gas pressure (5.12.11).",
            "The local stress in the shell, the distance of the straps of at most 3 m, and the concrete are separate checks.",
        ),
        sources=(
            api650(
                "5.12.2 to 5.12.12, Table 5-21a, 5.3.2.5",
                "Load per anchor, allowable stresses, corrosion allowance and embedment for the yield strength.",
            ),
            A360,
        ),
        related=("mechanical/T-5103", "mechanical/T-3107", "mechanical/T-6008"),
        formula=_formula,
    )
)

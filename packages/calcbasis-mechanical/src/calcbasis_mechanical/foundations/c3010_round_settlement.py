"""mechanical/C-3010 — Settlement and tilt of a round or ring footing (GB 50135, GB 50051)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50007, gb50051, gb50135, positive, zero
from ._ground import LAYERS, experience_factor, need, round_area, step

CALC_ID = "mechanical/C-3010"

SCOPE = "Follows GB 50135-2019, 7.2.4, and GB 50051-2013, 12.2, with the layers and factors of GB 50007-2011."


def _areas(outer, inner, place, z):
    """Integrated stress factors below a point of the ring: even load, and load that rises to 1 at the outer edge."""
    even, rising = round_area(outer, place, z)
    if inner > 0.0:
        hole = round_area(inner, place, z)
        even, rising = even - hole[0], rising - hole[1] * inner / outer
    return even, rising


def _formula(v, ctx):
    outer, inner = v["diameter"] / 2.0, v["inner_diameter"] / 2.0
    if inner >= outer:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the hole must be smaller than the footing.", hint="Both values are diameters."
        )
    p = v["pressure"]
    turn = v["moment"] / (math.pi * (outer**4 - inner**4) / (4.0 * outer))
    middle = (outer + inner) / 2.0 if inner > 0.0 else 0.0
    height = step(2.0 * outer)
    depth = sum(row["thickness"] for row in v["layers"])
    cut = max(depth - height, 0.0)
    base = {"middle": middle, "edge": outer}
    total = dict.fromkeys(("middle", "even", "rising", "area", "lowest"), 0.0)
    z = 0.0
    before = {k: (0.0, 0.0) for k in base}
    for row in v["layers"]:
        end = z + row["thickness"]
        after = {k: _areas(outer, inner, x, end) for k, x in base.items()}
        part = after["middle"][0] - before["middle"][0]
        total["area"] += part
        total["middle"] += part / row["modulus"]
        total["even"] += (after["edge"][0] - before["edge"][0]) / row["modulus"]
        total["rising"] += (after["edge"][1] - before["edge"][1]) / row["modulus"]
        if end > cut:
            top = _areas(outer, inner, middle, max(z, cut))[0]
            total["lowest"] += (after["middle"][0] - top) / row["modulus"]
        before, z = after, end
    modulus = total["area"] / total["middle"]
    share = 100.0 * total["lowest"] / total["middle"]
    psi = v["experience_factor"]
    if psi is None:
        f_ak = need(
            v["bearing_capacity"],
            "bearing_capacity",
            CALC_ID,
            "Give f_ak for Table 5.3.5 of GB 50007, or experience_factor from local records.",
        )
        psi = experience_factor(modulus, p / f_ak)
    if share > 2.5 * (1.0 + 1e-9):
        ctx.warn(
            "layers_too_shallow",
            f"The lowest {height:g} m still give {share:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
        )
    if turn > p * (1.0 + 1e-9):
        ctx.warn(
            "check_contact",
            "The moment changes the pressure by more than the net pressure. Check with mechanical/C-2003 or C-2004 that the whole base stays pressed.",
        )
    high = psi * (p * total["even"] + turn * total["rising"])
    low = psi * (p * total["even"] - turn * total["rising"])
    return {
        "settlement": psi * p * total["middle"],
        "pressed_edge": high,
        "far_edge": low,
        "tilt": (high - low) / (2e3 * outer),
        "moment_pressure": turn,
        "used_factor": psi,
        "mean_modulus": modulus,
        "lowest_share": share,
        "middle_radius": middle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement and tilt of a round or ring footing (GB 50135, GB 50051)",
        version="1.0.0",
        summary="Settlement in the middle and at both edges of a circular or ring-shaped footing on layered soil, with a moment, and the tilt that follows, for towers, masts and chimneys.",
        keywords=(
            "circular footing settlement",
            "ring footing settlement",
            "tilt of a tower",
            "chimney foundation",
            "high-rising structure",
            "圆形基础沉降",
            "环形基础沉降",
            "圆板基础",
            "烟囱基础",
            "高耸结构",
            "基础倾斜",
            "GB 50135",
            "GB 50051",
        ),
        inputs=(
            positive("diameter", "Outer diameter of the footing.", "m", "d"),
            zero(
                "inner_diameter",
                "Diameter of the hole of a ring. Zero for a full circle.",
                "m",
                "d_i",
                "the footing is a full circle",
            ),
            positive(
                "pressure",
                "Mean pressure at the base from the quasi-permanent loads, less the weight of the soil dug out.",
                "kPa",
                "p_0",
            ),
            zero(
                "moment",
                "Moment at the base that acts for a long time. For wind see the limitations.",
                "kN*m",
                "M",
                "no moment acts",
            ),
            LAYERS,
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity, for the experience factor of GB 50007, Table 5.3.5.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "experience_factor", "Experience factor from local records. It replaces the table.", "1", "ψ_s", False
            ),
        ),
        outputs=(
            Output(
                "settlement",
                "Settlement at the centre of a circle, or in the middle of the width of a ring.",
                "mm",
                "s",
            ),
            Output("pressed_edge", "Settlement of the edge that the moment presses down.", "mm", "s_1"),
            Output("far_edge", "Settlement of the opposite edge.", "mm", "s_2"),
            Output("tilt", "Tilt of the footing.", "1", "m_θ"),
            Output("moment_pressure", "Pressure at the edge from the moment.", "kPa", "p_M"),
            Output("used_factor", "Experience factor that is used.", "1", "ψ"),
            Output("mean_modulus", "Mean modulus of the layers, weighted with the stress.", "MPa", "E_m"),
            Output("lowest_share", "Share of the lowest slice in the settlement; at most 2.5 %.", "percent", "δ_n"),
            Output("middle_radius", "Distance of the point of s from the centre.", "m", "r_m"),
        ),
        formulas=(
            "p_M = M/W, W = π·(d⁴ − d_i⁴)/(32·d)",
            "s = ψ·p_0·Σ A_i/E_si below r_m, r_m = 0 or (d + d_i)/4 for a ring",
            "s_1 = ψ·Σ(p_0·A_ei + p_M·A_mi)/E_si, s_2 with −p_M",
            "A = ∫ α dz over the layer, α from Boussinesq, circle less hole",
            "m_θ = (s_1 − s_2)/d",
            "ψ = ψ_s from GB 50007, Table 5.3.5, by E_m and p_0/f_ak",
        ),
        assumptions=(
            "The base is flexible, the pressure runs in a straight line across it, and the whole base stays pressed.",
            "The stress is that of uniform elastic ground; the factors come from exact integrals instead of the tables in GB 50051, Appendix C.",
        ),
        limitations=(
            SCOPE,
            "For the tilt from wind use the undrained elastic modulus of the soil from triaxial tests instead of the compression modulus, in a run of its own (GB 50135, 7.2.4).",
            "A stiff footing tilts a little less than the points of a flexible one, see mechanical/C-3305.",
            "Neighbouring loads and uneven soil also tilt a tower; they are not included.",
            "Limits for settlement and tilt: mechanical/C-3302.",
        ),
        sources=(
            gb50135("7.2.4", "Settlement and tilt of high-rising structures."),
            gb50051(
                "12.2.2, 12.2.3 and Appendix C", "Points for the settlement and the tilt of round and ring footings."
            ),
            gb50007("5.3.5 to 5.3.7", "Layers, experience factor and depth."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-3302",
            "mechanical/C-3305",
            "mechanical/C-2003",
        ),
        formula=_formula,
    )
)

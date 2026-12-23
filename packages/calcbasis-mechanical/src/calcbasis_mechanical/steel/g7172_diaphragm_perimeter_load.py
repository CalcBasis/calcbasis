"""mechanical/G-7172 — deck diaphragm that takes wind load through its perimeter fasteners, AISI S310-20 appendix 2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310

CALC_ID = "mechanical/G-7172"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    factor = v["factor"]
    if (factor <= 1.0) != (v["design_basis"] != "ASD"):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the factor does not fit the design basis. No result is returned.",
            hint="Enter φ (at most 1) for LRFD or LSD, and Ω (above 1) for ASD.",
        )
    phi = 1.0 / factor if v["design_basis"] == "ASD" else factor
    n, length, beta, load = v["fasteners_per_length"], v["panel_length"], v["connection_factor"], v["edge_load"]
    strength = phi * v["fastener_strength"]
    direct = load / n
    if direct >= strength:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the edge load alone needs {direct:.4g} kN of {strength:.4g} kN per fastener. No result is returned.",
            hint="Use more or stronger fasteners, or a collector.",
        )
    lever, across = length / beta, 1.0 / n
    square = lever**2 + across**2

    def shear(q):
        d = q / n
        return (-d * lever + sqrt(d**2 * lever**2 + square * (strength**2 - d**2))) / square

    available, plain = shear(load), shear(0.0)
    out = {
        "available_shear": available,
        "nominal_shear": available / phi,
        "shear_without_edge_load": plain,
        "reduction": available / plain,
        "force_along_panel": direct + available * lever,
        "force_across_panel": available * across,
    }
    if v["eccentricity"] is not None:
        out["panel_moment"] = load * v["eccentricity"] / 1e3
    if v["shear"] is not None:
        out["utilisation"] = sqrt((direct + v["shear"] * lever) ** 2 + (v["shear"] * across) ** 2) / strength
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The corner fastener is overloaded by shear and edge load together.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel deck diaphragm loaded through its perimeter fasteners: reduced shear strength (AISI S310)",
        version="1.0.0",
        summary=(
            "Available shear of a steel deck diaphragm whose end fasteners also carry the wind load of the wall into the deck, "
            "from the resultant force on the corner fastener."
        ),
        keywords=(
            "diaphragm perimeter wind load deck fasteners",
            "deck edge fastener shear and direct load",
            "corner fastener resultant diaphragm",
            "AISI S310 appendix 2 perimeter load",
            "横隔板 边缘 风荷载 螺钉 合力",
            "压型钢板 端部 紧固件 墙面风 传力",
            "屋面 隔板 周边 连接 AISI S310",
        ),
        inputs=(
            Param(
                "design_basis",
                "LRFD (factored loads, USA and Mexico), ASD (service loads) or LSD (factored loads, Canada).",
                kind="choice",
                choices=("LRFD", "ASD", "LSD"),
            ),
            Param(
                "factor",
                "Factor for connections from table B1.1-1 of AISI S310-20: φ for LRFD or LSD, Ω for ASD.",
                unit="1",
                symbol="φ",
                hard_min=0.3,
                hard_max=4.0,
            ),
            Param(
                "fastener_strength",
                "Nominal shear strength of an end fastener.",
                unit="kN",
                symbol="P_nf",
                **_POS,
            ),
            Param("fasteners_per_length", "End fasteners per metre of width.", unit="1/m", symbol="N", **_POS),
            Param("panel_length", "Total length of the panel.", unit="m", symbol="L", **_POS),
            Param(
                "connection_factor",
                "Contribution of the connections β, from mechanical/G-7131.",
                unit="1",
                symbol="β",
                **_POS,
            ),
            Param(
                "edge_load",
                "Load per length into the panel ends, along the panels.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
            ),
            Param(
                "eccentricity",
                "Distance from the neutral axis of the deck to the bottom flat, for the moment in the panel.",
                unit="mm",
                symbol="y_b",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear", "Diaphragm shear, for the utilisation.", unit="kN/m", symbol="v", required=False, hard_min=0.0
            ),
        ),
        outputs=(
            Output("available_shear", "Available diaphragm shear beside the edge load.", "kN/m", "S_a"),
            Output("nominal_shear", "The same without the safety factor.", "kN/m", "S_nf"),
            Output("shear_without_edge_load", "Available shear without the edge load.", "kN/m", "S_0"),
            Output("reduction", "Shear with the edge load over shear without.", "1", "r"),
            Output("utilisation", "Force on the corner fastener over its strength.", "1", "η"),
            Output("panel_moment", "Moment in the panel per width from the edge load.", "kN*m/m", "m_x"),
            Output("force_along_panel", "Force along the panel at S_a.", "kN", "V_x", intermediate=True),
            Output("force_across_panel", "Force across the panel at S_a.", "kN", "V_y", intermediate=True),
        ),
        formulas=(
            "(q/N + S_a·L/β)² + (S_a/N)² = (φ·P_nf)²",
            "S_nf = S_a/φ, r = S_a/S_0, S_0 = S_a for q = 0",
            "η = √((q/N + v·L/β)² + (v/N)²)/(φ·P_nf)",
            "m_x = q·y_b, with 1/Ω for φ in ASD",
        ),
        assumptions=(
            "The equation is solved for S_a. It gives the same as equation 2.2-1 of the standard.",
            "The perimeter member is too weak across its axis to collect the load, so the deck ends take it.",
        ),
        limitations=(
            "Only the end fasteners. Side laps, buckling and edge lines need mechanical/G-7131.",
            "The deck itself also needs a check for q as axial load with the moment m_x, in both load directions.",
        ),
        sources=(s310("D1, appendix 2, 2.2 to 2.4"),),
        related=("mechanical/G-7131", "mechanical/G-7140", "mechanical/G-7128"),
        formula=_formula,
    )
)

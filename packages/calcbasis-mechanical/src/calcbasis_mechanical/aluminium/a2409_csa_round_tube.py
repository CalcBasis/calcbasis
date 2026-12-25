"""mechanical/A-2409 — round aluminium tubes to CSA S157-17."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, choice, load, passes, positive

CALC_ID = "mechanical/A-2409"
ALPHA = {"heat_treated": 0.2, "not_heat_treated": 0.4}
PLATEAU, COMPACT = 0.5, 0.3


def _formula(v, ctx):
    radius, thickness = v["outer_diameter"] / 2.0, v["thickness"]
    if thickness >= radius:
        raise bad("The wall is thicker than the radius.", "Check the diameter and the thickness.")
    root = sqrt(radius / thickness)
    slenderness = 4.0 * root * (1.0 + 0.03 * root)
    relative = slenderness / pi * sqrt(v["yield_strength"] / v["modulus"])
    factor = 1.0
    if relative > PLATEAU:
        beta = (1.0 + ALPHA[v["alloy_type"]] * (relative - PLATEAU) + relative**2) / (2.0 * relative**2)
        factor = min(1.0, beta - sqrt(beta**2 - 1.0 / relative**2))
    inner = radius - thickness
    area = pi * (radius**2 - inner**2)
    elastic = pi * (radius**4 - inner**4) / (4.0 * radius)
    plastic = 4.0 * (radius**3 - inner**3) / 3.0
    strength = v["resistance_factor"] * v["yield_strength"]
    kind = 1 if relative <= COMPACT * (1.0 + EPS) else 2 if relative <= PLATEAU * (1.0 + EPS) else 3
    out = {
        "axial_resistance": strength * area * factor / 1.0e3,
        "moment_resistance": strength * (plastic if kind == 1 else elastic * factor) / 1.0e6,
        "section_class": kind,
        "relative_slenderness": relative,
        "buckling_factor": factor,
    }
    if v["force"] is not None or v["moment"] is not None:
        axial, moment = v["force"] or 0.0, v["moment"] or 0.0
        out["utilization"] = axial / out["axial_resistance"] + moment / out["moment_resistance"]
        passes(ctx, out["utilization"], "The section")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round aluminium tube in compression and bending: section strength (Canadian code CSA S157)",
        version="1.0.0",
        summary=(
            "Compression and moment that the section of a round aluminium tube can carry by CSA S157-17, with local buckling of "
            "the wall and the check of both together."
        ),
        keywords=(
            "CSA S157 aluminium round tube local buckling",
            "Canadian aluminum code CHS section class",
            "strength design in aluminum Canada tube compression bending",
            "加标 铝合金 圆管 局部屈曲",
            "加拿大规范 CSA S157 铝圆管 受压 受弯",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the tube.", "mm", "D"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            positive("yield_strength", "Yield strength of the metal (0.2 % proof stress).", "MPa", "F_y"),
            choice("alloy_type", "Whether the alloy is heat-treated.", *ALPHA),
            positive(
                "resistance_factor", "Resistance factor φ_y for yielding, from the code.", "1", "φ_y", hard_max=1.0
            ),
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Usual value for aluminium.",
            ),
            load("force", "Factored compression.", "kN", "P", required=False),
            load("moment", "Factored moment.", "kN*m", "M", required=False),
        ),
        outputs=(
            Output("axial_resistance", "Compression that the section can carry.", "kN", "P_r"),
            Output("moment_resistance", "Moment that the section can carry.", "kN*m", "M_r"),
            Output("section_class", "Class of the section: 1, 2 or 3.", "1", "n"),
            Output("relative_slenderness", "Relative slenderness of the wall.", "1", "λ_r", intermediate=True),
            Output("buckling_factor", "Share of the yield strength that is left.", "1", "F_b"),
            Output("utilization", "Compression and moment together.", "1", "U"),
        ),
        formulas=(
            "λ = 4·sqrt(R/t)·(1 + 0.03·sqrt(R/t)), R = D/2",
            "λ_r = λ/π·sqrt(F_y/E)",
            "β = (1 + a·(λ_r − 0.5) + λ_r²)/(2·λ_r²), a = 0.2 (heat-treated), 0.4 (other)",
            "F_b = β − sqrt(β² − 1/λ_r²) for λ_r > 0.5, otherwise 1",
            "P_r = φ_y·A·F_b·F_y",
            "M_r = φ_y·Z·F_y (n = 1, λ_r ≤ 0.3), φ_y·S·F_y (n = 2, λ_r ≤ 0.5), φ_y·S·F_b·F_y (n = 3)",
            "U = P/P_r + M/M_r",
        ),
        assumptions=(
            "Follows CSA S157-17 as a published research paper states its rules. The code itself was not read.",
            "R is the outer radius, as in the paper.",
        ),
        limitations=(
            "Section strength only. Buckling of a long tube as a column is not covered.",
            "Welds across the tube are not covered.",
        ),
        sources=(
            Source(
                title="Local buckling of extruded aluminum circular hollow sections under combined load cases (M. Ouro-Yendou, "
                "N. Boissonnade, L. Li), SSRC Annual Stability Conference 2025, on CSA S157-17",
                publisher="Structural Stability Research Council",
                license_status="method_cited",
                section="Section 2.1, equations (1) to (8)",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-1505", "mechanical/A-1614", "mechanical/A-2408"),
        formula=_formula,
    )
)

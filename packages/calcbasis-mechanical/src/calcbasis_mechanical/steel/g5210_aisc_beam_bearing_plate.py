"""mechanical/G-5210 — steel bearing plate under a beam end on concrete, AISC 360 J8 and F11."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5210"
PHI_C, OMEGA_C = 0.65, 2.31
PHI_B, OMEGA_B = 0.90, 1.67
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J8 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, section J8 (column bases and bearing on "
    "concrete) and section F11 (rectangular bars)",
    publisher="AISC",
    license_status="method_cited",
    section="J8, equations J8-1 and J8-2; F11.1, equation F11-1; F1 for φ_b, Ω_b",
    note="Concrete crushing, in the absence of code regulations: P_p = 0.85·f'c·A_1 on the full area, "
    "P_p = 0.85·f'c·A_1·√(A_2/A_1) ≤ 1.7·f'c·A_1 on less than the full area; φ_c = 0.65, Ω_c = 2.31. A "
    "rectangular bar bent about its minor axis reaches M_n = M_p = F_y·Z ≤ 1.6·F_y·S; φ_b = 0.90, Ω_b = 1.67. "
    "Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, "
    "2016) on 2026-12-20; the 2022 edition was not read.",
)
OWN = Source(
    title="Bearing plate thickness from a cantilever strip under uniform bearing pressure",
    license_status="own_derivation",
    note="The plate is taken as two cantilevers of length n = B/2 − k on either side of the beam web, loaded "
    "by the uniform pressure f_p = R/(B·N). Per unit width M = f_p·n²/2 and M_p = F_y·t²/4 (Z/S = 1.5 ≤ 1.6, "
    "so F11-1 gives M_p), hence t = n·√(2·f_p/(φ_b·F_y)) for LRFD and n·√(2·f_p·Ω_b/F_y) for ASD. Derived for "
    "this calculation; the cantilever length uses the beam's k distance as the edge of the stiff zone.",
)


def bearing_nominal(fc: float, a1: float, a2: float) -> float:
    """P_p in N for f'c in MPa and areas in mm² (J8-1, J8-2)."""
    return min(0.85 * fc * a1 * math.sqrt(a2 / a1), 1.7 * fc * a1)


def _formula(v, ctx):
    r = v["reaction"] * 1.0e3
    b, n_len, k, fy, fc = (
        v["plate_width"],
        v["bearing_length"],
        v["k_distance"],
        v["plate_yield_strength"],
        v["concrete_strength"],
    )
    lrfd = v["design_basis"] == "LRFD"
    a1 = b * n_len
    a2 = v["support_area"] if v["support_area"] is not None else a1
    if a2 < a1 * (1.0 - 1e-12):
        raise CalcError(
            "invalid_value",
            "The supporting area A_2 cannot be smaller than the plate area A_1 = B·N.",
            hint="Enter the largest concrete area geometrically similar to and concentric with the plate.",
        )
    cant = b / 2.0 - k
    if cant <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"The plate width B = {b:.0f} mm does not reach past the beam's k distance on each side (B/2 − k ≤ 0).",
            hint="Use a plate wider than 2k, normally at least the beam flange width.",
        )
    pp = bearing_nominal(fc, a1, a2)
    available = PHI_C * pp if lrfd else pp / OMEGA_C
    fp = r / a1
    factor = 2.0 * fp / (PHI_B * fy) if lrfd else 2.0 * fp * OMEGA_B / fy
    t_req = cant * math.sqrt(factor)
    out = {
        "bearing_nominal": pp / 1.0e3,
        "bearing_available": available / 1.0e3,
        "bearing_utilization": r / available,
        "area_factor": min(math.sqrt(a2 / a1), 2.0),
        "bearing_pressure": fp,
        "cantilever_length": cant,
        "required_thickness": t_req,
    }
    if r > available:
        ctx.warn(
            "bearing_exceeded",
            f"The reaction is {r / available:.2f} times the available concrete bearing strength; enlarge the plate.",
        )
    if v["plate_thickness"] is not None:
        out["thickness_ratio"] = t_req / v["plate_thickness"]
        if t_req > v["plate_thickness"]:
            ctx.warn(
                "plate_too_thin",
                f"The plate needs {t_req:.1f} mm; {v['plate_thickness']:.1f} mm is not enough for bending.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing plate under a beam end on concrete (AISC 360 J8)",
        version="1.0.0",
        summary=(
            "Sizes a steel bearing plate under the end of a beam resting on a concrete wall or pier: the "
            "concrete bearing strength by AISC 360 section J8 (0.85·f'c·A_1, raised by √(A_2/A_1) up to twice "
            "when the support is larger than the plate; φ_c = 0.65, Ω_c = 2.31) and the plate thickness from "
            "the cantilever of length B/2 − k under the bearing pressure, using the plastic moment of a "
            "rectangular bar (F11). The beam web checks at the support are in G-5209."
        ),
        keywords=(
            "AISC 360",
            "J8",
            "bearing plate",
            "beam bearing plate",
            "masonry plate",
            "concrete bearing",
            "bearing on concrete",
            "plate thickness",
            "A2/A1",
            "美标",
            "梁支承垫板",
            "支座垫板",
            "混凝土局部承压",
            "垫板厚度",
        ),
        inputs=(
            Param(
                "reaction",
                "Beam end reaction on the plate: factored for LRFD, service for ASD.",
                unit="kN",
                symbol="R",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_c = 0.65 and φ_b = 0.90 with the factored reaction. ASD: Ω_c = 2.31 and Ω_b = 1.67 with "
                "the service reaction. No default: it must match the reaction.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "plate_width",
                "Plate dimension B across the beam (parallel to the beam flange width).",
                unit="mm",
                symbol="B",
                **_POS,
            ),
            Param(
                "bearing_length",
                "Plate dimension N along the beam (the bearing length).",
                unit="mm",
                symbol="N",
                **_POS,
            ),
            Param(
                "k_distance",
                "Distance k of the beam from the outer face of the flange to the web toe of the fillet (k_des in "
                "the shape tables).",
                unit="mm",
                symbol="k",
                **_POS,
            ),
            Param(
                "plate_yield_strength",
                "Yield stress of the plate, for example 250 MPa for ASTM A36. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                **_POS,
                soft_min=200.0,
                soft_max=500.0,
                range_reason="Bearing plates are normally of A36 or 50 ksi plate.",
            ),
            Param(
                "concrete_strength",
                "Specified compressive strength of the supporting concrete.",
                unit="MPa",
                symbol="f'c",
                **_POS,
                soft_min=15.0,
                soft_max=70.0,
                range_reason="Normal-weight structural concrete is about 15 to 70 MPa.",
            ),
            Param(
                "support_area",
                "Largest area A_2 of the supporting surface geometrically similar to and concentric with the "
                "plate. Optional: when left out, A_2 = A_1 (plate covers the full support).",
                unit="mm**2",
                symbol="A_2",
                required=False,
                **_POS,
            ),
            Param(
                "plate_thickness",
                "Proposed plate thickness, to compare with the required thickness. Optional.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("bearing_available", "Available concrete bearing strength φ_c·P_p or P_p/Ω_c.", "kN", "P_c"),
            Output("bearing_utilization", "R divided by the available bearing strength.", "1"),
            Output("required_thickness", "Smallest plate thickness for bending.", "mm", "t_min"),
            Output("thickness_ratio", "t_min divided by the proposed thickness (when given).", "1"),
            Output("bearing_nominal", "Nominal bearing strength P_p.", "kN", "P_p", intermediate=True),
            Output("area_factor", "√(A_2/A_1), at most 2.", "1", intermediate=True),
            Output("bearing_pressure", "Bearing pressure f_p = R/(B·N).", "MPa", "f_p", intermediate=True),
            Output("cantilever_length", "Plate cantilever n = B/2 − k.", "mm", "n", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "A_1 = B·N;   P_p = 0.85·f'c·A_1·√(A_2/A_1) ≤ 1.7·f'c·A_1   (J8-1, J8-2)",
            "LRFD: φ_c·P_p with φ_c = 0.65;   ASD: P_p/Ω_c with Ω_c = 2.31",
            "f_p = R/(B·N);   n = B/2 − k",
            "LRFD: t_min = n·√(2·f_p/(0.90·F_y));   ASD: t_min = n·√(2·f_p·1.67/F_y)",
        ),
        assumptions=(
            "The reaction is concentric with the plate and spreads uniformly over it.",
            "Bearing on concrete only, under J8, which applies in the absence of code regulations.",
        ),
        limitations=(
            "Not for masonry supports, anchor rods or uplift; the beam web checks at the support are separate "
            "(G-5209).",
            "The cantilever model with n = B/2 − k is a simplification; check plates much wider than the beam "
            "flange separately.",
        ),
        sources=(AISC_J8, OWN),
        related=("mechanical/G-5209", "mechanical/G-6314"),
        formula=_formula,
    )
)

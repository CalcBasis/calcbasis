"""mechanical/J-8205 — shear, chord force and deflection of a wood diaphragm (SDPWS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    SDPWS_GRAVITY,
    SDPWS_LOAD,
    SDPWS_METHOD,
    SDPWS_NOMINAL,
    SDPWS_SCOPE,
    missing,
    scope_error,
    sdpws2027,
    sdpws_factor,
)

CALC_ID = "mechanical/J-8205"


# largest length over width, Table 4.2.2, and that of a cantilever in an earthquake, 4.2.6.1
_MAX_RATIO = {
    "panels": (4.0, 1.5),
    "panels_unblocked": (3.0, 1.5),
    "horizontal_lumber": (2.0, 0.0),
    "diagonal_lumber": (3.0, 1.0),
    "double_diagonal_lumber": (4.0, 1.0),
}
# factors of bending, shear and splice slip in one set of units; the printed 5/8, 3 and 8 hold a factor 12 from ft and in
_TERMS = {"span": (5.0 / 96.0, 0.25, 0.5), "cantilever": (0.25, 0.5, 1.0), "cantilever_end": (2.0 / 3.0, 1.0, 1.0)}


def _check_shape(v, ratio: float) -> None:
    limit, open_front = _MAX_RATIO[v["system"]]
    if ratio > limit * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"L/W is {ratio:.3g}, and the limit is {limit}.", "Use a wider diaphragm.")
    # Overhangs up to 6 ft are free from the rules of open front structures.
    if v["case"] == "span" or v["load"] == "wind" or v["length"] <= 1.8288 * (1.0 + 1e-9):
        return
    if open_front == 0.0:
        raise scope_error(CALC_ID, "boards at right angles may not form an open front.", "Use panels.")
    if ratio > open_front * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"L/W is {ratio:.3g}, and an open front allows {open_front}.", "Shorten it.")
    if v["length"] > 10.668 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "an open front may not be deeper than 35 ft.", "Shorten the cantilever.")


def _formula(v, ctx):
    case, length, width = v["case"], v["length"], v["width"]
    _check_shape(v, length / width)
    if case == "cantilever_end":
        if v["end_load"] is None:
            raise missing(CALC_ID, "cantilever_end needs end_load.", "Give the load at the free end.")
        shear, chord = v["end_load"] / width, v["end_load"] * length / width
    else:
        if v["line_load"] is None:
            raise missing(CALC_ID, f"{case} needs line_load.", "Give the even load.")
        halves = 2.0 if case == "span" else 1.0
        shear = v["line_load"] * length / halves / width
        chord = v["line_load"] * length**2 / (2.0 * halves**2) / width
    bend, slide, splice = _TERMS[case]
    # kN/m = N/mm, L**3/W in m2 = 1e6 mm2, E in GPa = 1e3 MPa
    bending = bend * shear * length**3 / width * 1e3 / (v["modulus"] * v["chord_area"])
    sliding = slide * shear * length / v["stiffness"]
    slip = splice * v["splice_distances"] * v["splice_slip"] / width
    wood = min(1.0, 0.5 + v["gravity"]) if v["system"].startswith("panels") else 1.0
    strength = v["nominal_shear"] * wood * sdpws_factor(v["load"], v["method"])
    if shear > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The unit shear is larger than the shear strength.")
    return {
        "utilization": shear / strength,
        "deflection": bending + sliding + slip,
        "unit_shear": shear,
        "unit_strength": strength,
        "chord_force": chord,
        "bending_part": bending,
        "shear_part": sliding,
        "splice_part": slip,
        "aspect_ratio": length / width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear, chord force and deflection of a wood diaphragm (SDPWS)",
        version="1.0.0",
        summary="Unit shear, chord force and deflection of a sheathed wood-frame floor or roof diaphragm on two walls or as a cantilever, with the length-to-width limits and the ASD or LRFD shear strength.",
        keywords=(
            "diaphragm",
            "chord force",
            "unit shear",
            "deflection",
            "cantilever diaphragm",
            "open front structure",
            "chord splice slip",
            "roof",
            "floor",
            "楼盖",
            "屋盖",
            "横隔",
            "弦杆力",
            "挠度",
            "悬挑横隔",
            "SDPWS",
            "SDPWS 2027",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            SDPWS_LOAD,
            SDPWS_METHOD,
            Param(
                "case",
                "span: on a wall at each end, even load. cantilever: free at one end, even load. cantilever_end: free at one end, point load there.",
                kind="choice",
                choices=("span", "cantilever", "cantilever_end"),
                required=False,
                default="span",
                default_reason="two walls",
            ),
            Param(
                "system",
                "Sheathing: wood structural panels with or without blocked edges, or boards.",
                kind="choice",
                choices=(
                    "panels",
                    "panels_unblocked",
                    "horizontal_lumber",
                    "diagonal_lumber",
                    "double_diagonal_lumber",
                ),
                required=False,
                default="panels",
                default_reason="wood structural panels, blocked",
            ),
            Param(
                "line_load",
                "Even load along the diaphragm. Needed for span and cantilever.",
                unit="kN/m",
                symbol="w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_load",
                "Load at the free end. Needed for cantilever_end.",
                unit="kN",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length between the walls, or from the last wall to the free end.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width in the direction of the load, between the chords.",
                unit="m",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SDPWS_NOMINAL,
            SDPWS_GRAVITY,
            Param(
                "stiffness",
                "Apparent shear stiffness from the tables, with slip of the nails.",
                unit="kN/mm",
                symbol="G_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity of the chords.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("chord_area", "Area of one chord.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "splice_slip",
                "Slip of one chord splice under the load, as an average weighted by distance.",
                unit="mm",
                symbol="Δ_c",
                required=False,
                default=0.0,
                default_reason="chords without splices",
                hard_min=0.0,
            ),
            Param(
                "splice_distances",
                "Sum over the splices of both chords of the distance to the nearest wall, or for a cantilever to the free end.",
                unit="m",
                symbol="Σx",
                required=False,
                default=0.0,
                default_reason="chords without splices",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1. 0 without a force.", "1", "U"),
            Output("deflection", "Deflection at midspan or at the free end.", "mm", "δ"),
            Output("unit_shear", "Largest unit shear from the load.", "kN/m", "ν"),
            Output("unit_strength", "Shear strength per width.", "kN/m", "ν_r"),
            Output("chord_force", "Largest tension and compression in the chords.", "kN", "T"),
            Output("bending_part", "Deflection from the chords in tension and compression.", "mm", "δ_b"),
            Output("shear_part", "Deflection from shear and nail slip.", "mm", "δ_s"),
            Output("splice_part", "Deflection from the slip of the chord splices.", "mm", "δ_c"),
            Output("aspect_ratio", "Length over width.", "1", "L/W"),
        ),
        formulas=(
            "ν_r = ν_n'/2.8 (seismic, ASD), 0.5·ν_n' (seismic, LRFD), ν_n'/2 (wind, ASD), 0.8·ν_n' (wind, LRFD)",
            "span: ν = w·L/(2·W), T = w·L²/(8·W)",
            "cantilever: ν = w·L/W, T = w·L²/(2·W); load at the end: ν = P/W, T = P·L/W",
            "span: δ = 5·ν·L³/(8·E·A·W) + 0.25·ν·L/(1000·G_a) + Σ(x·Δ_c)/(2·W) (lb/ft, ft, psi, in², kips/in)",
            "cantilever: δ = 3·ν·L³/(E·A·W) + 0.5·ν·L/(1000·G_a) + Σ(x·Δ_c)/W",
            "load at the end: δ = 8·ν·L³/(E·A·W) + ν·L/(1000·G_a) + Σ(x·Δ_c)/W",
        ),
        assumptions=(
            "The load is even along the length, and the sheathing and nails are the same everywhere.",
            "The two chords are alike and stand the distance W apart.",
        ),
        limitations=(
            SDPWS_SCOPE,
            "The nominal values and G_a are not in this calculation; read them from Tables 4.2A to 4.2D.",
            "With a torsional irregularity in an earthquake the length-to-width limits are lower; see 4.2.5 and 4.2.6.",
            "The sum of deflection of an open front with the drift of the walls and with torsion is not made here.",
            "Openings, collectors, subdiaphragms and concrete or masonry walls tied to the diaphragm are not covered.",
        ),
        sources=(
            sdpws2027(
                "4.1.4, 4.2.2 to 4.2.6, Tables 4.2.2 and 4.2.3",
                "Shear capacities, aspect ratios, deflection equations and open front structures.",
            ),
        ),
        related=(
            "mechanical/J-8204",
            "mechanical/J-8206",
            "mechanical/J-8207",
            "mechanical/J-8201",
        ),
        formula=_formula,
    )
)

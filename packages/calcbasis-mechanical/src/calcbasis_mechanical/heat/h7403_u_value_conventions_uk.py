"""mechanical/H-7403 — U-value corrections to the UK conventions BR 443."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import coefficient, positive, scope_error

CALC_ID = "mechanical/H-7403"

BR443 = Source(
    title="BR 443 Conventions for U-value calculations, 2019 edition",
    publisher="BRE",
    year=2019,
    license_status="method_cited",
    section="Sections 4.8, 5 and 6, equations 2 to 7, table 1",
    url="https://www.cibse.org/media/wzrjrf3l/conventions-for-u-value-calculations.pdf",
    note="Read for the corrections, the unheated space and the rounding. Equation 4 divides the point bridges by the "
    "area although their number is given per square metre; here the number is per square metre and is not divided.",
)
CONSP09 = Source(
    title="CONSP:09 Treatment of U-values and Ψ-values of elements adjacent to unheated spaces, issue 1.0",
    publisher="BRE",
    year=2016,
    license_status="method_cited",
    section="Sections 2.1 and 2.2",
    url="https://bregroup.com/documents/d/bre-group/consp-09-u-value-and-psi-value-corrections-v1_0-pdf",
    note="Read for the U-value behind an unheated space; the resistances of garages are used as verification cases.",
)

AIR_GAPS = {"level_0": 0.0, "level_1": 0.01, "level_2": 0.04}
HATCHES = {"none": 0.0, "uninsulated": 0.015, "insulated_25_mm": 0.006, "insulated_50_mm": 0.003}
CLADDING = 0.30  # brackets and rails of rainscreen cladding without a calculation
LIGHT_U = 2.0  # ceiling with its insulation removed around a light fitting
AIR_CHANGES = {
    "sealed_no_openings": 0.1,
    "joints_sealed": 0.5,
    "small_openings": 1.0,
    "open_joints_or_vents": 3.0,
    "many_openings": 10.0,
}
AIR_HEAT = 0.33  # Wh/(m³·K)


def reported(u: float) -> float:
    """Two decimals below 1, one from 1 on; a 5 is rounded up."""
    for places in (2, 1):
        scale = 10**places
        value = math.floor(u * scale + 0.5 + 1e-9) / scale
        if value < 1.0:
            break
    return value


def _refuse(text: str, hint: str) -> CalcError:
    return CalcError("invalid_value", f"{CALC_ID}: {text}", hint=hint)


def _unheated(v) -> float | None:
    names = ("inner_area", "outer_loss", "space_volume")
    given = [v[name] is not None for name in names]
    if not any(given):
        return None
    if not all(given):
        missing = ", ".join(name for name, there in zip(names, given, strict=True) if not there)
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {missing} missing for the unheated space.",
            hint="Give inner_area, outer_loss and space_volume together, or none of them.",
        )
    loss = v["outer_loss"] + AIR_HEAT * AIR_CHANGES[v["airtightness"]] * v["space_volume"]
    return v["inner_area"] / loss


def _formula(v, ctx):
    base, element = v["base_transmittance"], v["element"]
    if element != "roof" and (v["loft_hatch"] != "none" or v["lights_fraction"] > 0.0):
        raise _refuse("loft hatches and recessed lights belong to roofs.", "Leave them out, or set element to roof.")
    if element != "wall" and v["cladding_brackets"] == "default_allowance":
        raise _refuse("the allowance for brackets belongs to clad walls.", "Leave it out, or set element to wall.")
    if v["cladding_brackets"] == "default_allowance" and (v["bridge_length"] or v["fixing_number"]):
        ctx.warn("counted_twice", "The allowance already covers rails and brackets: count nothing else for them.")
    out = {}
    start = base
    resistance = _unheated(v)
    if resistance is not None:
        start = 1.0 / (1.0 / base + resistance)
        out["space_resistance"] = resistance
    if v["bridge_length"] > 0.0 and v["element_area"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: element_area missing for the bridges.", hint="Give the area of the element."
        )
    parts = {
        "air_gap_correction": 0.0 if element == "floor" else AIR_GAPS[v["air_gaps"]],
        "fixing_correction": v["fixing_number"] * v["fixing_transmittance"] + v["other_correction"],
        "bridge_correction": v["bridge_length"] * v["bridge_transmittance"] / v["element_area"]
        if v["bridge_length"] > 0.0
        else 0.0,
        "cladding_correction": CLADDING if v["cladding_brackets"] == "default_allowance" else 0.0,
        "hatch_correction": HATCHES[v["loft_hatch"]],
    }
    if v["lights_fraction"] > 0.0 and start > LIGHT_U:
        raise scope_error(CALC_ID, "The roof loses more than an uninsulated ceiling.", "Check base_transmittance.")
    parts["lights_correction"] = v["lights_fraction"] * (LIGHT_U - start)
    total = sum(parts.values())
    small = total < 0.03 * start
    if small and total > 0.0:
        ctx.warn(
            "below_three_percent",
            "The corrections are below 3 % of the U-value: BS EN ISO 6946 lets you leave them out.",
        )
    out |= parts
    out["starting_transmittance"] = start
    out["total_correction"] = total
    out["correction_share"] = total / start
    out["transmittance"] = start + total
    out["reported_transmittance"] = reported(start + total)
    out["resistance"] = 1.0 / (start + total)
    return out


def _choice(name: str, description: str, choices, default: str, reason: str) -> Param:
    return Param(name, description, kind="choice", choices=tuple(choices), default=default, default_reason=reason)


def _count(name: str, description: str, unit: str, symbol: str) -> Param:
    return Param(
        name, description, unit=unit, symbol=symbol, hard_min=0.0, default=0.0, default_reason="none unless given"
    )


register(
    Calculation(
        id=CALC_ID,
        name="U-value to the UK conventions (BR 443): corrections, unheated space, rounding",
        version="1.0.0",
        summary=(
            "Turns the U-value of the plain layers of a wall, roof or floor into the one to report in the United "
            "Kingdom: corrections for air gaps, fixings, windposts, cladding brackets, loft hatches and recessed "
            "lights, the resistance of a garage or stairwell next to it, and the rounding."
        ),
        keywords=(
            "BR 443 U-value",
            "U-value correction air gaps",
            "UK U-value conventions",
            "U-value next to unheated garage",
            "windpost thermal bridge",
            "loft hatch U-value",
            "rainscreen cladding brackets U-value",
            "SAP U-value unheated space",
            "英国 传热系数 约定",
            "传热系数修正 空气缝隙",
            "不采暖空间 传热系数",
            "传热系数取整",
        ),
        inputs=(
            Param("element", "Building element.", kind="choice", choices=("wall", "roof", "floor")),
            coefficient(
                "base_transmittance",
                "U-value of the layers with their bridges by the combined method and both surface films, before any "
                "correction.",
                "U_0",
                hard_max=10.0,
            ),
            _choice(
                "air_gaps",
                "Air gaps in the insulation: level_0 none over 5 mm, level_1 some that bridge the insulation, "
                "level_2 with air moving round it. Not used for floors.",
                AIR_GAPS,
                "level_1",
                "the convention unless level 0 is proved",
            ),
            _count("fixing_number", "Fixings or brackets per area with a known point loss.", "1/m**2", "n"),
            _count("fixing_transmittance", "Point thermal transmittance of one of them.", "W/K", "χ"),
            _count(
                "other_correction",
                "Correction worked out elsewhere, such as for wall ties or rain on an inverted roof.",
                "W/(m**2*K)",
                "ΔU_x",
            ),
            _count("bridge_length", "Length of windposts, support angles or rails in the element.", "m", "L"),
            Param(
                "bridge_transmittance",
                "Linear thermal transmittance of them.",
                unit="W/(m*K)",
                symbol="Ψ",
                hard_min=0.0,
                default=0.18,
                default_reason="the convention without a calculation",
            ),
            positive("element_area", "Area of the element, with bridge_length.", "m**2", "A", required=False),
            _choice(
                "cladding_brackets",
                "Brackets and rails of rainscreen cladding: default_allowance adds 0.30 W/(m²·K).",
                ("none", "default_allowance"),
                "none",
                "no cladding, or its bridges are given",
            ),
            _choice("loft_hatch", "Loft hatch in the roof and its insulation.", HATCHES, "none", "no hatch"),
            Param(
                "lights_fraction",
                "Part of the ceiling where insulation is removed around recessed lights.",
                unit="1",
                symbol="f",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="no recessed lights",
            ),
            positive(
                "inner_area",
                "Unheated space: area of all elements between it and the heated rooms.",
                "m**2",
                "A_i",
                required=False,
            ),
            positive(
                "outer_loss",
                "Unheated space: sum of area times U-value of its elements to the outside.",
                "W/K",
                "H_e",
                required=False,
            ),
            positive("space_volume", "Unheated space: its volume.", "m**3", "V", required=False),
            _choice(
                "airtightness",
                "Unheated space: air changes of 0.1, 0.5, 1, 3 or 10 per hour, in the order of the choices.",
                AIR_CHANGES,
                "open_joints_or_vents",
                "the convention when it is not known",
            ),
        ),
        outputs=(
            Output("reported_transmittance", "U-value to report, rounded.", "W/(m**2*K)", "U_r"),
            Output("transmittance", "U-value with all corrections.", "W/(m**2*K)", "U"),
            Output("starting_transmittance", "U-value before the corrections.", "W/(m**2*K)", "U_s"),
            Output("total_correction", "Sum of the corrections.", "W/(m**2*K)", "ΔU"),
            Output("correction_share", "That sum over the U-value before it.", "1", "ΔU/U_s"),
            Output("air_gap_correction", "For air gaps.", "W/(m**2*K)", "ΔU_g"),
            Output("fixing_correction", "For fixings and other corrections given.", "W/(m**2*K)", "ΔU_f"),
            Output("bridge_correction", "For windposts, angles and rails.", "W/(m**2*K)", "ΔU_b"),
            Output("cladding_correction", "For cladding brackets.", "W/(m**2*K)", "ΔU_c"),
            Output("hatch_correction", "For the loft hatch.", "W/(m**2*K)", "ΔU_h"),
            Output("lights_correction", "For recessed lights.", "W/(m**2*K)", "ΔU_l"),
            Output("space_resistance", "Resistance of the unheated space.", "m**2*K/W", "R_u"),
            Output("resistance", "Reciprocal of the corrected U-value.", "m**2*K/W", "R"),
        ),
        formulas=(
            "R_u = A_i/(H_e + 0.33·n_a·V), H_e = Σ(A_e·U_e), n_a = air changes per hour",
            "U_s = 1/(1/U_0 + R_u); U_s = U_0 without an unheated space",
            "ΔU_g = 0, 0.01 or 0.04 for level 0, 1 or 2; 0 for floors",
            "ΔU_f = n·χ + ΔU_x, ΔU_b = L·Ψ/A, ΔU_c = 0.30",
            "ΔU_h = 0.015, 0.006 or 0.003 for 0, 25 or 50 mm of insulation, ΔU_l = f·(2.0 − U_s)",
            "U = U_s + ΔU, ΔU = ΔU_g + ΔU_f + ΔU_b + ΔU_c + ΔU_h + ΔU_l, R = 1/U",
        ),
        assumptions=(
            "The unheated space acts as one more layer on the element, and the corrections are added after it.",
            "The insulation of the loft hatch has a conductivity of 0.040 W/(m·K).",
            "The rounding keeps two decimals below 1 W/(m²·K) and one above it; a 5 is rounded up.",
        ),
        limitations=(
            "The U-value of the layers themselves is an input: work it out with mechanical/H-1005.",
            "The corrections for wall ties, screws and inverted roofs follow Annex F of BS EN ISO 6946, which BR 443 "
            "only names. Work them out there and enter them.",
            "Floors on the ground, metal-faced cladding and light steel frames have rules of their own in BR 443.",
            "The simple rule for the unheated space suits one whose outer envelope is not insulated; BS EN ISO 13789 "
            "gives the full balance.",
        ),
        sources=(BR443, CONSP09),
        related=(
            "mechanical/H-1005",
            "mechanical/H-7001",
            "mechanical/H-7003",
            "mechanical/H-5112",
        ),
        formula=_formula,
    )
)

"""mechanical/M-2018 — torque of cylindrical and conical shaft ends (ISO/R 775)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-2018"
ISO_775 = Source(
    title="ISO/R 775:1969, Cylindrical and 1/10 conical shaft ends (as IS 3688:1990)",
    publisher="ISO, 1969; Bureau of Indian Standards, 1990",
    license_status="cite_only",
    section="2.1 (formulas a, b and c), 2.2 and 3",
    url="https://law.resource.org/pub/in/bis/S01/is.3688.1990.pdf",
    note="Read in the identical Indian Standard. The formulas are used as printed, in N·m. The table of torques in 2.2 holds the same values "
    "rounded to preferred numbers. Lengths, tolerances and keys of the table of dimensions are not reproduced.",
)
PURE = 9.80665 * math.pi / 4.0 * 1e-3
KNOWN = 58.8399e-5
UNKNOWN = 27.45862e-5
LARGEST = {"torque_only": 630.0, "known_bending": 170.0, "unknown_bending": 125.0}


def _torques(d: float) -> tuple[float, float, float]:
    pure = PURE * d**3
    return pure, min(pure, KNOWN * d**3.5), min(pure, UNKNOWN * d**3.5)


def _formula(v, ctx):
    torque, d, case = v["torque"], v["diameter"], v["loading"]
    if torque is None and d is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither diameter nor torque is given.",
            hint="Give the diameter to get its torque, the torque to get the diameter, or both to check.",
        )
    out = {}
    if torque is not None:
        need = (torque / PURE) ** (1.0 / 3.0)
        if case != "torque_only":
            need = max(need, (torque / (KNOWN if case == "known_bending" else UNKNOWN)) ** (1.0 / 3.5))
        out["required_diameter"] = need
        if d is None:
            d = need
    if not 6.0 * (1.0 - 1e-9) <= d <= 630.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a shaft end of {d:.4g} mm is outside 6 to 630 mm.",
            hint="The standard covers 6 to 630 mm. Use M-1301 or M-2005 for other shafts.",
        )
    pure, known, unknown = _torques(d)
    allowed = {"torque_only": pure, "known_bending": known, "unknown_bending": unknown}[case]
    out |= {
        "allowable_torque": allowed,
        "pure_torque": pure,
        "known_bending_torque": known,
        "unknown_bending_torque": unknown,
        "shear_stress": (allowed if torque is None else torque) * 16e3 / (math.pi * d**3),
    }
    if d > LARGEST[case] * (1.0 + 1e-9):
        ctx.warn("outside_table", f"The table of the standard ends at {LARGEST[case]:g} mm for this loading.")
    if case == "torque_only" and d < 30.0 * (1.0 - 1e-9):
        ctx.warn("outside_table", "The table of the standard gives torques without bending from 30 mm on.")
    if torque is not None:
        out["utilization"] = torque / allowed
        if torque > allowed * (1.0 + 1e-9):
            ctx.warn("torque_too_high", f"The torque is above the {allowed:.4g} N·m of this shaft end.")
    if v["cone_length"] is not None:
        end = d - v["cone_length"] / 10.0
        if end <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a 1:10 cone of {v['cone_length']:g} mm would run out to a point.",
                hint="Give a shorter cone_length; about 1 to 1.7 times the diameter is usual.",
            )
        out |= {"cone_middle": d - v["cone_length"] / 20.0, "cone_end": end}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft end torque and size (ISO 775)",
        version="1.0.0",
        summary="Torque that a cylindrical or 1:10 conical shaft end transmits by ISO/R 775 for three kinds of loading, or the diameter for a "
        "torque, with the diameters of the cone.",
        keywords=(
            "shaft end torque",
            "ISO 775",
            "cylindrical shaft end",
            "conical shaft end 1:10",
            "shaft extension size",
            "motor shaft diameter for torque",
            "轴伸",
            "圆柱形轴伸",
            "圆锥形轴伸",
            "轴伸转矩",
            "GB/T 1569",
            "GB/T 1570",
        ),
        inputs=(
            Param(
                "loading",
                "What acts on the shaft end: torque only, torque with a known bending moment, or with an unknown one.",
                kind="choice",
                choices=tuple(LARGEST),
                default="unknown_bending",
                default_reason="belt, chain or gear of unknown pull, smallest torque",
            ),
            optional("diameter", "Diameter of the shaft end; for a cone at its thick end.", "mm", "d_1"),
            optional("torque", "Torque to be transmitted.", "N*m", "T"),
            optional("cone_length", "Length of the 1:10 cone.", "mm", "l_2"),
        ),
        outputs=(
            Output("allowable_torque", "Torque for the chosen loading.", "N*m", "T_zul"),
            Output("required_diameter", "Least diameter for the torque.", "mm", "d_req"),
            Output("utilization", "Torque over the allowable torque.", "1", "T/T_zul"),
            Output("pure_torque", "Torque without any bending.", "N*m", "T_a"),
            Output("known_bending_torque", "Torque with a bending moment of known size.", "N*m", "T_b"),
            Output("unknown_bending_torque", "Torque with a bending moment of unknown size.", "N*m", "T_c"),
            Output("shear_stress", "Shear stress in the solid shaft at the torque.", "MPa", "τ"),
            Output("cone_middle", "Diameter in the middle of the cone, where the key depth is measured.", "mm", "d_2"),
            Output("cone_end", "Diameter at the thin end of the cone.", "mm", "d_3"),
        ),
        formulas=(
            "T_a = 9.80665·(π/4)·10⁻³·d_1³, T in N·m, d_1 in mm",
            "T_b = 58.8399·10⁻⁵·d_1^3.5, at most T_a",
            "T_c = 27.45862·10⁻⁵·d_1^3.5, at most T_a",
            "τ = 16·T/(π·d_1³)",
            "d_2 = d_1 − l_2/20, d_3 = d_1 − l_2/10",
        ),
        assumptions=(
            "Steel with a tensile strength of 490 to 590 MPa (50 to 60 kgf/mm²), solid shaft.",
            "The limit T_a for large diameters is ours: bending cannot raise the torque.",
        ),
        limitations=(
            "Values for a first choice. Check notches, keyway and changing loads with a shaft calculation.",
            "The bending moment itself is not checked, also when it is known.",
            "Choose the next standard diameter from the table of the standard. ISO 775:1984 and GB/T 1569 were not read.",
        ),
        sources=(ISO_775,),
        related=("mechanical/M-2001", "mechanical/M-2205", "mechanical/M-2413"),
        formula=_formula,
    )
)

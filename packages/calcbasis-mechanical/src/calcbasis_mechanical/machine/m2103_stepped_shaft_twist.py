"""mechanical/M-2103 — torsional stiffness and twist of a stepped shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._shaft import section

CALC_ID = "mechanical/M-2103"

SERIES = Source(
    title="Torsion of round shafts in series",
    license_status="own_derivation",
    note="Every length carries the same torque, so the twists T·L/(G·I_p) add up and 1/k = Σ L/(G·I_p). The "
    "equivalent length of a uniform shaft with the diameter d_ref is L_eq = Σ L_i·I_ref/I_p,i.",
)


def _formula(v, ctx):
    shear = v["shear_modulus"]
    flexibility = 0.0  # rad/(N·mm)
    parts = []
    largest = 0.0
    for number, row in enumerate(v["sections"], 1):
        if row["inner_diameter"] >= row["outer_diameter"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: in row {number} the bore is not smaller than the diameter.",
                hint="Give inner_diameter below outer_diameter, or 0 for a solid step.",
            )
        polar, modulus = section(row["outer_diameter"], row["inner_diameter"] / row["outer_diameter"])
        parts.append(row["length"] / (shear * polar))
        flexibility += parts[-1]
        largest = max(largest, 1.0 / modulus)
    out = {
        "torsional_stiffness": 1.0 / flexibility / 1e3,
        "largest_twist_share": max(parts) / flexibility * 100.0,
        "most_flexible_section": float(parts.index(max(parts)) + 1),
    }
    if v["torque"] is not None:
        out["twist_angle"] = math.degrees(v["torque"] * 1e3 * flexibility)
        out["largest_shear_stress"] = v["torque"] * 1e3 * largest
    if v["reference_diameter"] is not None:
        out["equivalent_length"] = flexibility * shear * section(v["reference_diameter"], 0.0)[0]
    return out


def _length(name: str, text: str, symbol: str, zero: bool = False, required: bool = True) -> Param:
    return Param(
        name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Stepped shaft: torsional stiffness and angle of twist",
        version="1.0.0",
        summary=(
            "Torsional stiffness of a shaft made of cylindrical lengths with different diameters and bores, its "
            "angle of twist and largest nominal shear stress under a torque, and the equivalent length of a "
            "uniform shaft for a torsional vibration model."
        ),
        keywords=(
            "stepped shaft",
            "torsional stiffness",
            "angle of twist",
            "equivalent length",
            "shaft stiffness",
            "阶梯轴",
            "扭转刚度",
            "扭转角",
            "当量长度",
        ),
        inputs=(
            Param(
                "sections",
                "Lengths of the shaft between the points where the torque enters and leaves, one row each.",
                kind="table",
                fields=(
                    _length("length", "Length of the step.", "L_i"),
                    _length("outer_diameter", "Outside diameter of the step.", "D_i"),
                    _length("inner_diameter", "Bore of the step, 0 if solid.", "b_i", zero=True),
                ),
                min_rows=1,
            ),
            Param(
                "torque",
                "Torque in the shaft (optional; gives twist and stress).",
                unit="N*m",
                symbol="T",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_modulus",
                "Shear modulus of the shaft material.",
                unit="MPa",
                symbol="G",
                default=79300.0,
                default_reason="steel, as used in NASA RP-1123",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _length(
                "reference_diameter", "Diameter of the equivalent solid shaft (optional).", "d_ref", required=False
            ),
        ),
        outputs=(
            Output("torsional_stiffness", "Torsional stiffness over the whole length.", "N*m/rad", "k_t"),
            Output("twist_angle", "Angle of twist between the ends, when the torque is given.", "deg", "θ"),
            Output("largest_shear_stress", "Largest nominal shear stress of all steps.", "MPa", "τ_max"),
            Output("equivalent_length", "Length of a solid shaft of diameter d_ref as stiff.", "mm", "L_eq"),
            Output("largest_twist_share", "Share of the most flexible step in the twist.", "percent"),
            Output("most_flexible_section", "Row number of the most flexible step.", "1"),
        ),
        formulas=(
            "I_i = π·(D_i⁴ − b_i⁴)/32",
            "1/k_t = Σ L_i/(G·I_i)",
            "θ = T/k_t",
            "τ_max = max[T·D_i/(2·I_i)]",
            "L_eq = Σ L_i·(π·d_ref⁴/32)/I_i",
        ),
        assumptions=(
            "Linear elastic, round sections, the same torque in every step.",
            "Each step is fully effective over its whole length.",
        ),
        limitations=(
            "Just behind a shoulder the larger step is not fully stressed, so a real shaft is a little softer.",
            "Keyways, splines, hubs and couplings are not included; add their flexibility separately.",
            "Stress concentration at the steps is not in the shear stress.",
        ),
        sources=(SERIES,),
        related=("mechanical/M-2005", "mechanical/M-2109"),
        formula=_formula,
    )
)

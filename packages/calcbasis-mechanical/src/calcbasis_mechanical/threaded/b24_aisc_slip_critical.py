"""mechanical/B-24 — slip resistance of a slip-critical connection to AISC 360."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisc import AISC_360_BOLTS, DESIGN_BASIS, available

_D_U = 1.13
# Hole type -> (φ, Ω).
_FACTORS = {
    "standard": (1.00, 1.50),
    "oversized": (0.85, 1.76),
    "long_slot": (0.70, 2.14),
}


def _formula(v, ctx):
    basis = v["design_basis"]
    pretension, bolts = v["bolt_pretension"], v["bolts"]
    phi, omega = _FACTORS[v["hole_type"]]
    nominal = v["slip_coefficient"] * _D_U * v["filler_factor"] * pretension * v["slip_planes"]
    out = {"nominal_slip_resistance": nominal, "tension_factor": 1.0}
    tension = v["tension_force"]
    if tension is not None and tension > 0.0:
        factor = 1.0 - (1.0 if basis == "LRFD" else 1.5) * tension / (_D_U * pretension * bolts)
        if factor <= 0.0:
            raise CalcError(
                "out_of_scope",
                "mechanical/B-24 does not apply to these inputs: the applied tension removes the whole clamping "
                "force, so there is no slip resistance. No result is returned.",
                hint="Check tension_force and bolts; the tension is the total on all bolts given.",
            )
        out["tension_factor"] = factor
        nominal *= factor
    per_bolt = available(nominal, basis, phi, omega)
    out["available_slip_resistance_per_bolt"] = per_bolt
    out["available_slip_resistance"] = per_bolt * bolts
    if v["shear_force"] is not None:
        out["utilization"] = v["shear_force"] / out["available_slip_resistance"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "slip_resistance_exceeded",
                f"The utilization is {out['utilization']:.2f}: the connection slips under the shear given.",
            )
    return out


register(
    Calculation(
        id="mechanical/B-24",
        name="Slip resistance of a slip-critical connection (AISC 360)",
        version="1.1.0",
        summary=(
            "Available slip resistance of pretensioned high-strength bolts in a slip-critical connection to "
            "AISC 360, in LRFD or ASD: per bolt and for the group, with the factors for the hole type and for "
            "fillers, and the reduction when tension acts on the connection. The minimum bolt pretension is an "
            "input (it is tabulated in the specification and is about 0.70 of the bolt's tensile strength); "
            "the slip coefficient is 0.30 for Class A and 0.50 for Class B surfaces. A slip-critical "
            "connection must also be checked in bearing (mechanical/B-22 and B-23)."
        ),
        keywords=(
            "AISC 360",
            "J3.8",
            "J3.9",
            "slip critical",
            "slip resistance",
            "pretension",
            "faying surface",
            "Class A",
            "Class B",
            "friction connection",
            "LRFD",
            "ASD",
            "摩擦型",
            "抗滑移",
            "美标",
        ),  # fmt: skip
        inputs=(
            Param(
                "bolt_pretension",
                "Minimum bolt pretension T_b for the bolt size and grade.",
                unit="N",
                symbol="T_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_coefficient",
                "Mean slip coefficient μ of the faying surfaces: 0.30 for Class A, 0.50 for "
                "Class B, or a value from tests. No default.",
                symbol="μ",
                hard_min=0.05,
                hard_max=1.0,
                soft_min=0.2,
                soft_max=0.5,
                range_reason="Classified surfaces give 0.30 or 0.50.",
            ),
            Param(
                "hole_type",
                "standard: standard holes, or short slots across the load. oversized: oversized holes, or short "
                "slots along the load. long_slot: long-slotted holes. No default.",
                kind="choice",
                choices=("standard", "oversized", "long_slot"),
            ),
            DESIGN_BASIS,
            Param(
                "slip_planes",
                "Number of slip planes.",
                symbol="n_s",
                default=1.0,
                default_reason="One slip plane, the lower resistance.",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "bolts",
                "Number of bolts that share the load.",
                symbol="n_b",
                default=1.0,
                default_reason="Result for a single bolt.",
                hard_min=1.0,
                hard_max=1000.0,
                whole=True,
            ),
            Param(
                "filler_factor",
                "Factor for fillers h_f: 1.0 with no filler, one filler, or fillers bolted to "
                "develop them; 0.85 for two or more fillers between the connected parts.",
                symbol="h_f",
                default=1.0,
                default_reason="No fillers.",
                hard_min=0.85,
                hard_max=1.0,
            ),
            Param(
                "tension_force",
                "Required tension on the connection, total on all bolts given.",
                unit="N",
                symbol="T",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shear_force",
                "Required shear on the connection, total on all bolts given.",
                unit="N",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("available_slip_resistance", "φ·R_n or R_n/Ω for all bolts.", "N"),
            Output("available_slip_resistance_per_bolt", "φ·R_n or R_n/Ω for one bolt.", "N"),
            Output("utilization", "shear_force / available_slip_resistance (when the shear is given).", "1"),
            Output(
                "nominal_slip_resistance", "R_n for one bolt, before the tension factor.", "N", "R_n", intermediate=True
            ),
            Output(
                "tension_factor",
                "Reduction k_sc for applied tension; 1 without tension.",
                "1",
                "k_sc",
                intermediate=True,
            ),
        ),  # fmt: skip
        formulas=(
            "R_n = μ · D_u · h_f · T_b · n_s,   D_u = 1.13",
            "φ = 1.00, Ω = 1.50 (standard holes);   φ = 0.85, Ω = 1.76 (oversized);   φ = 0.70, Ω = 2.14 (long slots)",
            "k_sc = 1 − T / (D_u · T_b · n_b) (LRFD);   k_sc = 1 − 1.5 · T / (D_u · T_b · n_b) (ASD)",
        ),
        assumptions=(
            "All bolts are pretensioned to at least T_b and share the load equally.",
            "D_u = 1.13, the ratio of mean installed pretension to the specified minimum.",
        ),
        limitations=(
            "The surface class and the pretension table are not built in; give μ and T_b.",
            "Bearing-type checks of the same connection are separate (mechanical/B-22, B-23).",
        ),
        sources=(AISC_360_BOLTS,),
        related=("mechanical/B-19", "mechanical/B-22", "mechanical/B-23"),
        formula=_formula,
    )
)

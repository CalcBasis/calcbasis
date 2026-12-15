"""mechanical/P-612 — ASME B31.3 simplified check for exemption from formal flexibility analysis."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p602_restrained_thermal_stress import ELASTIC_MODULUS
from .p603_pressure_stresses import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-612"
K1_SI = 208_000.0  # (mm/m)², multiplies S_A/E_a; equals 30 (in/ft)² × 25.4²/0.3048²

B313_319_4_1 = Source(
    title="ASME B31.3, Process Piping, para. 319.4.1, formal analysis not required",
    license_status="method_cited",
    note="D·y/(L − U)² ≤ K_1 with K_1 = 208,000·S_A/E_a (mm/m)², or 30·S_A/E_a (in/ft)², for a system of uniform "
    "size with two anchors and no intermediate restraints, in service for no more than 7000 cycles. Restated "
    "from general knowledge of the code, not read against the current edition.",
)


def _formula(v, ctx):
    developed, straight = v["developed_length"], v["anchor_distance"]
    if developed <= straight:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the developed length ({developed:g} m) is not longer "
            f"than the straight distance between anchors ({straight:g} m), so the line has no offset to flex. "
            "No result is returned.",
            hint="A straight line between two anchors needs an expansion loop or joint (mechanical/P-602 "
            "shows the forces).",
        )
    value = v["outside_diameter"] * v["resultant_displacement"] / (developed - straight) ** 2
    limit = K1_SI * v["allowable_stress_range"] / (v["elastic_modulus"] * 1e3)
    passes = value <= limit
    if not passes:
        ctx.warn(
            "analysis_required",
            f"D·y/(L − U)² = {value:.1f} exceeds K_1 = {limit:.1f} (mm/m)²: the simplified criterion is not "
            "met and a flexibility analysis is required.",
        )
    if developed / straight > 2.5:
        ctx.warn(
            "unequal_leg_caution",
            f"L/U = {developed / straight:.2f} is above 2.5. The code cautions that the criterion is not "
            "reliable for unequal-leg U-bends and near-straight sawtooth runs in this range.",
        )
    return {
        "criterion_value": value,
        "criterion_limit": limit,
        "criterion_ratio": value / limit,
        "exempt": 1.0 if passes else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 simplified flexibility criterion",
        version="1.0.0",
        summary=(
            "The ASME B31.3 screening rule that exempts a simple two-anchor line from formal flexibility "
            "analysis: D·y/(L − U)² ≤ 208,000·S_A/E_a, with D the outside diameter, y the resultant "
            "displacement to be absorbed, L the developed length and U the straight distance between anchors."
        ),
        keywords=(
            "flexibility analysis not required",
            "Dy/(L-U)2",
            "simplified flexibility check",
            "319.4.1",
            "柔性判据",
            "免做应力分析",
            "简化柔性判别",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "resultant_displacement",
                "Resultant of the total displacements to be absorbed between the anchors: thermal growth of the "
                "anchor-to-anchor distance plus anchor movements.",
                unit="mm",
                symbol="y",
                hard_min=0.0,
            ),
            Param(
                "developed_length",
                "Developed length of the pipe between the anchors.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchor_distance",
                "Straight-line distance between the anchors.",
                unit="m",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_range",
                "Allowable displacement stress range S_A (mechanical/P-604). No default.",
                unit="MPa",
                symbol="S_A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ELASTIC_MODULUS,
        ),
        outputs=(
            Output("exempt", "1 if the criterion is met, 0 if a flexibility analysis is required.", "1"),
            Output("criterion_ratio", "Left side over the limit.", "1"),
            Output("criterion_value", "D·y/(L − U)² in (mm/m)².", "1", intermediate=True),
            Output("criterion_limit", "K_1 = 208,000·S_A/E_a in (mm/m)².", "1", "K_1", intermediate=True),
        ),
        formulas=(
            "K_1 = 208,000·S_A/E_a",
            "D·y/(L − U)² ≤ K_1",
        ),
        assumptions=(
            "Uniform pipe size, two anchors, no intermediate restraints, no more than 7000 cycles.",
            "E_a is the modulus at 21 °C; D and y in mm, L and U in m.",
        ),
        limitations=(
            "Says nothing about the loads on the anchors or equipment nozzles, which often govern.",
            "No general proof exists that the rule is always conservative; the code says so itself.",
            "Restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_319_4_1,),
        related=("mechanical/P-604", "mechanical/P-601", "mechanical/P-613"),
        formula=_formula,
    )
)

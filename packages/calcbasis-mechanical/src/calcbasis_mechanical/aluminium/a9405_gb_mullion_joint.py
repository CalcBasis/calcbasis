"""mechanical/A-9405 — movement joint of mullions (JGJ 102-2003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import bad, choice, load, passes, positive
from ._jgj import J102_NOTE, jgj102

CALC_ID = "mechanical/A-9405"


def _formula(v, ctx):
    heat = v["expansion"] * v["temperature_change"] * v["length"]
    needed = heat + v["tolerance"] + v["shortening"]
    least = max(15.0, needed)
    out = {"required_gap": least, "thermal_movement": heat, "movement": needed}
    uses = []
    if v["gap"] is not None:
        uses.append(least / v["gap"])
        out["gap_left"] = v["gap"] - needed
    if v["sleeve_length"] is not None:
        if v["section"] == "open":
            raise bad("The rule for the inner sleeve is for closed mullions.", "Leave out sleeve_length.")
        uses.append(250.0 / v["sleeve_length"])
    if v["section"] == "closed":
        out["least_sleeve"] = 250.0
    if uses:
        out["utilization"] = max(uses)
        passes(ctx, out["utilization"], "The joint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Movement joint and inner sleeve of curtain wall mullions (JGJ 102)",
        version="1.0.0",
        summary=(
            "Gap between the mullions of two storeys for heat, tolerance and shortening of the building, "
            "and the least length of the inner sleeve, by JGJ 102."
        ),
        keywords=(
            "curtain wall mullion expansion joint gap",
            "mullion splice sleeve length JGJ 102",
            "stack joint thermal movement aluminum mullion",
            "幕墙 立柱 伸缩缝 宽度",
            "立柱 芯柱 长度 250mm",
        ),
        inputs=(
            positive("length", "Length of mullion between two joints.", "mm", "L"),
            positive("temperature_change", "Yearly change of temperature of the mullion.", "delta_degC", "ΔT"),
            load("tolerance", "Allowance for making and fixing.", "mm", "d_1"),
            load("shortening", "Shortening of the building between the fixings under load.", "mm", "d_2"),
            choice(
                "section",
                "closed for a hollow mullion, open for an open one.",
                "closed",
                "open",
                default="closed",
                default_reason="Usual mullion.",
            ),
            positive("gap", "Gap to check.", "mm", "d", required=False),
            positive("sleeve_length", "Length of the inner sleeve to check.", "mm", "l_s", required=False),
            positive(
                "expansion",
                "Thermal expansion of the mullion.",
                "1/K",
                "α",
                default=2.3e-05,
                default_reason="Value of GB 50429 for aluminium.",
            ),
        ),
        outputs=(
            Output("required_gap", "Least gap.", "mm", "d_min"),
            Output("thermal_movement", "Movement by heat.", "mm", "d_T"),
            Output("movement", "All movements together.", "mm", "d_m"),
            Output("gap_left", "Gap that is left after all movements.", "mm", "d_r"),
            Output("least_sleeve", "Least length of the inner sleeve.", "mm", "l_min"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "d_T = α·ΔT·L",
            "d_m = d_T + d_1 + d_2",
            "d_min = max(15 mm, d_m)",
            "d_r = d − d_m, l_min = 250 mm (closed mullion)",
            "U = max(d_min/d, l_min/l_s)",
        ),
        assumptions=("The mullion hangs from one fixed point, so that all movement goes to one joint.",),
        limitations=(
            J102_NOTE,
            "The sleeve must fit tightly, and it may be fixed to one of the two mullions only.",
            ("The seal in the joint must be able to follow the movement; ask its maker for the largest strain."),
            "A year's change of 80 °C is a common value for facades in China.",
        ),
        sources=(
            jgj102("6.3.3 with commentary", "Gap between mullions, sleeve length and the movements to allow for."),
        ),
        related=(
            "mechanical/A-9401",
            "mechanical/A-9406",
            "mechanical/A-1301",
        ),
        formula=_formula,
    )
)

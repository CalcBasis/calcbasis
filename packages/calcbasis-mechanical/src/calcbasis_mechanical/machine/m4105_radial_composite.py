"""mechanical/M-4105 — radial composite tolerances of a cylindrical gear (ISO 1328-2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-4105"
ISO_1328_2 = Source(
    title="ISO 1328-2:2020, Cylindrical gears — ISO system of flank tolerance classification — Part 2: Double flank "
    "radial composite deviations",
    publisher="ISO, 2020",
    license_status="method_cited",
    section="Clauses 1 and 5, formulas (1) to (5)",
    url="https://cdn.standards.iteh.ai/samples/70386/51ddc47be1c84bb182c6a0b1f586652c/ISO-1328-2-2020.pdf",
    note="Read in the public preview, which holds all the formulas used here. Annex E with the worked examples is not part of it.",
)


def _formula(v, ctx):
    m = v["module"]
    z = whole(CALC_ID, v["teeth"], "the number of teeth", 3)
    r = whole(CALC_ID, v["tolerance_class"], "the tolerance class", 30)
    d = m * z / math.cos(math.radians(v["helix_angle"]))
    if d > 600.0 * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the reference diameter is {d:.6g} mm; the standard covers gears up to 600 mm.",
            hint="Agree the tolerances between manufacturer and purchaser.",
        )
    counted = min(z, 200)
    modifier = 5.0 * (1.0 - 1.12 ** ((1.0 - counted) / 1.12))
    tight = 2.0 ** (-modifier / 4.0)
    whole_gear = (0.08 * counted * m / math.cos(math.radians(v["helix_angle"])) + 64.0) * 2.0 ** ((r - 44) / 4.0)
    share = 1.0
    if v["sector_teeth"] is not None:
        zk = whole(CALC_ID, v["sector_teeth"], "the number of teeth in the sector", 2)
        if zk > z:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a sector of {zk} teeth does not fit on a full circle of {z}.",
                hint="Give teeth for the full circle and sector_teeth for the teeth that are there.",
            )
        if 3 * zk <= 2 * z:
            part = 1.5 * (zk - 1) / z
            share = (1.0 - part) * tight + part

    def micron(x):
        return math.floor(x + 0.5 + 1e-9)

    out = {
        "total_tolerance": micron(whole_gear * share),
        "tooth_tolerance": micron(whole_gear * tight),
        "reference_diameter": d,
        "class_modifier": modifier,
        "exact_total": whole_gear * share,
        "exact_tooth": whole_gear * tight,
    }
    for name, limit in (("measured_total", whole_gear * share), ("measured_tooth", whole_gear * tight)):
        if v[name] is not None:
            # smallest class whose rounded tolerance covers the measured value
            basis = limit / 2.0 ** ((r - 44) / 4.0)
            reached = next((c for c in range(30, 51) if micron(basis * 2.0 ** ((c - 44) / 4.0)) >= v[name]), None)
            if reached is None:
                ctx.warn("worse_than_r50", f"The value given for {name} is larger than class R50 permits.")
            else:
                out["reached_total_class" if name == "measured_total" else "reached_tooth_class"] = reached
                if reached > r:
                    ctx.warn("class_missed", f"The value given for {name} only meets class R{reached}, not R{r}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double flank test of a gear: radial composite tolerances (ISO 1328-2)",
        version="1.0.0",
        summary="Permitted total and tooth-to-tooth radial composite deviation in a double flank test for the classes R30 to R50, also for sector "
        "gears, and the class a measured gear reaches.",
        keywords=(
            "double flank test",
            "radial composite deviation",
            "tooth-to-tooth composite",
            "total composite error",
            "gear roll test",
            "sector gear tolerance",
            "ISO 1328-2",
            "GB/T 10095.2",
            "Fi''",
            "径向综合公差",
            "径向综合总偏差",
            "一齿径向综合偏差",
            "双面啮合检验",
            "齿轮双啮仪",
        ),
        inputs=(
            positive("module", "Normal module.", "mm", "m_n"),
            positive("teeth", "Number of teeth; for a sector gear of the full circle.", None, "z"),
            Param(
                "helix_angle",
                "Helix angle; 0 for a spur gear.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="spur gear",
                hard_min=0.0,
                hard_max=60.0,
                range_reason="steeper teeth are screws",
            ),
            Param(
                "tolerance_class",
                "Class number from 30 (finest) to 50. Four classes double the tolerance.",
                unit="1",
                symbol="R",
                default=44,
                default_reason="reference class of the formulas",
                hard_min=30,
                hard_max=50,
                range_reason="the standard has the classes R30 to R50",
            ),
            optional("sector_teeth", "Number of teeth of a sector gear.", None, "z_k"),
            optional("measured_total", "Measured total radial composite deviation.", "um", "F_id"),
            optional("measured_tooth", "Measured tooth-to-tooth radial composite deviation.", "um", "f_id"),
        ),
        outputs=(
            Output("total_tolerance", "Total radial composite tolerance.", "um", "F_idT"),
            Output("tooth_tolerance", "Tooth-to-tooth radial composite tolerance.", "um", "f_idT"),
            Output("reached_total_class", "Class reached by the measured total deviation.", "1", "R_F"),
            Output("reached_tooth_class", "Class reached by the measured tooth-to-tooth deviation.", "1", "R_f"),
            Output("reference_diameter", "Reference diameter.", "mm", "d"),
            Output("class_modifier", "Modifier for the number of teeth.", "1", "R_x", intermediate=True),
            Output("exact_total", "Total tolerance before rounding.", "um", "F_0", intermediate=True),
            Output("exact_tooth", "Tooth-to-tooth tolerance before rounding.", "um", "f_0", intermediate=True),
        ),
        formulas=(
            "z_c = min(z, 200), d = m_n·z/cos β; mm in, µm out",
            "R_x = 5·(1 − 1.12^((1 − z_c)/1.12))",
            "F_0 = (0.08·z_c·m_n/cos β + 64)·2^((R − 44)/4), f_0 = F_0/2^(R_x/4)",
            "z_k ≤ 2·z/3: F_0 times (1 − u)·2^(−R_x/4) + u, u = 1.5·(z_k − 1)/z",
            "F_idT and f_idT are F_0 and f_0 rounded to 1 µm",
        ),
        assumptions=("The gear is tested against a master gear with tight mesh.",),
        limitations=(
            "Gears with a reference diameter up to 600 mm and at least 3 teeth.",
            "The classes R30 to R50 are not the classes 1 to 11 of ISO 1328-1 and not the grades 4 to 12 of the withdrawn edition of 1997.",
            "The double flank test does not show single pitch, profile and helix deviations one by one.",
        ),
        sources=(ISO_1328_2,),
        related=("mechanical/M-4104", "mechanical/M-4106", "mechanical/M-4102"),
        formula=_formula,
    )
)

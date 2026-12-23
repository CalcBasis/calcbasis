"""mechanical/C-2209 — Presumed bearing pressure of rock and soil (FHWA, Hong Kong)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, hk_foundations, positive

CALC_ID = "mechanical/C-2209"
SCOPE = "Values for a first design from tables of the FHWA manual (2006) and the Hong Kong code (2017). They do not replace a site investigation."
KSF = 47.880259  # kPa for 1 kip/ft2
# Table 8-9, lower end of the range and value for use; the MPa values show that the unit is ksf
ROCKS = {
    "massive_crystalline": (120.0, 160.0),
    "foliated_metamorphic": (60.0, 70.0),
    "sedimentary": (30.0, 40.0),
    "weathered_or_broken": (16.0, 20.0),
    "compacted_shale": (16.0, 20.0),
}
RQD = ((0.0, 20.0), (25.0, 60.0), (50.0, 130.0), (75.0, 240.0), (90.0, 400.0), (100.0, 600.0))
CATEGORIES = {
    "1a": (10000.0, 10000.0),
    "1b": (7500.0, 7500.0),
    "1c": (5000.0, 5000.0),
    "1d": (3000.0, 3000.0),
    "2": (3000.0, 3000.0),
    "3": (1000.0, 1000.0),
    "4a": (500.0, 250.0),
    "4b": (300.0, 150.0),
    "4c": (100.0, 50.0),
    "5a": (300.0, 300.0),
    "5b": (150.0, 150.0),
    "5c": (80.0, 80.0),
}


def _needed(v, name, method):
    if v[name] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: method {method} also needs {name}.", hint="Give it, or choose another method."
        )
    return v[name]


def _formula(v, ctx):
    method, lower = v["method"], None
    if method == "fhwa_rock_type":
        low, use = ROCKS[_needed(v, "rock_type", method)]
        nominal, lower = use * KSF, low * KSF
        width = v["least_width"]
        if width is not None and width < 1.0:
            nominal, lower = nominal * width, lower * width
            ctx.warn(
                "small_footing",
                "The footing is narrower than 1 m. The value is multiplied by the width in metres (note 7 of the table).",
            )
    elif method == "rqd":
        value = _needed(v, "rqd", method)
        for (x1, y1), (x2, y2) in zip(RQD, RQD[1:], strict=False):
            if value <= x2:
                nominal = (y1 + (y2 - y1) * (value - x1) / (x2 - x1)) * KSF
                break
    else:
        dry, wet = CATEGORIES[_needed(v, "hk_category", method)]
        nominal = wet if v["ground_water"] == "submerged" else dry
    allowed = nominal
    strength = v["rock_strength"]
    if strength is not None and method != "hong_kong":
        allowed = min(nominal, 1000.0 * strength)
        if allowed < nominal:
            ctx.warn(
                "rock_strength_governs", "The compressive strength of the rock is lower than the value of the table."
            )
    elif strength is None and method == "rqd":
        ctx.warn(
            "rock_strength_unknown",
            "The value must not be above the compressive strength of the rock or the allowable stress of the concrete. Check both.",
        )
    if v["pressure"] is not None and v["pressure"] > allowed * (1.0 + 1e-9):
        ctx.warn("pressure_too_high", "The pressure below the footing is above the presumed value.")
    result = {"allowable_pressure": allowed, "table_value": nominal}
    if lower is not None:
        result["lower_value"] = lower
    if v["pressure"] is not None:
        result["utilization"] = 100.0 * v["pressure"] / allowed
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Presumed bearing pressure of rock and soil (FHWA, Hong Kong)",
        version="1.0.0",
        summary="Allowable bearing pressure for a first design without tests: rock by its kind or its RQD from the FHWA manual, rock and soil by the categories of the Hong Kong code.",
        keywords=(
            "没有试验时的地基承载力",
            "花岗岩地基承载力",
            "presumptive bearing capacity",
            "presumed bearing pressure",
            "allowable bearing pressure on rock",
            "RQD",
            "rock quality designation",
            "Peck",
            "Hong Kong foundation code",
            "推定承载力",
            "岩石地基允许承载力",
            "岩石质量指标",
            "香港地基守则",
            "假定容许承载力",
        ),
        inputs=(
            Param(
                "method",
                "Table: fhwa_rock_type (Table 8-9), rqd (Table 8-10, after Peck and others) or hong_kong (Table 2.1).",
                kind="choice",
                choices=("fhwa_rock_type", "rqd", "hong_kong"),
            ),
            Param(
                "rock_type",
                "For fhwa_rock_type. massive_crystalline: granite, basalt, gneiss, hard and sound; foliated_metamorphic: slate, schist; sedimentary: cemented shale, sandstone, limestone without cavities; weathered_or_broken: any rock with an RQD below 25 except shale; compacted_shale: shale in sound condition.",
                kind="choice",
                choices=(
                    "massive_crystalline",
                    "foliated_metamorphic",
                    "sedimentary",
                    "weathered_or_broken",
                    "compacted_shale",
                ),
                required=False,
            ),
            Param(
                "rqd",
                "For rqd: rock quality designation, mean over a depth of one footing width; of the poorer rock if it lies within half the width.",
                unit="percent",
                symbol="R_q",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "hk_category",
                "For hong_kong: category of Table 2.1. 1a to 1d granite and volcanic rock from fresh to moderately decomposed, 2 meta-sedimentary rock, 3 decomposed rock with N ≥ 200, 4a very dense, 4b dense and 4c medium dense sand and gravel, 5a very stiff, 5b stiff and 5c firm clay.",
                kind="choice",
                choices=("1a", "1b", "1c", "1d", "2", "3", "4a", "4b", "4c", "5a", "5b", "5c"),
                required=False,
            ),
            Param(
                "ground_water",
                "For sand and gravel in the Hong Kong table.",
                kind="choice",
                choices=("dry", "submerged"),
                default="submerged",
                default_reason="the lower value, on the safe side",
            ),
            positive(
                "rock_strength",
                "Uniaxial compressive strength of the intact rock. The FHWA values must not be above it.",
                "MPa",
                "q_u",
                False,
            ),
            positive("least_width", "Shorter side of the footing, for fhwa_rock_type.", "m", "B", False),
            positive("pressure", "Pressure below the footing from service loads.", "kPa", "p", False),
        ),
        outputs=(
            Output("allowable_pressure", "Presumed allowable pressure.", "kPa", "q_a"),
            Output("table_value", "Value of the table with the width.", "kPa", "q_t"),
            Output("lower_value", "Lower end of the range in Table 8-9.", "kPa", "q_l"),
            Output("utilization", "Pressure over the allowable value.", "percent", "η"),
        ),
        formulas=(
            "q_t: value for use from Table 8-9, for B < 1 m times B/(1 m)",
            "q_t: Table 8-10, linear in R_q between 0, 25, 50, 75, 90 and 100 %",
            "q_t: Table 2.1 of the Hong Kong code",
            "q_a = min(q_t, q_u) for the FHWA tables",
            "η = p/q_a",
        ),
        assumptions=(
            "The rock is level and has no joints on which it can slide.",
            "Settlement of a footing on sound rock under these values is mostly below 13 mm, as the manual says.",
        ),
        limitations=(
            SCOPE,
            "Table 8-9 is printed in tons per square foot, but its values in MPa (7.7 MPa for 160) fit kips per square foot. The lower, MPa, values are used.",
            "The FHWA manual advises against presumed values for soil in final design. For soil only the Hong Kong table is included; loose sand (below N = 10) has no fixed value there.",
            "The Hong Kong categories also ask for a core recovery and a strength, see the notes of Table 2.1; marble is excluded.",
            "Increases for depth and for wind or earthquake (notes 3 to 6 of Table 8-9) are not used.",
        ),
        sources=(
            fhwa_soils("8.4.8, Tables 8-9 and 8-10", "Presumed values by the kind of rock and by the RQD."),
            hk_foundations("2.2.2, Table 2.1", "Presumed allowable vertical bearing pressure."),
        ),
        related=(
            "mechanical/C-2103",
            "mechanical/C-2306",
            "mechanical/C-2303",
            "mechanical/C-1104",
        ),
        formula=_formula,
    )
)

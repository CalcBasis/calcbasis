"""mechanical/P-106 — absolute roughness of pipe walls by material (Moody 1944 data), with relative roughness."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-106"

MOODY_1944 = Source(
    title='L. F. Moody, "Friction Factors for Pipe Flow", Transactions of the ASME, vol. 66, pp. 671–684',
    publisher="ASME",
    year=1944,
    license_status="method_cited",
    note="Absolute roughness of new commercial pipe by material, published in feet and entered here as data. "
    "The values are the ones repeated in fluid mechanics textbooks and in Crane Technical Paper 410; they were "
    "entered from those and not checked against the 1944 paper itself.",
)

FOOT = 304.8  # mm

# material: (low, high) absolute roughness in feet, for new clean pipe. Equal values mean a single figure.
ROUGHNESS_FT: dict[str, tuple[float, float]] = {
    "drawn_tubing": (0.000005, 0.000005),
    "commercial_steel": (0.00015, 0.00015),
    "wrought_iron": (0.00015, 0.00015),
    "asphalted_cast_iron": (0.0004, 0.0004),
    "galvanized_iron": (0.0005, 0.0005),
    "cast_iron": (0.00085, 0.00085),
    "wood_stave": (0.0006, 0.003),
    "concrete": (0.001, 0.01),
    "riveted_steel": (0.003, 0.03),
}
MATERIALS = tuple(ROUGHNESS_FT)


def _formula(v, ctx):
    low, high = (x * FOOT for x in ROUGHNESS_FT[v["material"]])
    out = {"roughness": high, "roughness_low": low, "roughness_high": high}
    if high > low:
        ctx.warn(
            "roughness_range",
            f"This material is published as a range, {low:g} to {high:g} mm, depending on finish and joints. "
            "roughness is the upper end, which gives the higher pressure drop; use roughness_low where a low "
            "pressure drop is the unsafe direction (for example a flow or surge estimate).",
        )
    if v["inside_diameter"] is not None:
        rel = high / v["inside_diameter"]
        out["relative_roughness"] = rel
        if rel > 0.05:
            ctx.warn(
                "beyond_moody_chart",
                f"Relative roughness {rel:.3g} is above 0.05, the roughest curve of the Moody chart; friction "
                "factor correlations are not supported by data there.",
            )
    ctx.warn(
        "new_pipe_values",
        "These values are for new, clean pipe. Corrosion, scale and deposits raise the roughness in service, "
        "often several-fold; choose a higher value for old pipe from inspection or operating data.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipe wall roughness by material (Moody data)",
        version="1.0.0",
        summary=(
            "Absolute roughness of new commercial pipe for use in friction factor calculations, by material: "
            "drawn tubing, commercial steel, wrought iron, asphalted cast iron, galvanized iron, cast iron, wood "
            "stave, concrete and riveted steel. With the inside diameter it also returns the relative roughness "
            "ε/d. The material must be named: there is no default, because a wrong roughness changes a pressure "
            "drop by tens of percent without any sign of error."
        ),
        keywords=(
            "pipe roughness",
            "absolute roughness",
            "relative roughness",
            "Moody",
            "commercial steel roughness",
            "epsilon",
            "friction factor input",
            "管壁粗糙度",
            "绝对粗糙度",
            "相对粗糙度",
        ),
        inputs=(
            Param(
                "material",
                "Pipe material and finish. drawn_tubing covers drawn brass, copper, glass and smooth plastic "
                "pipe; commercial_steel is new welded or seamless steel pipe.",
                kind="choice",
                choices=MATERIALS,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe. Optional: if given, the relative roughness is returned.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "roughness",
                "Absolute roughness to use: the single published value, or the upper end of a published range.",
                "mm",
                "ε",
            ),
            Output("relative_roughness", "ε / d (only when inside_diameter is given).", "1", "ε/d"),
            Output(
                "roughness_low",
                "Lower end of the published range (equal to roughness for a single value).",
                "mm",
                intermediate=True,
            ),
            Output("roughness_high", "Upper end of the published range.", "mm", intermediate=True),
        ),
        formulas=(
            "table look-up of ε by material",
            "ε/d = ε / d",
        ),
        assumptions=("New, clean pipe in the condition tested for the published values.",),
        limitations=(
            "Stainless steel, lined pipe, hoses and aged or corroded pipe are not in the table. Stainless steel "
            "pipe is commonly taken as smoother than commercial steel, but no figure is given here because "
            "none was traced to a primary source.",
            "Equivalent sand-grain roughness for use with the Colebrook-White family of friction factor "
            "equations; it is not a measured surface finish (Ra).",
            "The values were entered from textbook reproductions of Moody's table and not checked against the "
            "1944 paper itself.",
        ),
        sources=(MOODY_1944,),
        related=("mechanical/P-105",),
        formula=_formula,
    )
)

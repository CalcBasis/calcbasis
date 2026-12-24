"""mechanical/C-8209 — First sizes of a turbine-generator frame foundation (IS 2974 Part 3, GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, is2974_3, not_negative, positive, statics

CALC_ID = "mechanical/C-8209"
SCOPE = "Rules for first sizes of IS 2974 (Part 3):1992, 8.3 to 8.6, or GB 50040-2020, 4.2.12."
# First two roots of cos(x) cosh(x) = 1, bending of a bar fixed at both ends.
ROOTS = (4.730040744862704, 7.853204624095838)


def _formula(v, ctx):
    indian = v["code"] == "is2974_3"
    result = {}

    def need(*names):
        if any(v[n] is None for n in names):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this check needs {' and '.join(names)}.",
                hint="Give all sizes of the part or none.",
            )

    if v["girder_span"] is not None:
        need("girder_depth", "girder_width")
        slim, tall = v["girder_span"] / v["girder_depth"], v["girder_depth"] / v["girder_width"]
        result |= {"girder_span_ratio": slim, "girder_depth_ratio": tall}
        if indian:
            bands = ((2.0, 3.0), (1.0, 3.0)) if v["girder"] == "turbine" else ((2.5, 3.5), (1.0, 1.5))
            if slim > bands[0][1] * (1.0 + 1e-9):
                ctx.warn("girder_too_shallow", f"Span over depth is {slim:.3g}, more than {bands[0][1]:.3g}.")
            elif slim < bands[0][0] * (1.0 - 1e-9):
                ctx.warn("girder_very_deep", f"Span over depth is {slim:.3g}, below the usual {bands[0][0]:.3g}.")
            if not bands[1][0] * (1.0 - 1e-9) <= tall <= bands[1][1] * (1.0 + 1e-9):
                ctx.warn(
                    "girder_width_outside_rule",
                    f"Depth over width is {tall:.3g}. The rule is {bands[1][0]:.3g} to {bands[1][1]:.3g}.",
                )
        else:
            least = max(v["girder_span"] / 5.0, 0.8)
            result["least_deck_depth"] = least
            if v["girder_depth"] < least * (1.0 - 1e-9):
                ctx.warn("girder_too_shallow", f"The deck needs at least {least:.4g} m.")
    if v["column_height"] is not None:
        need("column_depth", "column_width")
        height, deep, wide = v["column_height"], v["column_depth"], v["column_width"]
        if v["modulus"] is not None:
            # E in kPa, unit mass in t/m3: the root is a speed in m/s
            wave = math.sqrt(1000.0 * v["modulus"] / v["density"]) * deep / math.sqrt(12.0)
            tones = [root**2 / (2.0 * math.pi * height**2) * wave for root in ROOTS]
            result |= {"column_frequency_1": tones[0], "column_frequency_2": tones[1]}
            if v["speed"] is not None:
                near = min((60.0 * f / v["speed"] for f in tones), key=lambda r: abs(r - 1.0))
                result["column_frequency_ratio"] = near
                if abs(near - 1.0) < 0.2 * (1.0 - 1e-9):
                    ctx.warn(
                        "column_resonance",
                        f"A column frequency is {near:.4g} times the operating frequency. IS 2974 asks for 20 % distance.",
                    )
        if not indian:
            least = max(height / 10.0, 0.45)
            result["least_column_width"] = least
            if min(deep, wide) < least * (1.0 - 1e-9):
                ctx.warn("column_too_slender", f"The column needs at least {least:.4g} m.")
    if v["mat_thickness"] is not None:
        mat = v["mat_thickness"]
        if indian:
            if v["support"] == "soil":
                need("mat_span")
                least = 0.07 * v["mat_span"] ** (4.0 / 3.0)
                result["least_mat_thickness"] = least
        else:
            need("mat_length", "column_height", "girder_span")
            least = max(v["mat_length"] / 12.0, v["column_depth"], v["girder_depth"])
            result["least_mat_thickness"] = least
        if "least_mat_thickness" in result and mat < least * (1.0 - 1e-9):
            ctx.warn("mat_too_thin", f"The mat needs at least {least:.4g} m.")
        if v["mat_strip_width"] is not None:
            need("mat_span", "column_height")
            stiff = (
                v["mat_strip_width"]
                * mat**3
                / v["mat_span"]
                / (v["column_width"] * v["column_depth"] ** 3 / v["column_height"])
            )
            result["stiffness_ratio"] = stiff
            if stiff < 2.0 * (1.0 - 1e-9):
                ctx.warn("mat_not_stiff", f"The mat is {stiff:.3g} times as stiff as the column. IS 2974 asks for 2.")
    if v["load_offset"] is not None:
        need("mat_dimension")
        share = 100.0 * v["load_offset"] / v["mat_dimension"]
        result["eccentricity"] = share
        if share > 3.0 * (1.0 + 1e-9):
            ctx.warn("eccentricity_large", f"The eccentricity is {share:.3g} %. The limit is 3 %.")
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the sizes of a girder, a column or the mat.",
            hint="Each part can be checked alone.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="First sizes of a turbine-generator frame foundation (IS 2974 Part 3, GB 50040)",
        version="1.0.0",
        summary="Checks the first sizes of deck girders, columns and base mat of a frame foundation, with the two lowest bending frequencies of the column.",
        keywords=(
            "汽轮机框架基础 底板厚度",
            "base below a turbine frame thickness",
            "turbine foundation",
            "frame foundation",
            "preliminary sizing",
            "deck girder",
            "column frequency",
            "base mat",
            "raft thickness",
            "span to depth ratio",
            "eccentricity",
            "框架式基础",
            "汽轮发电机基础",
            "构造尺寸",
            "初步尺寸",
            "底板厚度",
            "柱自振频率",
            "顶板厚度",
            "GB 50040",
            "IS 2974",
        ),
        inputs=(
            Param(
                "code",
                "is2974_3 for the Indian rules, gb50040 for the Chinese ones.",
                kind="choice",
                choices=("is2974_3", "gb50040"),
            ),
            Param(
                "girder",
                "What the girder carries, for the Indian rules.",
                kind="choice",
                choices=("turbine", "generator"),
                default="turbine",
                default_reason="asks for the deeper girder, on the safe side",
            ),
            positive("girder_span", "Clear span of the girder or deck.", "m", "l_g", False),
            positive("girder_depth", "Depth of the girder or deck.", "m", "h_g", False),
            positive("girder_width", "Width of the girder.", "m", "b_g", False),
            positive("column_height", "Clear height of the column.", "m", "H_c", False),
            positive("column_depth", "Depth of the column in the direction of the vibration.", "m", "h_c", False),
            positive("column_width", "Width of the column across it.", "m", "b_c", False),
            positive("modulus", "Dynamic modulus of the concrete.", "MPa", "E_d", False),
            positive(
                "density",
                "Density of the reinforced concrete.",
                "t/m**3",
                "ρ_c",
                default=2.5,
                default_reason="usual for reinforced concrete",
            ),
            positive("speed", "Operating speed.", "rpm", "n", False),
            positive("mat_thickness", "Thickness of the base mat.", "m", "t_m", False),
            Param(
                "support",
                "soil or piles below the mat. The Indian rule for the thickness holds on soil only.",
                kind="choice",
                choices=("soil", "piles"),
                default="soil",
                default_reason="checks the thickness",
            ),
            positive("mat_span", "Mean of two neighbouring clear spans of the mat.", "m", "L_m", False),
            positive("mat_length", "Length of the mat.", "m", "L_t", False),
            positive(
                "mat_strip_width",
                "Width of the mat that belongs to one column, for the ratio of the stiffness.",
                "m",
                "b_m",
                False,
            ),
            not_negative(
                "load_offset",
                "Distance between the centre of the loads and the centre of the mat or piles.",
                "m",
                "e",
                False,
            ),
            positive("mat_dimension", "Dimension of the mat in the direction of this distance.", "m", "B_m", False),
        ),
        outputs=(
            Output("girder_span_ratio", "Span over depth of the girder.", "1", "r_g"),
            Output("girder_depth_ratio", "Depth over width of the girder.", "1", "r_b"),
            Output("least_deck_depth", "Least depth of the deck.", "m", "h_min"),
            Output("column_frequency_1", "First bending frequency of the column, fixed at both ends.", "Hz", "f_1"),
            Output("column_frequency_2", "Second bending frequency of the column.", "Hz", "f_2"),
            Output(
                "column_frequency_ratio",
                "Column frequency nearest to the speed, over the operating frequency.",
                "1",
                "r_f",
            ),
            Output("least_column_width", "Least side of the column.", "m", "b_min"),
            Output("least_mat_thickness", "Least thickness of the mat.", "m", "t_min"),
            Output("stiffness_ratio", "Bending stiffness of the mat over that of the column.", "1", "r_s"),
            Output("eccentricity", "Distance of the loads over the dimension of the mat.", "percent", "ε"),
        ),
        formulas=(
            "f_i = β_i²/(2·π·H_c²)·√(E_d·I_c/(ρ_c·A_c)), β_1 = 4.730, β_2 = 7.853",
            "t_min = 0.07·L_m^(4/3) (IS 2974, on soil)",
            "t_min = max(L_t/12, h_c, h_g) (GB 50040)",
            "r_s = (b_m·t_m³/L_m)/(b_c·h_c³/H_c)",
            "b_min = max(H_c/10, 0.45 m) (GB 50040)",
        ),
        assumptions=(
            "The column frequency is that of a bar with even mass, without the load on it.",
            "The stiffness ratio compares I/L of a mat strip with I/H of the column. The text does not define it closer.",
        ),
        limitations=(
            SCOPE,
            "First sizes only. The final sizes come from the vibration analysis and the strength check.",
            "The first rule for the mat in 8.5 of IS 2974, on its mass, is cut off in the text and not used.",
        ),
        sources=(
            is2974_3("8.3 to 8.6", "First sizes of deck, columns and mat, and the eccentricity."),
            gb50040("4.2.12", "Sizes of a frame foundation."),
            statics,
        ),
        related=(
            "mechanical/C-8201",
            "mechanical/C-8203",
            "mechanical/C-8208",
            "mechanical/C-8103",
        ),
        formula=_formula,
    )
)

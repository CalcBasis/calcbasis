"""mechanical/P-715 — ring deflection of a buried flexible pipe, modified Iowa formula."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-715"

IOWA = Source(
    title="Spangler, M. G., 'The Structural Design of Flexible Pipe Culverts', Iowa Engineering Experiment "
    "Station Bulletin 153 (1941); modified by Watkins and Spangler (1958) to use the modulus of soil reaction E′",
    license_status="method_cited",
    note="Δx = (D_l·W_s + W_L)·K·r³/(E·I + 0.061·E′·r³), with loads per unit length of pipe and the wall "
    "stiffness E·I per unit length. Written from memory; neither the bulletins nor AWWA M11 or M45, which use "
    "this formula, were consulted. AWWA M11 applies the lag factor to the whole load; here, as in AWWA M45, it "
    "is applied to the soil load only. With no live load the two are the same.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    t = v["wall_thickness"] * 1e-3
    if 2.0 * t >= d:
        raise CalcError(
            "invalid_value",
            "The wall thickness must be less than half the outside diameter.",
            hint="Check the units of wall_thickness and outside_diameter.",
        )
    r = (d - t) / 2.0
    wall = v["elastic_modulus"] * 1e9 * t**3 / 12.0
    soil = 0.061 * v["soil_reaction_modulus"] * 1e6 * r**3
    load = (v["deflection_lag_factor"] * v["soil_pressure"] + v["live_load_pressure"]) * 1e3 * d
    deflection = load * v["bedding_constant"] * r**3 / (wall + soil)
    ratio = deflection / d * 100.0
    out = {
        "deflection": deflection * 1e3,
        "deflection_ratio": ratio,
        "ring_stiffness": wall / r**3 * 1e-3,
        "soil_stiffness": 0.061 * v["soil_reaction_modulus"] * 1e3,
        "soil_share": soil / (wall + soil),
    }
    limit = v["allowable_deflection"]
    if limit is not None and ratio > limit:
        ctx.warn(
            "deflection_above_limit",
            f"The predicted deflection is {ratio:.2f} % of the diameter, above the allowable {limit:g} %. "
            "Improve the embedment (higher E′), increase the wall thickness or reduce the cover.",
        )
    if limit is None and ratio > 5.0:
        ctx.warn(
            "deflection_above_usual_limit",
            f"The predicted deflection is {ratio:.2f} % of the diameter. No allowable_deflection was given; "
            "usual limits are 2 to 5 % depending on lining and coating, and this is above all of them.",
        )
    if (d - t) / t < 20.0:
        ctx.warn(
            "thick_wall_pipe",
            f"D/t is about {(d - t) / t:.0f}: this pipe is stiff enough that the soil does little, and "
            "the Iowa formula, meant for thin flexible rings, is of limited use.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buried flexible pipe deflection (modified Iowa formula)",
        version="1.1.0",
        summary=(
            "Horizontal ring deflection of a buried flexible pipe under soil and live load by the modified "
            "Iowa formula, Δx = (D_l·W_s + W_L)·K·r³/(E·I + 0.061·E′·r³), as a length and as a percentage of "
            "the diameter, with the share of the resistance that comes from the soil."
        ),
        keywords=(
            "modified Iowa formula",
            "Spangler deflection",
            "flexible pipe deflection",
            "buried pipe ring deflection",
            "modulus of soil reaction",
            "埋地柔性管变形",
            "爱荷华公式",
            "管环变形率",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the bare pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness of the pipe.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the pipe material: about 207 GPa for steel. For plastics use the "
                "long-term (creep) modulus if the lag factor is taken as 1. No default.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "soil_pressure",
                "Vertical soil pressure at the top of the pipe, normally the prism pressure γ·H from mechanical/P-713.",
                unit="kPa",
                symbol="p_s",
                hard_min=0.0,
            ),
            Param(
                "live_load_pressure",
                "Vertical pressure at the top of the pipe from wheel or other live loads.",
                unit="kPa",
                symbol="p_L",
                default=0.0,
                default_reason="no traffic or surface load; under roads and railways give the live load pressure "
                "at pipe depth",
                hard_min=0.0,
            ),
            Param(
                "soil_reaction_modulus",
                "Modulus of soil reaction E′ of the embedment at the sides of the pipe. It depends on soil type "
                "and compaction, from under 1 MPa for dumped fine soil to 20 MPa for compacted crushed rock; "
                "take it from the project specification. No default.",
                unit="MPa",
                symbol="E′",
                hard_min=0.0,
                soft_max=21.0,
                range_reason="published design values of E′ stop at about 20 MPa (3000 psi) for compacted "
                "crushed rock.",
            ),
            Param(
                "deflection_lag_factor",
                "Factor for the growth of deflection with time as the sidefill consolidates. Values from 1.0 to "
                "1.5 are used; 1.0 is used when the prism load is taken as the soil load. No default.",
                symbol="D_l",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "bedding_constant",
                "Bedding constant K, from 0.083 for full support over the bottom half to 0.110 for a pipe on a "
                "flat bottom.",
                symbol="K",
                default=0.1,
                default_reason="0.1 is the value generally used for design when the bedding angle is not known",
                hard_min=0.083,
                hard_max=0.110,
            ),
            Param(
                "allowable_deflection",
                "Allowable deflection as a percentage of the diameter. Optional: when given, a warning is "
                "raised if it is exceeded. Limits depend on lining and coating (often 2 to 5 %).",
                unit="percent",
                symbol="δ_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("deflection", "Horizontal increase (vertical decrease) of the diameter.", "mm", "Δx"),
            Output("deflection_ratio", "Deflection as a percentage of the outside diameter.", "percent", "Δx/D"),
            Output("ring_stiffness", "Wall stiffness term E·I/r³.", "kPa", "EI/r³"),
            Output("soil_stiffness", "Soil stiffness term 0.061·E′.", "kPa", "0.061E′", intermediate=True),
            Output(
                "soil_share",
                "Share of the total resistance provided by the soil.",
                "1",
                "f_soil",
                intermediate=True,
            ),
        ),
        formulas=(
            "I = t³/12,   r = (D − t)/2",
            "W_s = p_s·D,   W_L = p_L·D",
            "Δx = (D_l·W_s + W_L)·K·r³/(E·I + 0.061·E′·r³)",
            "Δx/D in percent",
        ),
        assumptions=(
            "The pipe is a thin elastic ring of plain wall; lining and coating add no stiffness.",
            "The horizontal and vertical deflections are equal and small.",
            "The embedment is uniform along and around the pipe, with the E′ given.",
        ),
        limitations=(
            "The result is only as good as E′, which is an empirical value and varies with depth and "
            "workmanship; the scatter of measured deflections about the prediction is large.",
            "Mortar-lined or coated steel pipe has extra ring stiffness, which design manuals add to E·I; "
            "profile-wall and corrugated pipe need their own I. Neither is handled.",
            "Does not check wall buckling, wall crushing or handling stiffness, and does not include the "
            "re-rounding effect of internal pressure.",
        ),
        sources=(IOWA,),
        related=("mechanical/P-713", "mechanical/P-220", "mechanical/P-719"),
        formula=_formula,
    )
)

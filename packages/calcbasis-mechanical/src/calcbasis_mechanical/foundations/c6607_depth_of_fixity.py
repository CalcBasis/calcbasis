"""mechanical/C-6607 — Depth of fixity of a pile (FHWA GEC 9, IS 2911)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import ufc_mechanics
from ._gb import gec9, gec12, is2911, positive, zero
from ._lateral import between, fixity, moment_reduction

CALC_ID = "mechanical/C-6607"
SCOPE = "Follows FHWA GEC 9 (2018) and GEC 12 (2016), or IS 2911 (Part 1/Sec 2):2010. For first designs."


def _formula(v, ctx):
    clay, indian = v["soil"] == "clay", v["method"] == "is2911"
    rigidity, length, height = v["rigidity"], v["embedded_length"], v["free_length"]
    if clay:
        name = "subgrade_modulus" if indian else "undrained_strength"
        why = "IS 2911 takes k_1 of Table 4 for clay." if indian else "GEC 9 takes the undrained strength for clay."
    else:
        name, why = "modulus_growth", "Sand needs the growth of the soil modulus with depth."
    if v.get(name) is None:
        raise CalcError("missing_input", f"{CALC_ID}: {name} is missing.", hint=why)
    result = {}
    if not indian:
        near = v.get("spacing_ratio")
        share = 1.0 if near is None else between(near, (3.0, 8.0), (0.25, 1.0))
        soil = share * (144.0 * 0.465 * v[name] if clay else v[name] * 1000.0)
        stretch = (rigidity / soil) ** (0.25 if clay else 0.2)
        depth = (1.4 if clay else 1.8) * stretch
        result["modulus_share"] = share
        flexible, stiff = 4.0, 4.0
    else:
        if clay:
            if v.get("pile_width") is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: pile_width is missing.",
                    hint="IS 2911 needs the width of the pile in clay.",
                )
            soil = v[name] * 1000.0 * 0.3 / 1.5  # K·B
        else:
            soil = v[name] * 1000.0
        stretch = (rigidity / soil) ** (0.25 if clay else 0.2)
        raised = height / stretch
        if raised > 10.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the free length is {raised:.3g} times the stiffness length. The curves of IS 2911 end at 10.",
                hint="Shorten the free length, or use another method.",
            )
        depth = fixity(v["soil"], v["head"], raised) * stretch
        flexible, stiff = (3.5 if clay else 4.0), 2.0
    ratio = length / stretch
    if ratio <= stiff * (1.0 + 1e-9) and indian:
        ctx.warn(
            "short_pile",
            f"L is {ratio:.3g} times the stiffness length. The pile turns as a stiff body, and a depth of fixity does not exist.",
        )
    elif ratio < flexible * (1.0 - 1e-9):
        ctx.warn(
            "not_long",
            f"L is {ratio:.3g} times the stiffness length, less than {flexible:g}. The method is for long piles.",
        )
    result = {
        "fixity_depth": depth,
        "cantilever_length": height + depth,
        "stiffness_length": stretch,
        "length_ratio": ratio,
        **result,
    }
    if v.get("load") is not None:
        if not indian:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: only the method is2911 gives a movement and a moment.",
                hint="Leave out load, or choose is2911.",
            )
        whole, load, fixed = height + depth, v["load"], v["head"] == "fixed"
        end = load * whole / (2.0 if fixed else 1.0)
        reduce = moment_reduction(v["soil"], v["head"], raised)
        result |= {
            "head_movement": 1000.0 * load * whole**3 / ((12.0 if fixed else 3.0) * rigidity),
            "end_moment": end,
            "reduction_factor": reduce,
            "largest_moment": reduce * end,
        }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Depth of fixity of a pile (FHWA GEC 9, IS 2911)",
        version="1.0.0",
        summary="Depth below the ground at which a pile under a lateral load can count as fixed, the length of the equal cantilever, and to IS 2911 also the head movement and the moment.",
        keywords=(
            "where a pile is fixed below the ground",
            "桩在地面以下多深算固定",
            "地面以下固定点",
            "depth of fixity",
            "point of fixity",
            "equivalent cantilever",
            "unsupported pile",
            "pile bent",
            "buckling length of a pile",
            "lateral load",
            "virtual fixity",
            "嵌固深度",
            "等效嵌固点",
            "等效悬臂长度",
            "高桩",
            "桩的计算长度",
            "水平受荷桩",
            "IS 2911",
            "GEC 9",
        ),
        inputs=(
            Param(
                "method",
                "Method: fhwa (GEC 9, after AASHTO), or is2911 (Annex C).",
                kind="choice",
                choices=("fhwa", "is2911"),
                default="fhwa",
                default_reason="the simpler method",
            ),
            Param(
                "soil",
                "Soil: sand (also normally loaded clay), or stiff clay whose stiffness stays the same with depth.",
                kind="choice",
                choices=("sand", "clay"),
            ),
            positive("rigidity", "Bending stiffness of the pile about its weak axis.", "kN*m**2", "EI"),
            positive("embedded_length", "Length of the pile in the ground.", "m", "L"),
            zero(
                "free_length",
                "Length of the pile above the ground, up to the load.",
                "m",
                "e",
                "the load acts at the ground",
            ),
            positive("modulus_growth", "Sand: growth n_h of the soil modulus with depth.", "MN/m**3", "n_h", False),
            positive("undrained_strength", "Clay, fhwa: undrained shear strength.", "kPa", "s_u", False),
            positive(
                "subgrade_modulus",
                "Clay, is2911: modulus k_1 for a plate of 300 mm (Table 4).",
                "MN/m**3",
                "k_1",
                False,
            ),
            positive("pile_width", "Clay, is2911: width or diameter of the pile.", "m", "B", False),
            positive(
                "spacing_ratio",
                "Fhwa: spacing of the piles over their width. Without it a single pile.",
                "1",
                "s/b",
                False,
            ),
            Param(
                "head",
                "Is2911: head of the pile, free or held against turning.",
                kind="choice",
                choices=("free", "fixed"),
                default="free",
                default_reason="the weaker case",
            ),
            positive("load", "Is2911: lateral load at the head.", "kN", "H", False),
        ),
        outputs=(
            Output("fixity_depth", "Depth of fixity below the ground.", "m", "z_f"),
            Output("cantilever_length", "Length of the equal cantilever.", "m", "L_e"),
            Output("stiffness_length", "Stiffness length of the pile and the soil.", "m", "T"),
            Output("length_ratio", "Embedded length over the stiffness length.", "1", "L/T"),
            Output("modulus_share", "Part of the soil modulus that is left in a group.", "1", "k_s"),
            Output("head_movement", "Movement of the head.", "mm", "y"),
            Output("end_moment", "Moment at the fixed end of the cantilever.", "kN*m", "M_F"),
            Output("reduction_factor", "Factor on that moment.", "1", "m"),
            Output("largest_moment", "Largest moment in the pile.", "kN*m", "M"),
        ),
        formulas=(
            "L_e = e + z_f",
            "fhwa, sand: z_f = 1.8·T, T = (EI/(k_s·n_h))^0.2",
            "fhwa, clay: z_f = 1.4·T, T = (EI/(k_s·E_s))^0.25, E_s = 67·s_u",
            "s/b ≤ 3: k_s = 0.25; s/b ≥ 8: k_s = 1; linear between",
            "is2911, sand: T = (EI/n_h)^0.2, z_f/T from Fig. 4",
            "is2911, clay: T = (EI/(K·B))^0.25, K = k_1/1.5·(0.3 m/B), z_f/T from Fig. 4",
            "free head: y = H·L_e³/(3·EI), M_F = H·L_e",
            "fixed head: y = H·L_e³/(12·EI), M_F = H·L_e/2",
            "M = m·M_F, m from Fig. 5",
        ),
        assumptions=(
            "Figures 4 and 5 of IS 2911 are read at 6 to 8 points with straight lines between them. The reading error is about 1 % for z_f and 3 % for m.",
            "Fig. 5 ends at e/T = 2 for a fixed head. Above that the full moment counts (m = 1).",
            "The manual writes E_s = 0.465·s_u with E_s in ksi and s_u in ksf. That is E_s = 67·s_u in equal units.",
            "For fhwa the embedded length must be at least four stiffness lengths. GEC 9 prints the cantilever length there; UFC 3-220-20, 6-6.4, uses the embedded length, as here.",
        ),
        limitations=(
            SCOPE,
            "For first designs. GEC 9 asks for a p-y analysis in the final design.",
            "GEC 12, Table 8-4, gives n_h for dry and wet sand: loose 9.4 and 4.7, medium 25 and 13, dense 63 and 31 MN/m³. IS 2911, Table 3, gives lower values, up to 20 MN/m³.",
            "IS 2911, Table 4, gives k_1 from 4.5 MN/m³ in soft clay to 72 MN/m³ in hard clay.",
            "In rock GEC 9 sets the depth of fixity at half the diameter below the top of the rock.",
        ),
        sources=(
            gec9("6.7.2, equations 6-18 to 6-22", "Depth of fixity and equal cantilever."),
            gec12("8.3.1, equations 8-6 to 8-8, Table 8-4", "The same formulas and values for sand."),
            is2911("Annex C, Tables 3 to 5, Fig. 4 and 5", "Stiffness lengths, depth of fixity, movement and moment."),
            ufc_mechanics("6-6.4", "Limits for long and short piles."),
        ),
        related=(
            "mechanical/C-6602",
            "mechanical/C-6606",
            "mechanical/C-6612",
        ),
        formula=_formula,
    )
)

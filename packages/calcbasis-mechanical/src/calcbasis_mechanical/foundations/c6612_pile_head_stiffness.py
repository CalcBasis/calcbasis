"""mechanical/C-6612 — Stiffness of a pile head for a structural model (FHWA GEC 3, EN 1998-5)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import en1998, gec3
from ._gb import positive, zero

CALC_ID = "mechanical/C-6612"
SCOPE = "Follows FHWA GEC 3 (2011), 10.6, or EN 1998-5:2004, Annex C (informative). Linear springs for a long pile."
_MODELS = {
    "linear": ((0.60, 0.35), (0.14, 0.80), (0.17, 0.60)),
    "square_root": ((0.79, 0.28), (0.15, 0.77), (0.24, 0.53)),
    "constant": ((1.08, 0.21), (0.16, 0.75), (0.22, 0.50)),
}


def _formula(v, ctx):
    result = {}
    if v["method"] == "gec3":
        if v.get("rigidity") is None or v.get("modulus_growth") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: gec3 needs rigidity and modulus_growth.",
                hint="For the soil modulus of EN 1998-5 choose en1998.",
            )
        ei = v["rigidity"]
        stretch = (ei / (1000.0 * v["modulus_growth"])) ** 0.2
        side, turn, both = 1.0765 * ei / stretch**3, 1.499 * ei / stretch, 0.999 * ei / stretch**2
        result["stiffness_length"] = stretch
        if v.get("pile_length") is not None and v["pile_length"] < 4.0 * stretch * (1.0 - 1e-9):
            ctx.warn(
                "short_pile",
                f"The pile is only {v['pile_length'] / stretch:.3g} stiffness lengths long. The formulas are for long piles, from about 4.",
            )
    else:
        if any(v.get(n) is None for n in ("pile_diameter", "pile_modulus", "soil_modulus")):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: en1998 needs pile_diameter, pile_modulus and soil_modulus.",
                hint="For a known bending stiffness choose gec3.",
            )
        d, es = v["pile_diameter"], 1000.0 * v["soil_modulus"]
        ratio = v["pile_modulus"] / v["soil_modulus"]
        side, turn, both = (
            a * ratio**n * d**k * es for (a, n), k in zip(_MODELS[v["soil_model"]], (1, 3, 2), strict=True)
        )
        if ratio < 100.0:
            ctx.warn("soft_pile", "The pile is less than 100 times stiffer than the soil. Check the moduli.")
    result = {
        "lateral_stiffness": side,
        "rotational_stiffness": turn,
        "coupling_stiffness": both,
        "free_head_stiffness": side - both**2 / turn,
        **result,
    }
    axial = [v.get(n) for n in ("axial_rigidity", "axial_load", "pile_length")]
    if v.get("axial_rigidity") is not None or v.get("axial_load") is not None:
        if any(x is None for x in axial):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the spring along the pile needs axial_rigidity, axial_load and pile_length.",
                hint="Leave out all three if you only need the lateral springs.",
            )
        ea, load, length = axial
        shortening = 1000.0 * load * length / ea
        slip = v["stiff_pile_movement"]
        middle = slip + 0.5 * shortening
        result |= {"axial_stiffness": 1000.0 * load / middle, "head_settlement": middle, "full_shortening": shortening}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness of a pile head for a structural model (FHWA GEC 3, EN 1998-5)",
        version="1.0.0",
        summary="Spring values of a single pile for a structural model: sideways, turning, the coupling of both, and along the pile, to FHWA GEC 3, 10.6, or EN 1998-5, Annex C.",
        keywords=(
            "pile head stiffness",
            "pile spring",
            "foundation spring",
            "lateral stiffness",
            "rotational stiffness",
            "coupled stiffness",
            "soil structure interaction",
            "seismic model",
            "桩顶刚度",
            "桩基弹簧",
            "水平刚度",
            "转动刚度",
            "耦合刚度",
            "竖向刚度",
            "结构模型",
            "EN 1998-5",
            "GEC 3",
        ),
        inputs=(
            Param(
                "method",
                "Formulas: gec3 (soil modulus that grows evenly with depth), or en1998 (three kinds of soil).",
                kind="choice",
                choices=("gec3", "en1998"),
                default="gec3",
                default_reason="it takes any pile section",
            ),
            positive("rigidity", "Gec3: bending stiffness of the pile.", "kN*m**2", "EI", False),
            positive(
                "modulus_growth",
                "Gec3: growth f of the soil modulus with depth, mean of the upper five pile widths.",
                "MN/m**3",
                "f",
                False,
            ),
            positive("pile_diameter", "En1998: diameter of the pile.", "m", "d", False),
            positive(
                "pile_modulus", "En1998: elastic modulus of the pile, for a full round section.", "MPa", "E_p", False
            ),
            positive(
                "soil_modulus", "En1998: elastic modulus of the soil at a depth of one diameter.", "MPa", "E_s", False
            ),
            Param(
                "soil_model",
                "En1998: how the soil modulus grows with depth: linear, with the square root, or constant.",
                kind="choice",
                choices=("linear", "square_root", "constant"),
                default="linear",
                default_reason="sand and normally loaded clay",
            ),
            positive(
                "pile_length",
                "Length of the pile, for the spring along the pile and the check of its length.",
                "m",
                "L",
                False,
            ),
            positive(
                "axial_rigidity",
                "Elastic modulus times area of the pile, for the spring along the pile.",
                "kN",
                "EA",
                False,
            ),
            positive("axial_load", "Expected load along the pile, 50 to 70 % of its ultimate load.", "kN", "Q", False),
            zero(
                "stiff_pile_movement",
                "Movement at that load if the pile itself did not shorten (load transfer curves).",
                "mm",
                "δ_r",
                "the soil does not give way",
            ),
        ),
        outputs=(
            Output(
                "lateral_stiffness", "Force per sideways movement, with the head held against turning.", "kN/m", "K_HH"
            ),
            Output("rotational_stiffness", "Moment per radian, with the head held against moving.", "kN*m", "K_MM"),
            Output("coupling_stiffness", "Coupling of force and turning, without its sign.", "kN", "K_HM"),
            Output("free_head_stiffness", "Force per sideways movement of a head that can turn.", "kN/m", "K_free"),
            Output("stiffness_length", "Stiffness length of the pile and the soil.", "m", "T"),
            Output("axial_stiffness", "Force per movement along the pile.", "kN/m", "K_V"),
            Output("head_settlement", "Settlement of the head at the axial load.", "mm", "δ"),
            Output("full_shortening", "Shortening if the whole load reached the tip.", "mm", "δ_c"),
        ),
        formulas=(
            "gec3: T = (EI/f)^0.2",
            "gec3: K_HH = 1.0765·EI/T³, K_MM = 1.499·EI/T, K_HM = 0.999·EI/T²",
            "en1998, linear: K_HH = 0.60·d·E_s·r^0.35, K_MM = 0.14·d³·E_s·r^0.80",
            "en1998, linear: K_HM = 0.17·d²·E_s·r^0.60, r = E_p/E_s",
            "square root: 0.79·r^0.28, 0.15·r^0.77, 0.24·r^0.53",
            "constant: 1.08·r^0.21, 0.16·r^0.75, 0.22·r^0.50",
            "K_free = K_HH − K_HM²/K_MM",
            "K_V = Q/δ, δ = δ_r + δ_c/2, δ_c = Q·L/(E·A)",
        ),
        assumptions=(
            "The load at the head is K_HH·y + K_HM·θ, the moment is K_HM·y + K_MM·θ. EN 1998-5 writes K_HM with a minus sign; the sign depends on the axes of the model.",
            "The spring along the pile is the mean of a stiff pile and a pile that takes the full load to its tip (GEC 3, 10.6.2, steps 2 to 5).",
            "A mean between the two curves is the first estimate of the manual. A pile that stands on its tip is softer, a friction pile under a small load is stiffer.",
        ),
        limitations=(
            SCOPE,
            "A single vertical pile with its head at the ground. Piles in a group shade each other, which these values leave out.",
            "The charts of GEC 3 are for piles up to 0.6 m wide.",
            "The springs are linear. Soil that yields or liquefies makes them softer; try a range of soil values.",
            "For a hollow or cracked pile in en1998, use the modulus that gives the right bending stiffness with a full round section.",
        ),
        sources=(
            gec3("10.6.1, Figures 10-15 to 10-18", "Lateral, rotational and coupled stiffness."),
            gec3("10.6.2, equation 10-2", "Stiffness along the pile."),
            en1998("Annex C, Table C.1", "Stiffness of flexible piles in three soil models."),
        ),
        related=(
            "mechanical/C-6602",
            "mechanical/C-6607",
            "mechanical/C-6705",
        ),
        formula=_formula,
    )
)

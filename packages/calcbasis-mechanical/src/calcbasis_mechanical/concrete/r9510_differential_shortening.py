"""mechanical/R-9510 — Shortening of columns and walls in a tall building."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    CYLINDER,
    ES,
    SCOPE_EN,
    check_range,
    en1992,
    en_modulus,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-9510"


def _settle(load, height, concrete, steel, modulus, creep, shrink, storeys, levelled):
    """Shortening in mm at every floor, from 1 to the roof, and the stress of the concrete at the foot at the end.

    load: force that every floor adds, in N. creep and shrink count for what happens after the member gets its load.
    """
    soft = modulus / (1.0 + creep)
    stiff = soft * concrete + ES * steel
    dry = shrink * soft * concrete / stiff
    result = []
    total = 0.0
    for k in range(1, storeys + 1):
        if levelled:
            strain = (storeys - k + 1) * load / stiff
            before = sum(k - i for i in range(1, k + 1)) * load
            slow = before * (1.0 / stiff - 1.0 / (modulus * concrete + ES * steel))
            result.append(height * (k * strain + slow + k * dry))
        else:
            total += height * ((storeys - k + 1) * load / stiff + dry)
            result.append(total)
    strain = storeys * load / stiff + dry
    return result, soft * (strain - shrink)


def _formula(v, ctx):
    storeys = round(v["storeys"])
    height = v["storey_height"] * 1000.0
    fits = v["levelling"] == "every_floor"
    modulus = en_modulus(v["concrete_strength"])
    check_range("en1992", v["concrete_strength"], None, CALC_ID)
    lists = []
    stresses = []
    for name in ("column", "wall"):
        steel = v[f"{name}_steel"]
        concrete = v[f"{name}_area"] - steel
        if concrete <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bars of the {name} are larger than its section.",
                hint="Both areas are in mm².",
            )
        moves, stress = _settle(
            v[f"{name}_load"] * 1000.0,
            height,
            concrete,
            steel,
            modulus,
            v[f"{name}_creep"],
            v[f"{name}_shrinkage"] / 1000.0,
            storeys,
            fits,
        )
        lists.append(moves)
        stresses.append(v[f"{name}_load"] * 1000.0 * storeys / (concrete + ES / modulus * steel))
    column, wall = lists
    gaps = [a - b for a, b in zip(column, wall, strict=True)]
    worst = max(range(storeys), key=lambda i: abs(gaps[i]))
    result = {
        "largest_difference": gaps[worst],
        "worst_floor": float(worst + 1),
        "column_shortening": column[worst],
        "wall_shortening": wall[worst],
        "roof_difference": gaps[-1],
        "column_roof": column[-1],
        "wall_roof": wall[-1],
        "column_stress": stresses[0],
        "wall_stress": stresses[1],
    }
    if v["beam_span"] is not None:
        length = v["beam_span"] * 1000.0
        result["slope"] = 1000.0 * abs(gaps[worst]) / length
        if v["beam_inertia"] is not None:
            stiff = modulus / (1.0 + v["beam_creep"]) * v["beam_inertia"] * 1e4
            result["beam_moment"] = 6.0 * stiff * abs(gaps[worst]) / length**2 / 1e6
    elif v["beam_inertia"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: beam_inertia needs beam_span.",
            hint="Give the clear span between column and core.",
        )
    if max(stresses) > 0.45 * v["concrete_strength"]:
        ctx.warn("high_stress", "The concrete is above 0.45 of its strength, so it creeps more than this page says.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shortening of columns and walls in a tall building",
        version="1.0.0",
        summary="How much more the columns of a tall building get shorter than its core, from load, creep and shrinkage, at every floor, and the bending this puts into a stiff beam between them.",
        keywords=(
            "differential shortening",
            "column shortening",
            "core wall",
            "creep",
            "shrinkage",
            "tall building",
            "levelling",
            "EN 1992-1-1",
            "竖向变形差",
            "柱压缩",
            "核心筒",
            "徐变",
            "收缩",
            "施工找平",
            "超高层",
        ),
        inputs=(
            Param(
                "storeys",
                "Number of floors, with the roof.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=2,
                hard_max=200,
            ),
            positive("storey_height", "Height of a storey.", "m", "h_s"),
            CYLINDER,
            Param(
                "levelling",
                "every_floor: every floor is built level, so only what comes later counts. none: no levelling.",
                kind="choice",
                choices=("every_floor", "none"),
                default="every_floor",
                default_reason="the usual way to build",
            ),
            positive("column_load", "Load that every floor adds to the column, long lasting part.", "kN", "p_c"),
            positive("column_area", "Section of the column.", "mm**2", "A_1"),
            positive("column_steel", "Bars of the column.", "mm**2", "A_s1"),
            not_negative("column_creep", "Creep coefficient of the column.", "1", "φ_1"),
            not_negative("column_shrinkage", "Shrinkage of the column after the floor is built.", "mm/m", "ε_1"),
            positive("wall_load", "Load that every floor adds to the core or wall, long lasting part.", "kN", "p_w"),
            positive("wall_area", "Section of the core or wall.", "mm**2", "A_2"),
            positive("wall_steel", "Bars of the core or wall.", "mm**2", "A_s2"),
            not_negative("wall_creep", "Creep coefficient of the core or wall.", "1", "φ_2"),
            not_negative("wall_shrinkage", "Shrinkage of the core or wall after the floor is built.", "mm/m", "ε_2"),
            positive("beam_span", "Clear span of the beam between column and core.", "m", "l_b", False),
            positive(
                "beam_inertia", "Second moment of area of this beam, cracked if it is cracked.", "cm**4", "I_b", False
            ),
            Param(
                "beam_creep",
                "Creep coefficient of the beam.",
                unit="1",
                symbol="φ_b",
                default=0.0,
                default_reason="the moment at the start",
                hard_min=0.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("largest_difference", "Column shortening less wall shortening at the worst floor.", "mm", "Δ"),
            Output("worst_floor", "This floor, counted from the bottom.", "1", "k_m"),
            Output("column_shortening", "Shortening of the column at this floor.", "mm", "δ_1"),
            Output("wall_shortening", "Shortening of the wall at this floor.", "mm", "δ_2"),
            Output("roof_difference", "Difference at the roof.", "mm", "Δ_n"),
            Output("column_roof", "Shortening of the column at the roof.", "mm", "δ_1n"),
            Output("wall_roof", "Shortening of the wall at the roof.", "mm", "δ_2n"),
            Output("column_stress", "Stress of the concrete at the foot of the column before creep.", "MPa", "σ_1"),
            Output("wall_stress", "The same for the wall.", "MPa", "σ_2"),
            Output("slope", "Slope of the floor between them.", "mm/m", "i"),
            Output("beam_moment", "Moment at each end of the beam from this difference.", "kN*m", "M_b"),
        ),
        formulas=(
            "E_c = 22000·[(f_ck + 8)/10]^0.3 MPa, E_e = E_c/(1 + φ)",
            "S_0 = E_c·A_c + E_s·A_s, S = E_e·A_c + E_s·A_s, ε_d = ε_cs·E_e·A_c/S",
            "levelled: δ(k) = h_s·[k·(n − k + 1)·p/S + (k·(k − 1)/2)·p·(1/S − 1/S_0) + k·ε_d]",
            "not levelled: δ(k) = h_s·Σ[(n − i + 1)·p/S + ε_d], i = 1 to k",
            "Δ(k) = δ_1(k) − δ_2(k), Δ is the largest over all floors",
            "M_b = 6·E_c/(1 + φ_b)·I_b·|Δ|/l_b²",
        ),
        assumptions=(
            "Sections, loads and storeys are the same over the whole height.",
            "With levelling, the elastic part of the loads that were there before a floor was built is hidden by the concrete of that floor. The creep from these loads still counts in full.",
            "Bars and concrete stay together, so the bars slow the creep and the shrinkage. The simple modulus E_c/(1 + φ) is used for this.",
            "The column and the wall do not hold each other. A stiff beam between them makes the real difference a little smaller.",
            "E_s = 200 GPa.",
        ),
        limitations=(
            SCOPE_EN,
            "Take the creep and shrinkage from the pages for them, for the thickness and age of each member. Shrinkage here is only the part after the floor is built.",
            "For the design of a very tall building follow the real order of building with changing sections and loads.",
        ),
        sources=(
            en1992("3.1.3, 3.1.4 and Table 3.1", "Modulus and creep."),
            statics,
        ),
        related=(
            "mechanical/R-1101",
            "mechanical/R-1102",
            "mechanical/R-9501",
        ),
        formula=_formula,
    )
)

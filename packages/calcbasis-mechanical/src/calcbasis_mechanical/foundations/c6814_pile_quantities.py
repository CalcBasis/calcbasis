"""mechanical/C-6814 — Concrete and steel quantities of bored piles."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import positive, statics, zero

CALC_ID = "mechanical/C-6814"
SCOPE = "Geometry, not tied to one code. The rules for measuring in a contract may differ."
_STEEL = 7850.0


def _formula(v, ctx):
    d, length = v["diameter"], v["pile_length"]
    count = v["pile_count"]
    shaft = math.pi / 4.0 * d * d * length
    head = math.pi / 4.0 * d * d * v["extra_height"]
    base = 0.0
    big = v["base_diameter"]
    if big is not None:
        if big < d or v["base_height"] is None:
            raise CalcError(
                "missing_input" if v["base_height"] is None else "invalid_value",
                f"{CALC_ID}: an enlarged base needs base_height and a base_diameter above the diameter.",
                hint="base_height is the height of the cone.",
            )
        if v["base_height"] + v["base_foot"] > length:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the base is higher than the pile is long.",
                hint="The base is part of pile_length.",
            )
        cone = (
            math.pi / 12.0 * v["base_height"] * (big * big + big * d + d * d)
            + math.pi / 4.0 * big * big * v["base_foot"]
        )
        base = cone - math.pi / 4.0 * d * d * (v["base_height"] + v["base_foot"])
    elif v["base_height"] is not None or v["base_foot"] > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an enlarged base needs base_diameter.",
            hint="Leave base_height and base_foot out for a straight pile.",
        )
    net = shaft + base
    placed = (net + head) * v["filling_factor"]

    def weight(size: float) -> float:
        return math.pi / 4.0 * (size / 1000.0) ** 2 * _STEEL

    inner = d - 2.0 * v["cover"] / 1000.0
    ring = inner - v["spiral_diameter"] / 1000.0
    if ring <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the cover leaves no room for the cage.",
            hint="Cover and bar sizes are in mm, the diameter in m.",
        )
    cage = v["cage_length"]
    if cage > length + v["bar_projection"] + v["extra_height"] + 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the cage is longer than the pile with its projecting bars.",
            hint="cage_length includes bar_projection.",
        )
    laps = 0.0 if v["bar_stock"] is None else max(math.ceil(cage / v["bar_stock"] - 1e-9) - 1.0, 0.0)
    main = v["bar_count"] * (cage + laps * v["lap_length"]) * weight(v["bar_diameter"])
    wound = cage - v["bar_projection"]
    if v["dense_length"] > wound + 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: dense_length is longer than the part of the cage with a spiral.",
            hint="The spiral ends where the bars leave the concrete.",
        )
    pitch = v["spiral_pitch"] / 1000.0
    dense = pitch if v["dense_pitch"] is None else v["dense_pitch"] / 1000.0
    turn = math.pi * ring
    spiral = v["dense_length"] / dense * math.hypot(turn, dense) + (wound - v["dense_length"]) / pitch * math.hypot(
        turn, pitch
    )
    coil = spiral * weight(v["spiral_diameter"])
    stiff = 0.0
    if v["ring_diameter"] is not None:
        rings = math.floor(wound / v["ring_spacing"] + 1e-9) + 1.0
        radius = inner - 2.0 * (v["spiral_diameter"] + v["bar_diameter"]) / 1000.0 - v["ring_diameter"] / 1000.0
        stiff = rings * (math.pi * radius + 10.0 * v["ring_diameter"] / 1000.0) * weight(v["ring_diameter"])
    steel = main + coil + stiff
    ratio = 100.0 * v["bar_count"] * v["bar_diameter"] ** 2 / (1000.0 * d) ** 2
    return {
        "concrete_net": net,
        "concrete_placed": placed,
        "steel_mass": steel,
        "steel_per_volume": steel / net,
        "all_concrete": count * placed,
        "all_steel": count * steel / 1000.0,
        "main_mass": main,
        "spiral_mass": coil,
        "ring_mass": stiff,
        "spiral_length": spiral,
        "lap_count": laps,
        "steel_ratio": ratio,
        "spoil": count * net,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Concrete and steel quantities of bored piles",
        version="1.0.0",
        summary="Concrete volume with overbreak and cut-off, enlarged base, main bars with laps, spiral and stiffener rings for one bored pile and for all piles.",
        keywords=(
            "pile quantities",
            "bill of quantities",
            "concrete volume",
            "rebar weight",
            "spiral length",
            "overbreak",
            "filling factor",
            "bored pile",
            "桩工程量",
            "桩身混凝土方量",
            "充盈系数",
            "钢筋笼重量",
            "螺旋箍长度",
            "超灌高度",
            "扩底",
        ),
        inputs=(
            positive("diameter", "Diameter of the pile.", "m", "D"),
            positive("pile_length", "Length of the pile from the cut-off level to the tip.", "m", "L"),
            Param(
                "pile_count",
                "Number of equal piles.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                default=1.0,
                default_reason="one pile",
            ),
            zero(
                "extra_height",
                "Concrete above the cut-off level that is broken off later.",
                "m",
                "h_e",
                "nothing is broken off",
            ),
            Param(
                "filling_factor",
                "Placed concrete over the net volume.",
                unit="1",
                symbol="k_f",
                default=1.0,
                default_reason="no overbreak; take the value of the site",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive("base_diameter", "Diameter of an enlarged base.", "m", "D_b", False),
            positive("base_height", "Height of the cone of the base.", "m", "h_c", False),
            zero("base_foot", "Height of the straight foot below the cone.", "m", "h_f", "the cone reaches the bottom"),
            Param("bar_count", "Number of main bars.", unit="1", symbol="n_b", whole=True, hard_min=3.0),
            positive("bar_diameter", "Diameter of the main bars.", "mm", "φ"),
            positive("cage_length", "Length of the main bars with the part that sticks out.", "m", "L_c"),
            zero(
                "bar_projection",
                "Length of the bars above the cut-off level.",
                "m",
                "l_p",
                "the bars end at the cut-off level",
            ),
            positive(
                "bar_stock", "Length of the sections of the cage. Without it there are no laps.", "m", "l_s", False
            ),
            zero("lap_length", "Length of one lap. Use 0 for couplers.", "m", "l_l", "couplers or butt welds"),
            positive("spiral_diameter", "Diameter of the spiral.", "mm", "φ_s"),
            positive("spiral_pitch", "Pitch of the spiral.", "mm", "s"),
            zero("dense_length", "Length at the head where the spiral is closer.", "m", "l_d", "one pitch everywhere"),
            positive("dense_pitch", "Pitch there.", "mm", "s_d", False),
            positive("cover", "Cover to the spiral.", "mm", "c"),
            positive(
                "ring_diameter", "Diameter of the stiffener rings. Leave out when there are none.", "mm", "φ_r", False
            ),
            Param(
                "ring_spacing",
                "Distance between these rings.",
                unit="m",
                symbol="s_r",
                default=2.0,
                default_reason="the usual spacing",
                hard_min=0.3,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("concrete_net", "Net concrete volume of one pile.", "m**3", "V"),
            Output("concrete_placed", "Concrete to order for one pile.", "m**3", "V_p"),
            Output("steel_mass", "Steel of one pile.", "kg", "G"),
            Output("steel_per_volume", "Steel per net volume.", "kg/m**3", "g"),
            Output("all_concrete", "Concrete to order for all piles.", "m**3", "V_all"),
            Output("all_steel", "Steel of all piles.", "t", "G_all"),
            Output("main_mass", "Main bars of one pile with laps.", "kg", "G_m"),
            Output("spiral_mass", "Spiral of one pile.", "kg", "G_s"),
            Output("ring_mass", "Stiffener rings of one pile.", "kg", "G_r"),
            Output("spiral_length", "Length of the spiral.", "m", "l_w"),
            Output("lap_count", "Laps in each main bar.", "1", "n_l"),
            Output("steel_ratio", "Steel ratio of the shaft.", "percent", "ρ"),
            Output("spoil", "Net volume of all piles, soil before it loosens.", "m**3", "V_s"),
        ),
        formulas=(
            "V = π·D²/4·L + V_b, V_b = π·h_c/12·(D_b² + D_b·D + D²) + π·D_b²/4·h_f − π·D²/4·(h_c + h_f)",
            "V_p = k_f·(V + π·D²/4·h_e)",
            "G_m = n_b·(L_c + n_l·l_l)·π·φ²/4·7850 kg/m³",
            "turn of the spiral: √((π·D_s)² + s²), D_s = D − 2·c − φ_s",
            "l_w = l_d/s_d·√((π·D_s)² + s_d²) + (L_c − l_p − l_d)/s·√((π·D_s)² + s²)",
            "rings: floor((L_c − l_p)/s_r) + 1, each π·D_r + 10·φ_r",
            "ρ = n_b·φ²/D²",
        ),
        assumptions=(
            "Steel weighs 7850 kg/m³.",
            "The rings lie inside the main bars and lap over 10 bar diameters.",
            "All main bars have the same length.",
        ),
        limitations=(
            SCOPE,
            "Hooks, spacers, lifting bars, pipes for tests and waste are not counted.",
            "The filling factor depends on the soil and on the method. Take it from piles nearby.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-6812",
            "mechanical/C-6101",
            "mechanical/C-6103",
            "mechanical/C-4106",
        ),
        formula=_formula,
    )
)

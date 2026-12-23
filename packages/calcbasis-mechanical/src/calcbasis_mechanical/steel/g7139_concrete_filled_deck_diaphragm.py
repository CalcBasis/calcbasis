"""mechanical/G-7139 — steel deck diaphragm with concrete fill, AISI S310-20 D4 and D5.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310
from ._aisi_s100 import E_STEEL, available, basis_param

CALC_ID = "mechanical/G-7139"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
WEIGHT = {"normalweight": 1.0, "sand_lightweight": 0.85, "lightweight": 0.75}
LEAST_COVER = {"structural": 50.8, "insulating": 63.5, "insulating_with_board": 50.8}


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for {v['fill']} fill. No result is returned.",
                hint=f"Enter {name}.",
            )


def _formula(v, ctx):
    fill, basis, fc = v["fill"], v["design_basis"], v["concrete_strength"]
    cover, t, ratio = v["cover_thickness"], v["deck_thickness"], v["developed_width"] / v["pitch"]
    if cover < LEAST_COVER[fill] * 0.999:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {cover:.0f} mm over the deck is below the least {LEAST_COVER[fill]:.1f} mm. No result is returned.",
            hint="Take the bare deck diaphragm, mechanical/G-7131.",
        )
    if ratio < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: developed_width is less than pitch. No result is returned.",
            hint="The developed width is the length of the sheet over one pitch.",
        )
    out = {}
    if fill == "structural":
        _need(v, "average_thickness", "concrete_modulus")
        if fc < 17.2:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: structural fill needs a concrete strength of at least 17.2 MPa. No result is returned.",
                hint="Choose the insulating fill for weaker lightweight concrete.",
            )
        depth = v["average_thickness"] + E_STEEL / v["concrete_modulus"] * t / ratio
        nominal = 0.266 * WEIGHT[v["concrete"]] * depth * math.sqrt(fc)
        strength = available(nominal, basis, (0.80, 2.00, 0.75))
        out["transformed_thickness"] = depth
        out["reduced_fill_stiffness"] = 0.40 * depth * math.sqrt(fc)
    else:
        _need(v, "deck_strength")
        share = 0.111 * cover * math.sqrt(fc) if fill == "insulating" else 11.2 * math.sqrt(fc)
        nominal = v["deck_strength"] + share
        strength = available(nominal, basis, (0.50, 3.25, 0.45))
        out["fill_share"] = share
    fill_part = 0.786 * cover * fc**0.7
    deck_part = 0.0 if v["slip_part"] is None else E_STEEL / 1e3 * t / (2.6 * ratio + v["slip_part"])
    out |= {
        "available_strength": strength,
        "nominal_strength": nominal,
        "shear_stiffness": fill_part + deck_part,
        "fill_stiffness": fill_part,
        "deck_stiffness": deck_part,
    }
    if v["shear"] is not None:
        out["utilisation"] = v["shear"] / strength
        if v["stud_strength"] is not None and v["shear"] > 0.0:
            out["stud_spacing"] = available(v["stud_strength"], basis, (0.55, 3.00, 0.50)) / v["shear"] * 1e3
    if fill == "structural":
        ctx.warn(
            "stiffness_high",
            "Tests gave a much lower stiffness than this equation, on average by a factor of 2.42. Use "
            "reduced_fill_stiffness when a lower stiffness makes the result worse.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel deck diaphragm with concrete fill: shear strength and stiffness (AISI S310)",
        version="1.0.0",
        summary=(
            "In-plane shear strength and stiffness of a floor or roof of steel deck with structural or insulating concrete, "
            "and the spacing of the headed studs that carry the shear to the frame."
        ),
        keywords=(
            "concrete filled steel deck diaphragm shear strength",
            "composite slab diaphragm in-plane shear",
            "insulating concrete roof deck diaphragm",
            "diaphragm stiffness G prime concrete fill",
            "headed stud spacing collector diaphragm shear transfer",
            "压型钢板 混凝土 楼板 横隔板 面内抗剪",
            "组合楼板 隔板 剪切刚度",
            "AISI S310 混凝土填充 横隔板",
        ),
        inputs=(
            basis_param(),
            Param(
                "fill",
                "Structural concrete, insulating concrete, or insulating concrete over insulating board.",
                kind="choice",
                choices=tuple(LEAST_COVER),
            ),
            Param(
                "cover_thickness",
                "Concrete over the top of the deck.",
                unit="mm",
                symbol="d_c",
                hard_max=152.4,
                **_POS,
            ),
            Param(
                "concrete_strength", "Specified compressive strength.", unit="MPa", symbol="f_c", hard_max=70.0, **_POS
            ),
            Param(
                "concrete",
                "Weight class of structural concrete.",
                kind="choice",
                choices=tuple(WEIGHT),
                default="normalweight",
                default_reason="The usual slab. Not used for insulating fill.",
            ),
            Param(
                "average_thickness",
                "Structural fill: concrete area over one panel divided by the panel width.",
                unit="mm",
                symbol="t_a",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_modulus",
                "Structural fill: modulus of elasticity of the concrete.",
                unit="MPa",
                symbol="E_c",
                required=False,
                **_POS,
            ),
            Param(
                "deck_thickness",
                "Base steel thickness of the deck.",
                unit="mm",
                symbol="t",
                hard_min=0.356,
                hard_max=1.91,
            ),
            Param("pitch", "Pitch of the flutes.", unit="mm", symbol="d", **_POS),
            Param("developed_width", "Length of the sheet over one pitch.", unit="mm", symbol="s", **_POS),
            Param(
                "deck_strength",
                "Insulating fill: nominal strength β·P_nf/L of the connections, from mechanical/G-7131.",
                unit="kN/m",
                symbol="S_d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "slip_part",
                "Slip part C from mechanical/G-7132, to add the stiffness of the deck.",
                unit="1",
                symbol="C",
                required=False,
                hard_min=0.0,
            ),
            Param("shear", "Shear per length.", unit="kN/m", symbol="v", required=False, hard_min=0.0),
            Param(
                "stud_strength",
                "Nominal shear strength of one headed stud after AISC 360, for the stud spacing.",
                unit="kN",
                symbol="Q_n",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "Available shear strength.", "kN/m", "S_a"),
            Output("utilisation", "Shear over available strength.", "1", "U"),
            Output("shear_stiffness", "Shear stiffness of deck and fill.", "kN/mm", "G'"),
            Output("reduced_fill_stiffness", "Stiffness of the fill fitted to tests.", "kN/mm", "K_4"),
            Output("stud_spacing", "Greatest spacing of studs that carry the shear.", "mm", "a_s"),
            Output("nominal_strength", "Nominal shear strength.", "kN/m", "S_n"),
            Output("transformed_thickness", "Equivalent concrete thickness.", "mm", "t_e", intermediate=True),
            Output("fill_share", "Share of the insulating fill in S_n.", "kN/m", "S_c", intermediate=True),
            Output("fill_stiffness", "Stiffness of the fill.", "kN/mm", "K_3", intermediate=True),
            Output("deck_stiffness", "Stiffness of the deck.", "kN/mm", "G_d", intermediate=True),
        ),
        formulas=(
            "Structural: S_n = 0.266·λ_LW·t_e·√f_c, t_e = t_a + (E/E_c)·t·d/s",
            "λ_LW = 1.0, 0.85 (sand-lightweight), 0.75 (lightweight)",
            "Insulating: S_n = S_d + 0.111·d_c·√f_c; with board: S_n = S_d + 11.2·√f_c",
            "S_a = φ·S_n or S_n/Ω",
            "Structural: φ = 0.80 (LRFD), 0.75 (LSD), Ω = 2.00",
            "Insulating: φ = 0.50 (LRFD), 0.45 (LSD), Ω = 3.25",
            "G' = E·t/(2.6·s/d + C) + K_3, K_3 = 0.786·d_c·f_c^0.7",
            "K_4 = 0.40·t_e·√f_c",
            "a_s = φ·Q_n/v (0.55, LSD 0.50) or Q_n/(3.00·v)",
        ),
        assumptions=(
            "Lengths in mm and f_c in MPa give S in kN/m and K in kN/mm. E = 203 000 MPa.",
            "K_4 comes from the commentary. Its SI unit is printed there as kN/m, but the US form of the same equation gives "
            "0.40 in kN/mm, which is used here.",
            "Without slip_part the stiffness is that of the fill alone.",
        ),
        limitations=(
            "Deck 12.7 to 76.2 mm deep and 0.356 to 1.91 mm thick, F_y 230 to 550 MPa, F_u 310 to 565 MPa.",
            "Structural fill at least 50.8 mm over the deck and 17.2 MPa; insulating fill 63.5 mm, or 50.8 mm over board.",
            "The fasteners that bring the shear into the frame need their own check. The stud spacing also has the limits of "
            "AISC 360.",
            "Slab reinforcement and shear on collectors and chords are not covered.",
        ),
        sources=(s310("D4, D4.1.1, D4.1.2.1, D4.2.1, D5.4 and commentary to D5.4.1"),),
        related=("mechanical/G-7131", "mechanical/G-7132", "mechanical/G-7140"),
        formula=_formula,
    )
)

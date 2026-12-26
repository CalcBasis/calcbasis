"""mechanical/J-1112 — hollow concrete block wall: net area, inertia and cracking moment (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import US_SCOPE, US_STRENGTH, block_wall, root_stress, tm5809, wrong

CALC_ID = "mechanical/J-1112"


_WIDTH = {"running": (6.0, 1219.2), "stacked": (3.0, 609.6)}  # thicknesses, and 48 or 24 inch


def _formula(v, ctx):
    thickness, shell, spacing, web = v["thickness"], v["face_shell"], v["spacing"], v["grouted_width"]
    if 2.0 * shell >= thickness:
        raise wrong(CALC_ID, "the two face shells are thicker than the wall.", "Give the thickness of one shell.")
    if web > spacing * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the grouted width is larger than the spacing.", "Give the spacing for a full wall.")
    times, most = _WIDTH[v["bond"]]
    width = min(spacing, times * (thickness + 9.525), most)  # nominal: with a joint of 3/8 inch
    solid, inertia = block_wall(thickness, shell, web, spacing, width)
    modulus = 2.0 * inertia / thickness
    moment = modulus * root_stress(v["masonry_strength"], 2.5) / 1e6
    return {
        "equivalent_thickness": solid,
        "net_area": 1000.0 * solid,
        "bending_width": width,
        "inertia": inertia,
        "section_modulus": modulus,
        "cracking_moment": moment,
        "cracking_moment_per_metre": 1000.0 * moment / width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hollow concrete block wall: net area, inertia and cracking moment (US manual, 1992)",
        version="1.0.0",
        summary="Equivalent solid thickness, net area, moment of inertia and cracking moment of a wall of hollow blocks with grouted cells at a spacing.",
        keywords=(
            "hollow block",
            "net area",
            "equivalent thickness",
            "moment of inertia",
            "cracking moment",
            "grouted cells",
            "空心砌块",
            "净面积",
            "惯性矩",
            "开裂弯矩",
            "灌孔",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param(
                "thickness", "Real thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "face_shell",
                "Thickness of one face shell.",
                unit="mm",
                symbol="t_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing", "Spacing of the grouted cells.", unit="mm", symbol="S", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "grouted_width",
                "Width along the wall that is solid at each grouted cell: the grout and the webs beside it. 0 without grout, the spacing for a fully grouted wall.",
                unit="mm",
                symbol="b_w",
                required=False,
                default=190.5,
                default_reason="7.5 inch, one cell with its webs",
                hard_min=0.0,
            ),
            US_STRENGTH,
            Param(
                "bond",
                "Bond of the units. It limits the width that works in bending.",
                kind="choice",
                choices=("running", "stacked"),
                required=False,
                default="running",
                default_reason="the usual bond",
            ),
        ),
        outputs=(
            Output("equivalent_thickness", "Thickness of a solid wall with the same area.", "mm", "t_e"),
            Output("net_area", "Net area for each metre of wall.", "mm**2/m", "A_e"),
            Output("bending_width", "Width that works in bending with one grouted cell.", "mm", "b"),
            Output("inertia", "Moment of inertia of that width, not cracked.", "mm**4", "I_g"),
            Output("section_modulus", "Section modulus of that width.", "mm**3", "S_g"),
            Output("cracking_moment", "Moment at which that width cracks.", "kN*m", "M_cr"),
            Output("cracking_moment_per_metre", "Cracking moment for each metre of wall.", "kN*m/m", "m_cr"),
        ),
        formulas=(
            "t_e = (2·t_s·S + b_w·(t - 2·t_s))/S, A_e = t_e per unit length",
            "I_g = (b·t³ - (b - b_w)·(t - 2·t_s)³)/12, b = min(S, 6·t_nom, 48 in), t_nom = t + 3/8 in",
            "M_cr = 2·I_g·f_r/t, f_r = 2.5·√f_m (psi)",
        ),
        assumptions=(
            "The two face shells and the grouted cells with their webs work. Other webs are not counted.",
            "The limit for the width counts from the nominal thickness, which is the real one and a joint of 3/8 inch.",
        ),
        limitations=(
            US_SCOPE,
            "The geometry holds for any code. The modulus of rupture belongs to this manual.",
            "The manual assumes shells of 1, 1.25, 1.375 and 1.5 inch for blocks of 6, 8, 10 and 12 inch. Take the real ones if you know them.",
        ),
        sources=(
            tm5809(
                "5-3, equation 5-7, Figure 5-2, Tables 5-1 to 5-4",
                "The method gives the printed areas and moments of inertia of the tables.",
            ),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Section",
                note="Area and moment of inertia of two shells and a rib.",
            ),
        ),
        related=(
            "mechanical/J-1111",
            "mechanical/J-3602",
            "mechanical/J-3603",
        ),
        formula=_formula,
    )
)

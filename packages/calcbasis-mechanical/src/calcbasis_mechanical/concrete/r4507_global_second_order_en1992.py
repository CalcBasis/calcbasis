"""mechanical/R-4507 — When second order effects of a building may be left out (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_modulus,
)

CALC_ID = "mechanical/R-4507"


def _formula(v, ctx):
    f, storeys, high = v["concrete_strength"], int(v["storeys"]), v["building_height"]
    check_range("en1992", f, None, CALC_ID)
    modulus = en_modulus(f) / v["modulus_factor"]
    part = 0.4 if v["cracked"] == "yes" else 0.8
    stiffness = part * modulus * 1e3 * v["inertia"]  # kN·m²
    spread = storeys / (storeys + 1.6)
    turn = 0.0 if v["base_stiffness"] is None else stiffness / (v["base_stiffness"] * high)
    factor = 7.8 * spread / (1.0 + 0.7 * turn)
    bending = factor * stiffness / high**2
    whole = bending if v["shear_stiffness"] is None else bending / (1.0 + bending / v["shear_stiffness"])
    rigid = v["base_stiffness"] is None and v["shear_stiffness"] is None
    limit = 0.775 * part * spread * modulus * 1e3 * v["inertia"] / high**2 if rigid else 0.1 * whole
    load = v["total_load"]
    result = {
        "design_modulus": modulus,
        "stiffness": stiffness,
        "height_factor": factor,
        "base_flexibility": turn,
        "bending_buckling": bending,
        "buckling_load": whole,
        "load_limit": limit,
        "utilization": 100.0 * load / limit,
        "load_share": 100.0 * load / whole,
    }
    if rigid:
        result["needed_inertia"] = v["inertia"] * load / limit
    if load > limit * (1.0 + 1e-9):
        ctx.warn(
            "second_order_needed",
            "The bracing is not stiff enough to leave the second order effects out. Work them out, for example with larger level forces (Annex H.2), or make the bracing stiffer.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="When second order effects of a building may be left out (EN 1992-1-1)",
        version="1.0.0",
        summary="Check whether the cores and walls that hold a building are stiff enough to leave global second order effects out, also with a base that turns and with shear flexibility, to EN 1992-1-1, 5.8.3.3 and Annex H.",
        keywords=(
            "global second order effects",
            "building stability",
            "bracing stiffness",
            "shear walls",
            "core",
            "P-delta",
            "buckling load of a building",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "整体二阶效应",
            "抗侧刚度",
        ),
        inputs=(
            positive(
                "total_load",
                "Total design vertical load of the building at its base, on all columns and walls.",
                "kN",
                "F_VEd",
            ),
            Param("storeys", "Number of storeys.", whole=True, unit="1", symbol="n_s", hard_min=1),
            positive(
                "building_height",
                "Height of the building above the level where the walls are held against turning.",
                "m",
                "L",
            ),
            positive(
                "inertia",
                "Sum of the second moments of area of the bracing walls and cores in this direction, uncracked sections.",
                "m**4",
                "I_c",
            ),
            CYLINDER,
            Param(
                "cracked",
                "no: it was shown that the walls stay uncracked at the design loads.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="on the safe side",
            ),
            Param(
                "modulus_factor",
                "Partial factor of the modulus of the concrete.",
                unit="1",
                symbol="γ_CE",
                default=1.2,
                default_reason="5.8.6 (3)",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive(
                "base_stiffness",
                "Moment at the base of all walls for a turn of 1 rad. Leave it out for a base that does not turn.",
                "kN*m",
                "C_b",
                False,
            ),
            positive(
                "shear_stiffness",
                "Shear stiffness of the bracing: level force for a shear angle of 1. Leave it out for walls without large openings.",
                "kN",
                "S",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Load over the largest load without second order effects.", "percent", "η"),
            Output("load_limit", "Largest load for which these effects may be left out.", "kN", "F_lim"),
            Output("buckling_load", "Buckling load of the whole building.", "kN", "F_VB"),
            Output("load_share", "Load over this buckling load.", "percent", "p_B"),
            Output("bending_buckling", "Buckling load for bending alone.", "kN", "F_BB"),
            Output("stiffness", "Bending stiffness of the bracing with cracks.", "kN*m**2", "EI"),
            Output("design_modulus", "Design modulus of the concrete.", "MPa", "E_cd"),
            Output("height_factor", "Factor for the storeys and the base.", "1", "ξ"),
            Output("base_flexibility", "Relative flexibility of the base.", "1", "k"),
            Output(
                "needed_inertia",
                "Second moment of area that is just enough. Only for a stiff base and no shear flexibility.",
                "m**4",
                "I_req",
            ),
        ),
        formulas=(
            "E_cd = E_cm/γ_CE, E_cm = 22000·((f_ck + 8)/10)^0.3",
            "EI = 0.4·E_cd·I_c, or 0.8·E_cd·I_c for uncracked walls",
            "Stiff base, no shear flexibility: F_lim = k_1·n_s/(n_s + 1.6)·E_cd·I_c/L², k_1 = 0.31, or 0.62 for uncracked walls",
            "ξ = 7.8·n_s/(n_s + 1.6)/(1 + 0.7·k), k = EI/(C_b·L)",
            "F_BB = ξ·EI/L², F_VB = F_BB/(1 + F_BB/S)",
            "In other cases: F_lim = 0.1·F_VB",
            "I_req = I_c·F_VEd/F_lim",
        ),
        assumptions=(
            "The stiffness of the bracing is the same over the height, and each storey adds about the same load.",
        ),
        limitations=(
            SCOPE_EN,
            "The building is nearly symmetric, so that it does not buckle by twisting.",
            "Do this check for both directions.",
            "The two ways differ by 0.6 % for a stiff base, because the standard rounds 0.312 to 0.31.",
            "Second order effects of single columns are another check, see mechanical/R-4501.",
            "The limits for sway in earthquakes are another rule (EN 1998-1, 4.4.2.2).",
        ),
        sources=(
            en1992("5.8.3.3, Expression (5.18)", "Rule for a stiff base."),
            en1992("Annex H, H.1, Expressions (H.1) to (H.6)", "Turning base and shear flexibility."),
            en1992("5.8.6 (3)", "Design modulus."),
        ),
        related=(
            "mechanical/R-4501",
            "mechanical/R-4502",
            "mechanical/R-5304",
            "mechanical/R-9502",
        ),
        formula=_formula,
    )
)

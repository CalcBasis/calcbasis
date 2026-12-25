"""mechanical/R-3604 — Floor as a diaphragm in an earthquake (EN 1998-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en1998_1,
    en_mean_tension,
    en_softening,
    en_tension,
)

CALC_ID = "mechanical/R-3604"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    thick, length = v["thickness"], v["joint_length"]
    if thick < 70.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a floor thinner than 70 mm does not count as a diaphragm.",
            hint="Make the slab, or the topping on precast units, at least 70 mm thick.",
        )
    if v["effective_depth"] >= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below thickness.",
            hint="Measure it to the middle of the bars.",
        )
    fctd, fyd = en_tension(f), fy / 1.15
    brittle = v["shear_overstrength"] * v["diaphragm_force"]
    ductile = v["bar_overstrength"] * v["diaphragm_force"]
    flow = brittle / length
    stress = flow / thick
    strut = en_softening(f) * v["long_term_factor"] * f / 1.5 / 2.0
    limit = min(1.5 * fctd, strut)
    least = max(0.26 * en_mean_tension(f) / fy, 0.0013) * v["effective_depth"] * 1000.0
    result = {
        "shear_flow": flow,
        "shear_stress": stress,
        "crack_limit": 1.5 * fctd,
        "strut_limit": strut,
        "utilization": 100.0 * stress / limit,
        "least_length": brittle / (limit * thick),
        "joint_bars": ductile / length / fyd * 1000.0,
        "minimum_bars": least,
    }
    if stress > limit * (1.0 + 1e-9):
        ctx.warn(
            "shear",
            "The shear at the joint is above the limit. Make the joint longer or the floor thicker, or add beams that collect the force.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Floor as a diaphragm in an earthquake (EN 1998-1)",
        version="1.0.0",
        summary="Shear between a concrete floor and the wall or core that takes its earthquake force, the bars across the joint and the least thickness and bars of the floor, to EN 1998-1, 5.10 and 4.4.2.5.",
        keywords=(
            "diaphragm",
            "floor diaphragm",
            "seismic",
            "core",
            "wall",
            "shear transfer",
            "topping",
            "overstrength",
            "EN 1998-1",
            "Eurocode 8",
            "欧标",
            "抗震",
            "楼板",
            "隔板",
            "面内剪力",
        ),
        inputs=(
            positive(
                "diaphragm_force",
                "Force in the plane of the floor that goes into the wall or core, from the earthquake analysis.",
                "kN",
                "V_d",
            ),
            positive(
                "joint_length",
                "Length of the joint between the floor and the wall that carries this force.",
                "m",
                "l_j",
            ),
            positive("thickness", "Thickness of the solid slab, or of the topping alone.", "mm", "h"),
            positive("effective_depth", "Effective depth of the bars of the slab.", "mm", "d"),
            CYLINDER,
            BAR_STRENGTH,
            ALPHA_CC,
            Param(
                "shear_overstrength",
                "Overstrength factor of the floor for shear, which is brittle.",
                unit="1",
                symbol="γ_dv",
                default=1.3,
                default_reason="recommended for brittle failure (4.4.2.5)",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "bar_overstrength",
                "Overstrength factor for the bars across the joint, which yield.",
                unit="1",
                symbol="γ_ds",
                default=1.1,
                default_reason="recommended for ductile failure (4.4.2.5)",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("shear_stress", "Shear stress at the joint, with the overstrength.", "MPa", "τ_d"),
            Output("crack_limit", "Limit against cracks.", "MPa", "τ_1"),
            Output("strut_limit", "Limit from the concrete struts at 45°.", "MPa", "τ_2"),
            Output("utilization", "Shear stress over the lower limit.", "percent", "η"),
            Output("shear_flow", "Shear force per metre of joint.", "kN/m", "v_d"),
            Output("least_length", "Length of joint that meets the limit.", "m", "l_min"),
            Output("joint_bars", "Bars across the joint, per metre of joint.", "mm**2/m", "a_sj"),
            Output(
                "minimum_bars", "Least bars of the slab in each direction, on the side in tension.", "mm**2/m", "a_min"
            ),
        ),
        formulas=(
            "v_d = γ_dv·V_d/l_j, τ_d = v_d/h",
            "τ_1 = 1.5·f_ctd, f_ctd = 0.7·f_ctm/1.5",
            "τ_2 = 0.5·ν·f_cd, ν = 0.6·(1 − f_ck/250), f_cd = α_cc·f_ck/1.5",
            "l_min = γ_dv·V_d/[min(τ_1, τ_2)·h]",
            "a_sj = γ_ds·V_d/(l_j·f_yd), f_yd = f_yk/1.15",
            "a_min = max(0.26·f_ctm/f_yk, 0.0013)·d",
        ),
        assumptions=(
            "The shear is spread evenly along the joint.",
            "The struts stand at 45°, so the bars across the joint carry the whole shear.",
            "The partial factors are 1.5 and 1.15, as in normal design.",
        ),
        limitations=(
            SCOPE_EN,
            "EN 1998-1 asks for the check at the joint for buildings of class DCH with walls or a core. For DCM it is good practice.",
            "A topping on precast units counts when it carries the force alone and sits on a clean, rough surface or on connectors.",
            "The bending of the floor in its plane, its edge ties and openings need their own check, for example with R-3603.",
            "Bars that bend the slab over the wall come on top of the joint bars.",
        ),
        sources=(
            en1998_1("5.10", "Thickness, shear limit and the struts at 45°."),
            en1998_1("4.4.2.5", "Overstrength of a diaphragm."),
            en1992("6.2.3, 9.2.1.1, 9.3.1.1", "Strut strength and least bars."),
        ),
        related=(
            "mechanical/R-3603",
            "mechanical/R-3602",
            "mechanical/R-5502",
        ),
        formula=_formula,
    )
)

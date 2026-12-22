"""mechanical/L-2104 — parapets and roof overhangs of the main frame, ASCE 7-02 6.5.12.2.4 and 6.5.11.4.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2104"


def _need(v, names, part):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{CALC_ID}: a {part} needs {', '.join(missing)}.", hint=f"Give {', '.join(missing)}."
        )


def _formula(v, ctx):
    warn_edition(ctx)
    q = v["velocity_pressure"]
    if v["part"] == "parapet":
        _need(v, ("parapet_height",), "parapet")
        front, rear, hp = 1.8 * q, -1.1 * q, v["parapet_height"]
        return {
            "windward_pressure": front,
            "leeward_pressure": rear,
            "windward_force": front * hp,
            "leeward_force": -rear * hp,
            "total_force": (front - rear) * hp,
            "base_moment": front * hp**2 / 2.0,
        }
    _need(v, ("gust_factor", "roof_coefficient", "overhang_length"), "roof overhang")
    under = 0.8 * v["gust_factor"] * q
    top = v["gust_factor"] * v["roof_coefficient"] * q
    uplift = under - top
    return {
        "underside_pressure": under,
        "top_pressure": top,
        "net_uplift": uplift,
        "uplift_force": uplift * v["overhang_length"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind on parapets and roof overhangs, main frame (ASCE 7-02)",
        version="1.0.0",
        summary="Net wind pressure on windward and leeward parapets, and the pressure under a windward roof overhang with the uplift it gives, for the main wind force-resisting system to ASCE 7-02.",
        keywords=(
            "ASCE 7-02",
            "parapet wind load",
            "roof overhang wind",
            "GCpn 1.8",
            "eave uplift",
            "main wind force resisting system",
            "美标风荷载",
            "女儿墙风荷载",
            "屋面挑檐风压",
            "主体结构",
        ),
        inputs=(
            Param("part", "parapet or overhang.", kind="choice", choices=("parapet", "overhang")),
            Param(
                "velocity_pressure",
                "Velocity pressure: at the top of the parapet, or at the mean roof height for an overhang (mechanical/L-2007).",
                unit="kN/m^2",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "parapet_height",
                "Height of the parapet above the roof.",
                unit="m",
                symbol="h_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gust_factor",
                "Overhang: gust effect factor (mechanical/L-2008).",
                symbol="G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "roof_coefficient",
                "Overhang: external pressure coefficient on the top of the roof, negative for suction.",
                symbol="C_p",
                required=False,
                hard_min=-3.0,
                hard_max=1.0,
            ),
            Param(
                "overhang_length",
                "Overhang: length beyond the wall.",
                unit="m",
                symbol="l_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("windward_pressure", "Net pressure on the windward parapet, towards its front.", "kN/m^2", "p_p,w"),
            Output("leeward_pressure", "Net pressure on the leeward parapet, away from its front.", "kN/m^2", "p_p,l"),
            Output("total_force", "Force of both parapets on the building, per length.", "kN/m", "F_p"),
            Output("windward_force", "Force on the windward parapet, per length.", "kN/m", "F_p,w"),
            Output("leeward_force", "Force on the leeward parapet, per length.", "kN/m", "F_p,l"),
            Output("base_moment", "Moment at the base of the windward parapet, per length.", "kN*m/m", "M_p"),
            Output("net_uplift", "Net uplift on the overhang.", "kN/m^2", "p_u"),
            Output("underside_pressure", "Pressure on the underside of the overhang.", "kN/m^2", "p_b"),
            Output("top_pressure", "Pressure on the top of the overhang.", "kN/m^2", "p_t"),
            Output("uplift_force", "Uplift on the overhang, per length of eave.", "kN/m", "F_u"),
        ),
        formulas=(
            "p_p = q GC_pn, GC_pn = +1.8 (windward), −1.1 (leeward)",
            "F_p = (1.8 + 1.1) q h_p, M_p = 1.8 q h_p²/2",
            "p_b = 0.8 G q, p_t = G C_p q",
            "p_u = p_b − p_t, F_u = p_u l_o",
        ),
        assumptions=(
            "The parapet coefficients hold the pressures on both faces.",
            "The windward wall pressure acts under the overhang.",
        ),
        limitations=(
            "For the parapet and overhang as cladding, use the coefficients for components and cladding.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.11.4.1, 6.5.12.2.4, Eq. 6-20",
                "Net pressure coefficients of parapets and the pressure under roof overhangs for the main wind force-resisting system.",
            ),
        ),
        related=(
            "mechanical/L-2007",
            "mechanical/L-2008",
        ),
        formula=_formula,
    )
)

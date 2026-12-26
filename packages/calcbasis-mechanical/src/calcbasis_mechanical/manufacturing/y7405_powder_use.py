"""mechanical/Y-7405 — powder use, supports and refresh rate."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MASS_BALANCE, scope_error

CALC_ID = "mechanical/Y-7405"


def _formula(v, ctx):
    density = v["solid_density"] / 1000.0  # kg/cm³
    supports = v["support_volume"] * v["support_density"] / 100.0 * density
    solid = v["part_mass"] + supports
    room = v["bed_area"] * v["build_height"] / 10.0
    bed = room * v["bed_density"] / 100.0 * density
    if solid > bed * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "parts and supports need more powder than the bed holds.", "Check mass and height.")
    load = bed * (1.0 + v["overfeed"] / 100.0)
    lost = v["loss_share"] / 100.0 * (load - solid)
    used = solid + lost
    if solid < 0.02 * load:
        ctx.warn("nearly_empty_bed", "Less than 2 % of the powder is melted: the powder ages with little use.")
    return {
        "powder_load": load,
        "solid_mass": solid,
        "support_mass": supports,
        "lost_powder": lost,
        "reused_powder": load - used,
        "utilisation": 100.0 * v["part_mass"] / used,
        "new_powder_share": 100.0 * used / load,
        "mean_cycles": load / used,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Powder use, supports and refresh rate",
        version="1.0.0",
        summary="Powder to load for a build, metal in parts and supports, powder lost, use of the powder, and the new powder to add so the stock stays the same, with the mean number of builds the powder goes through.",
        keywords=(
            "powder utilisation",
            "powder reuse",
            "support structure",
            "refresh rate",
            "buy-to-fly",
            "粉末利用率",
            "粉末回收",
            "支撑重量",
            "新粉比例",
        ),
        inputs=(
            Param(
                "part_mass",
                "Mass of all parts of the build.",
                unit="kg",
                symbol="m_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support_volume",
                "Volume filled with supports.",
                unit="cm**3",
                symbol="V_s",
                required=False,
                default=0.0,
                default_reason="no supports",
                hard_min=0.0,
            ),
            Param(
                "support_density",
                "Share of solid in the supports.",
                unit="percent",
                symbol="x_s",
                required=False,
                default=0.0,
                default_reason="no supports",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "solid_density",
                "Density of the solid material.",
                unit="g/cm**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bed_area", "Area of the powder bed.", unit="cm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("build_height", "Height of the build.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bed_density",
                "Density of the spread powder over solid density.",
                unit="percent",
                symbol="x_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "loss_share",
                "Loose powder lost while sieving and cleaning.",
                unit="percent",
                symbol="l",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "overfeed",
                "Powder spread beyond the bed, over powder in the bed.",
                unit="percent",
                symbol="o",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("powder_load", "Powder needed to start.", "kg", "m_l"),
            Output("solid_mass", "Metal melted: parts and supports.", "kg", "m_s"),
            Output("support_mass", "Mass of the supports.", "kg", "m_u"),
            Output("lost_powder", "Powder lost.", "kg", "m_v"),
            Output("reused_powder", "Powder that goes back.", "kg", "m_r"),
            Output("utilisation", "Parts over all powder used up.", "percent", "η_p"),
            Output("new_powder_share", "New powder to add for the next build, over the load.", "percent", "x_n"),
            Output("mean_cycles", "Mean number of builds a grain takes part in.", "1", "n_m"),
        ),
        formulas=(
            "m_s = m_p + V_s·x_s·ρ_s",
            "m_l = A·H·x_b·ρ_s·(1 + o)",
            "m_v = l·(m_l − m_s), η_p = m_p/(m_s + m_v)",
            "x_n = (m_s + m_v)/m_l, n_m = 1/x_n",
        ),
        assumptions=(
            "The melted layer takes its metal from the powder spread in it, so the bed is filled to the top once.",
            "Every build is the same, and new powder is mixed evenly into the old.",
        ),
        limitations=(
            "How often powder may be used again depends on the material and its rules, not on this balance.",
            "Powder that sticks to parts or sinters in the bed must be put into the loss.",
        ),
        sources=(MASS_BALANCE,),
        related=(
            "mechanical/Y-7403",
            "mechanical/Y-7402",
        ),
        formula=_formula,
    )
)

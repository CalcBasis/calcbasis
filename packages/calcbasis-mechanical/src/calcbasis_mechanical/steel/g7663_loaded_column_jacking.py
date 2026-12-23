"""mechanical/G-7663 — jacking force to straighten a steel column under axial load, after FHWA-IF-99-004, chapter 8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7663"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    length, near = v["length"], v["distance"]
    if near >= length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the damage lies outside the column. No result is returned.",
            hint="distance is measured from one end support and is shorter than the length.",
        )
    arm = near * (length - near) / length
    second = v["axial_force"] * v["deflection"] / 1000.0
    straight = v["jacking_ratio"] * v["plastic_moment"]
    out = {
        "jacking_force": (straight + second) / arm,
        "straightening_force": straight / arm,
        "balancing_force": second / arm,
        "eccentric_moment": second,
        "moment_ratio": second / v["plastic_moment"],
    }
    area, modulus = v["area"], v["section_modulus"]
    if area is not None and modulus is not None:
        axial = v["axial_force"] * 1000.0 / (area * 100.0)
        bending = straight * 1e6 / (modulus * 1000.0)
        out |= {
            "axial_stress": axial,
            "open_end_stress": axial + bending,
            "tip_stress": axial - bending,
            "idle_stress": axial - second * 1e6 / (modulus * 1000.0),
        }
        if out["idle_stress"] < 0.0:
            ctx.warn(
                "tension_without_jack",
                "Without the jack the open end of the vee is in tension and a heat would add to the damage.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Jacking force to heat straighten a steel column under axial load",
        version="1.0.0",
        summary="Jacking force that cancels the moment of the axial load on the bent column and adds the wanted straightening moment, with the stresses at the vee heat.",
        keywords=(
            "heat straightening loaded column jacking force",
            "P-delta moment damaged column repair",
            "bent steel column under axial load straightening",
            "beam column impact damage jacking",
            "受压柱 热矫正 顶推力",
            "弯曲 钢柱 带载 矫正",
            "二阶弯矩 损伤柱 修复",
        ),
        inputs=(
            Param("length", "Length of the column between its pinned ends.", unit="m", symbol="L", **_POS),
            Param(
                "distance", "Distance from one end to the damage, where the jack acts.", unit="m", symbol="a", **_POS
            ),
            Param(
                "plastic_moment",
                "Plastic moment of the column about the bending axis.",
                unit="kN*m",
                symbol="M_p",
                **_POS,
            ),
            Param(
                "jacking_ratio",
                "Wanted moment at the damage over the plastic moment.",
                unit="1",
                symbol="k",
                default=0.5,
                default_reason="Largest ratio of the manual.",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param("axial_force", "Axial compression during the work.", unit="kN", symbol="P", hard_min=0.0),
            Param("deflection", "Present sideways deflection at the damage.", unit="mm", symbol="e", hard_min=0.0),
            Param("area", "Cross section area, for the stresses.", unit="cm^2", symbol="A", required=False, **_POS),
            Param(
                "section_modulus",
                "Elastic section modulus about the bending axis, for the stresses.",
                unit="cm^3",
                symbol="W",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("jacking_force", "Jacking force to apply.", "kN", "P_a"),
            Output("straightening_force", "Part that makes the straightening moment.", "kN", "P_j"),
            Output("balancing_force", "Part that cancels the moment of the axial load.", "kN", "P_ec"),
            Output(
                "open_end_stress",
                "Stress at the open end of the vee with the jack, compression positive.",
                "MPa",
                "σ_o",
            ),
            Output("tip_stress", "Stress at the tip of the vee with the jack, compression positive.", "MPa", "σ_t"),
            Output(
                "idle_stress", "Stress at the open end of the vee without the jack, compression positive.", "MPa", "σ_i"
            ),
            Output("eccentric_moment", "Moment of the axial load at the damage.", "kN*m", "M_e", intermediate=True),
            Output("moment_ratio", "That moment over the plastic moment.", "1", "k_e", intermediate=True),
            Output("axial_stress", "Axial stress.", "MPa", "σ_a", intermediate=True),
        ),
        formulas=(
            "P_a = P_j + P_ec",
            "P_j = k·M_p·L/(a·b); b = L − a",
            "P_ec = P·e·L/(a·b)",
            "σ_a = P/A; σ_o, σ_t = σ_a ± k·M_p/W",
            "σ_i = σ_a − P·e/W",
        ),
        assumptions=("The column has pinned ends and bends in one plane. The axial force stays constant.",),
        limitations=(
            "Lower the jacking force after each heat, because the deflection becomes smaller.",
            "The heated steel loses strength. Check the column for its load during heating, or shore it.",
            "Buckling of the column between its supports is not checked.",
            "The manual is from 1998. Check the current rules of the bridge owner and of AASHTO for heat straightening.",
        ),
        sources=(
            fhwa(
                "heat_straightening",
                "Chapter 8",
                "Equations 8.1 to 8.3, figure 8.4 and the worked case of the HP 12x53 column.",
            ),
        ),
        related=(
            "mechanical/G-7661",
            "mechanical/G-7660",
        ),
        formula=_formula,
    )
)

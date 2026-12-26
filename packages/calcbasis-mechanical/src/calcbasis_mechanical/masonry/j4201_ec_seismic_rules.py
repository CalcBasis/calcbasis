"""mechanical/J-4201 — behaviour factor and wall proportions of masonry buildings (EN 1998-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import en1998_1
from ._common import scope_error

CALC_ID = "mechanical/J-4201"


_FACTOR = {
    "plain_en1996": (1.5, 1.5),
    "plain": (1.5, 2.5),
    "confined": (2.0, 3.0),
    "reinforced": (2.5, 3.0),
}  # Table 9.1


def _limits(v):
    """Least thickness, largest slenderness and least length ratio, Table 9.2."""
    if v["masonry"] == "confined":
        return 240.0, 15.0, 0.3
    if v["masonry"] == "reinforced":
        return 240.0, 15.0, 0.0
    if v["units"] == "natural_stone":
        return 350.0, 9.0, 0.5
    return (170.0, 15.0, 0.35) if v["low_seismicity"] == "yes" else (240.0, 12.0, 0.4)


def _formula(v, ctx):
    kind = v["masonry"]
    if kind == "plain_en1996" and v["low_seismicity"] == "no":
        raise scope_error(
            CALC_ID, "plain masonry to EN 1996 alone is for low seismicity.", "Build to EN 1998-1 and choose plain."
        )
    if kind.startswith("plain") and v["ground_acceleration"] > 0.20 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "plain masonry ends at a_g·S = 0.20 g.",
            "Use confined or reinforced masonry, or the National Annex.",
        )
    low, high = _FACTOR[kind]
    factor = low
    if v["national_factor"] is not None:
        factor = v["national_factor"]
        if not low <= factor <= high:
            ctx.warn("outside_range", f"Table 9.1 lets a country choose from {low:g} to {high:g}.")
    if v["regular"] == "no":
        factor = max(0.8 * factor, 1.5)
    thickness, slender, ratio = _limits(v)
    slenderness = 1000.0 * v["effective_height"] / v["effective_thickness"]
    use = [thickness / v["effective_thickness"], slenderness / slender]
    out = {
        "behaviour_factor": factor,
        "least_thickness": thickness,
        "slenderness": slenderness,
        "largest_slenderness": slender,
        "least_length_ratio": ratio,
    }
    if v["opening_height"] is not None:
        out["length_ratio"] = v["wall_length"] / v["opening_height"]
        use.append(ratio / out["length_ratio"])
    if max(use) > 1.0 + 1e-9:
        ctx.warn(
            "secondary_wall", "This wall counts only as a secondary seismic element, not as a shear wall (9.5.1(6))."
        )
    return {"utilization": max(use)} | out


register(
    Calculation(
        id=CALC_ID,
        name="Behaviour factor and wall proportions of masonry buildings (EN 1998-1)",
        version="1.0.0",
        summary="Upper limit of the behaviour factor q for a type of masonry, and the least thickness, slenderness and length that its shear walls need.",
        keywords=(
            "behaviour factor",
            "q factor",
            "shear wall proportions",
            "confined masonry",
            "性能系数",
            "抗震砌体墙最小厚度",
            "墙体高厚比",
            "欧标抗震",
            "EN 1998-1",
            "Eurocode 8",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "masonry",
                "plain_en1996: plain masonry to EN 1996 only. plain: plain masonry to EN 1998-1. confined. reinforced.",
                kind="choice",
                choices=("plain_en1996", "plain", "confined", "reinforced"),
            ),
            Param(
                "units",
                "Units of plain masonry: other or natural_stone.",
                kind="choice",
                choices=("other", "natural_stone"),
                required=False,
                default="other",
                default_reason="bricks and blocks",
            ),
            Param(
                "low_seismicity",
                "yes: the country counts the site as one of low seismicity.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the stricter rules",
            ),
            Param(
                "regular",
                "no: the building is irregular in elevation.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="regular building",
            ),
            Param(
                "ground_acceleration",
                "Design ground acceleration with the soil factor, a_g·S, as a multiple of g.",
                symbol="a_gS",
                hard_min=0.0,
            ),
            Param(
                "effective_thickness",
                "Effective thickness of the wall.",
                unit="mm",
                symbol="t_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height of the wall.",
                unit="m",
                symbol="h_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wall_length", "Length of the wall.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "opening_height",
                "Greater clear height of the openings beside the wall.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "national_factor",
                "Behaviour factor of the National Annex.",
                symbol="q_NA",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "utilization", "Largest use of the three limits for the wall. A shear wall needs at most 1.", "1", "u"
            ),
            Output("behaviour_factor", "Upper limit of the behaviour factor.", "1", "q"),
            Output("least_thickness", "Least effective thickness.", "mm", "t_min"),
            Output("slenderness", "Effective height over effective thickness.", "1", "λ"),
            Output("largest_slenderness", "Largest slenderness.", "1", "λ_max"),
            Output("length_ratio", "Length of the wall over the height of the opening.", "1", "r_l"),
            Output("least_length_ratio", "Least such ratio; 0 without a limit.", "1", "r_min"),
        ),
        formulas=(
            "u = max(t_min/t_ef, λ/λ_max, r_min/r_l)",
            "λ = h_ef/t_ef, r_l = l/h",
            "q = 1.5 plain, 2.0 confined, 2.5 reinforced; 0.8·q ≥ 1.5 when irregular",
        ),
        assumptions=(
            "Recommended values of the code where the National Annex may set others.",
            "The factor for plain masonry in low seismicity uses the row of Table 9.2 for that case.",
        ),
        limitations=(
            "EN 1998-1:2004, the first generation, with its recommended values. Read your National Annex.",
            "Horizontal ties, confining members and reinforcement have rules of their own in 9.5.2 to 9.5.4.",
        ),
        sources=(
            en1998_1(
                "9.3, 9.5.1",
                "Tables 9.1 and 9.2, limit of 0.20 g for plain masonry and reduction for irregular buildings.",
            ),
        ),
        related=(
            "mechanical/J-4202",
            "mechanical/J-2403",
            "mechanical/J-3407",
        ),
        formula=_formula,
    )
)

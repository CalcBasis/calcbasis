"""mechanical/G-9103 — multi-storey frame under lateral load by the portal method."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9103"

PORTAL = Source(
    title="Portal method for lateral load analysis of building frames (Smith, 1915; described in Norris, Wilbur "
    "& Utku, Elementary Structural Analysis, and Hibbeler, Structural Analysis)",
    license_status="public_domain",
    note="Points of contraflexure at mid-height of every column and at midspan of every beam; an interior "
    "column takes twice the shear of an exterior column.",
)


def storey_results(heights: list[float], loads: list[float], bays: int, bay_width: float, storey: int) -> dict:
    """Portal method results for one storey (1 = top); heights and bay width in m, loads in kN."""
    shears: list[float] = []
    total = 0.0
    for load in loads:
        total += load
        shears.append(total)
    exterior = [shear / (2.0 * bays) for shear in shears]
    column_moment = [e * h / 2.0 for e, h in zip(exterior, heights, strict=True)]
    beam_moment = [column_moment[i] + (column_moment[i - 1] if i else 0.0) for i in range(len(heights))]
    beam_shear = [2.0 * m / bay_width for m in beam_moment]
    s = storey - 1
    return {
        "storey_shear": shears[s],
        "exterior_column_shear": exterior[s],
        "interior_column_shear": 2.0 * exterior[s],
        "exterior_column_moment": column_moment[s],
        "interior_column_moment": 2.0 * column_moment[s],
        "beam_end_moment": beam_moment[s],
        "beam_shear": beam_shear[s],
        "exterior_column_axial": sum(beam_shear[: s + 1]),
        "overturning_moment": sum(shears[i] * heights[i] for i in range(s)) + shears[s] * heights[s] / 2.0,
    }


def _formula(v, ctx):
    rows = v["storeys"]
    n = len(rows)
    heights = [row["height"] for row in rows]
    loads = [row["load"] for row in rows]
    if all(load == 0.0 for load in loads):
        raise CalcError(
            "invalid_value",
            "No storey carries a lateral load.",
            hint="Give the lateral load applied at the floor at the top of each storey.",
        )
    storey = round(v["report_storey"]) if v.get("report_storey") is not None else n
    if not 1 <= storey <= n:
        raise CalcError(
            "invalid_value",
            f"report_storey is {storey}, but the storeys are numbered 1 (top) to {n} (bottom).",
            hint="Give the row number of the storey in the storeys table.",
        )
    bays = round(v["bays"])
    out = storey_results(heights, loads, bays, v["bay_width"], storey)
    if bays == 1:
        out.pop("interior_column_shear")
        out.pop("interior_column_moment")
    slender = sum(heights) / (bays * v["bay_width"])
    if slender > 4.0:
        ctx.warn(
            "slender_frame",
            f"The frame is {slender:.1f} times as tall as it is wide. The portal method suits low, wide "
            "frames; for tall slender frames column axial deformation matters and the cantilever method or "
            "a frame analysis is more appropriate.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Building frame under lateral load by the portal method",
        version="1.0.0",
        summary=(
            "Approximate column and beam forces in a regular multi-storey, multi-bay rigid frame under "
            "lateral loads at floor levels, by the portal method. For a chosen storey returns the storey "
            "shear, the shear and end moment of exterior and interior columns, the end moment and shear of "
            "the beams at the top of the storey, and the axial force in the exterior columns."
        ),
        keywords=(
            "portal method",
            "approximate lateral load analysis",
            "frame under wind load",
            "column shear distribution",
            "point of contraflexure",
            "inflection point method",
            "反弯点法",
            "门架法",
            "框架水平荷载近似计算",
            "层间剪力",
            "多层框架",
        ),
        inputs=(
            Param(
                "storeys",
                "Storeys from the top down, one per row.",
                kind="table",
                max_rows=60,
                fields=(
                    Param("height", "Storey height.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "load", "Lateral load applied at the floor at the top of this storey.", unit="kN", hard_min=0.0
                    ),
                ),
            ),
            Param("bays", "Number of bays.", symbol="n", whole=True, hard_min=1.0, hard_max=20.0),
            Param("bay_width", "Width of each bay.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "report_storey",
                "Row number of the storey to report, 1 being the top storey. The bottom storey is reported "
                "when this is left out.",
                symbol="s",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("storey_shear", "Total shear in the storey.", "kN", "V_s"),
            Output("exterior_column_shear", "Shear in each exterior column.", "kN", "V_e"),
            Output("interior_column_shear", "Shear in each interior column (two or more bays).", "kN", "V_i"),
            Output("exterior_column_moment", "Moment at each end of an exterior column.", "kN*m", "M_e"),
            Output(
                "interior_column_moment", "Moment at each end of an interior column (two or more bays).", "kN*m", "M_i"
            ),
            Output("beam_end_moment", "End moment of the beams at the top of the storey.", "kN*m", "M_b"),
            Output("beam_shear", "Shear in the beams at the top of the storey.", "kN", "V_b"),
            Output(
                "exterior_column_axial",
                "Axial force in the exterior columns of the storey: tension windward, compression leeward.",
                "kN",
                "N_e",
            ),
            Output(
                "overturning_moment",
                "Moment of the loads above about the mid-height of the storey.",
                "kN*m",
                "M_o",
                intermediate=True,
            ),
        ),
        formulas=(
            "V_s = Σ F",
            "V_e = V_s/(2·n)",
            "V_i = V_s/n",
            "M_e = V_e·h/2",
            "M_b = M_e + M_e,above",
            "V_b = 2·M_b/L",
            "N_e = Σ V_b",
        ),
        assumptions=(
            "Points of contraflexure at mid-height of every column and at midspan of every beam.",
            "Each bay acts as a portal, so an interior column carries twice the shear of an exterior one; "
            "with equal bays the interior columns carry no axial force from the lateral load.",
            "M_e,above is the exterior column moment of the storey above (zero at the roof); the sum for N_e "
            "runs over the floors from the roof down to the top of the storey.",
        ),
        limitations=(
            "Equal bay widths only. Frames with very stiff or very flexible beams, stepped frames and tall "
            "slender frames are not well represented.",
            "In the bottom storey of a frame with pinned bases the contraflexure point is at the base, and "
            "with fixed bases it lies above mid-height; adjust the column moments of that storey by hand.",
            "Gravity load effects are separate and must be added.",
        ),
        sources=(PORTAL,),
        related=("mechanical/G-9101", "mechanical/G-9104", "mechanical/G-4302"),
        formula=_formula,
    )
)

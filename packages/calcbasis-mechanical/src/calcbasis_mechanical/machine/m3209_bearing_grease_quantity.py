"""mechanical/M-3209 — grease for the first fill and the refill of a rolling bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3209"
BOOK = Source(
    title="Selection of rolling bearings, 20.5 Lubrication",
    publisher="published by Brookes Bell (extract of a handbook, page 101)",
    license_status="cite_only",
    section="20.5",
    url="https://www.brookesbell.com/fileadmin/uploads/brookesbell/Documents/Slection_of_rolling_bearings_-_lubrication.pdf",
    note="Read for the refill G = 0.005·D·B and for filling 30 to 50 % of the free space. The grease maker Mobil gives the same refill.",
)
NSK = Source(
    title="Grease lubrication (Bearing ABCs)",
    publisher="NSK",
    license_status="cite_only",
    section="grease fill",
    url="https://www.nsk.com/am-en/tools-resources/knowledge-center/bearing-abcs/grease-lubrication/",
    note="Read for the share of the housing: 1/2 to 2/3 up to half of the limiting speed, 1/3 to 1/2 above.",
)
SPACE = Source(
    title="Free space inside a rolling bearing",
    license_status="own_derivation",
    note="Volume of the ring between bore and outside diameter less the volume of the steel, which follows from the mass.",
)
STEEL = 7.85  # g/cm³


def _formula(v, ctx):
    bore, outer, width = v["bore"], v["outside_diameter"], v["width"]
    if bore >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bore of {bore:g} mm is not smaller than the outside diameter of {outer:g} mm.",
            hint="Give bore smaller than outside_diameter.",
        )
    density, housing = v["grease_density"], v["housing_free_volume"]
    out = {"refill": 0.005 * outer * width}
    free = None
    if v["bearing_mass"] is not None:
        whole = math.pi / 4.0 * width * (outer**2 - bore**2) / 1e3
        free = whole - v["bearing_mass"] * 1e3 / STEEL
        if free <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a bearing of {v['bearing_mass']:g} kg would be heavier than a solid steel ring of its size.",
                hint="Check bearing_mass (in kg) and the dimensions.",
            )
        out |= {
            "bearing_free_volume": free,
            "full_bearing_grease": free * density,
            "refill_share": out["refill"] / (free * density),
        }
    if free is not None:
        space = free + (housing or 0.0)
        out |= {"first_fill_low": 0.3 * space * density, "first_fill_high": 0.5 * space * density}
    share = v["speed_share"]
    if housing is not None and share is not None:
        low, high = (0.5, 2.0 / 3.0) if share <= 0.5 else (1.0 / 3.0, 0.5)
        out |= {"housing_fill_low": low * housing * density, "housing_fill_high": high * housing * density}
    if share is not None and share > 1.0:
        ctx.warn(
            "above_limiting_speed", "The bearing runs above its limiting speed for grease. Use oil or another bearing."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grease quantity for a rolling bearing",
        version="1.0.0",
        summary="Grease for refilling a rolling bearing, its free space from the dimensions and the mass, and the grease for the first fill of "
        "the bearing and the housing.",
        keywords=(
            "grease quantity bearing",
            "bearing grease fill",
            "relubrication quantity",
            "how much grease",
            "free volume of a bearing",
            "grease replenishment",
            "轴承加脂量",
            "润滑脂填充量",
            "补脂量",
            "轴承自由容积",
            "打多少黄油",
        ),
        inputs=(
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            positive("width", "Width of the bearing.", "mm", "B"),
            optional(
                "bearing_mass", "Mass of the bearing, from the catalogue. It gives the free space inside.", "kg", "m"
            ),
            optional(
                "housing_free_volume",
                "Free space of the housing beside the bearing, without shaft and bearing.",
                "cm**3",
                "V_H",
            ),
            Param(
                "speed_share",
                "Speed over the limiting speed of the bearing for grease.",
                symbol="n/n_g",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "grease_density",
                "Density of the grease.",
                "g/cm**3",
                "ρ",
                required=False,
                default=0.9,
                default_reason="usual lithium grease",
            ),
        ),
        outputs=(
            Output("refill", "Grease for one refill.", "g", "G"),
            Output("first_fill_low", "Least grease for the first fill of bearing and housing.", "g", "G_1"),
            Output("first_fill_high", "Most grease for the first fill of bearing and housing.", "g", "G_2"),
            Output("bearing_free_volume", "Free space inside the bearing.", "cm**3", "V_B"),
            Output("full_bearing_grease", "Grease that fills the bearing completely.", "g", "G_B"),
            Output("housing_fill_low", "Least grease in the housing for this speed.", "g", "G_H1"),
            Output("housing_fill_high", "Most grease in the housing for this speed.", "g", "G_H2"),
            Output("refill_share", "Refill over the grease in a full bearing.", "1", "G/G_B", intermediate=True),
        ),
        formulas=(
            "G = 0.005·D·B in g, D and B in mm",
            "V_B = π/4·B·(D² − d²)/1000 − 1000·m/7.85 in cm³",
            "G_B = ρ·V_B, G_1 = 0.3·ρ·(V_B + V_H), G_2 = 0.5·ρ·(V_B + V_H)",
            "n ≤ 0.5·n_g: G_H = (1/2 to 2/3)·ρ·V_H; faster: (1/3 to 1/2)·ρ·V_H",
        ),
        assumptions=(
            "The bearing is all of steel; a plastic cage makes the free space a little smaller than calculated.",
        ),
        limitations=(
            "Too much grease makes a fast bearing hot. Let it run in and let surplus grease escape.",
            "Slow bearings in dirt may be filled completely.",
            "Sealed bearings are filled for life by their maker.",
        ),
        sources=(BOOK, NSK, SPACE),
        related=("mechanical/M-3208", "mechanical/M-3201"),
        formula=_formula,
    )
)

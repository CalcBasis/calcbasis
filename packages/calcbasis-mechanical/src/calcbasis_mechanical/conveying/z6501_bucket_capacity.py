"""mechanical/Z-6501 — capacity and bucket size of a bucket elevator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BUCKET_SPACING, DISCHARGE, FLOW, elevator_code, one_of, scope_error

CALC_ID = "mechanical/Z-6501"


# lower and upper filling factor by material and way of discharge
FILLING = {
    "powder": {"positive": (0.85, 0.85), "centrifugal": (0.75, 0.75)},
    "small_mild": {"centrifugal": (0.7, 0.8)},
    "small_abrasive": {"continuous": (0.7, 0.85), "centrifugal": (0.7, 0.8)},
    "large_mild": {"continuous": (0.6, 0.8), "centrifugal": (0.5, 0.7)},
    "large_abrasive": {"continuous": (0.6, 0.8)},
    "fragile": {"continuous": (0.6, 0.6)},
    "sluggish": {"positive": (0.4, 0.6), "centrifugal": (0.4, 0.6)},
}


def _formula(v, ctx):
    one_of(CALC_ID, v, ("bucket_volume", "flow"))
    limits = None
    if v["material"] is not None:
        limits = FILLING[v["material"]].get(v["discharge"])
        if limits is None and v["filling"] is None:
            raise scope_error(
                CALC_ID,
                "the code gives no filling for this material and discharge.",
                "Give the filling or change them.",
            )
    if v["filling"] is None:
        if limits is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: give filling, or material.", hint="Usual values: 0.4 to 0.85."
            )
        filling = limits[0]
        ctx.default_used("filling", filling, "1", "lower value of the code for this material and discharge")
    else:
        filling = v["filling"]
        if limits is not None and filling > limits[1]:
            ctx.warn("overfilled", "The filling is above the range of the code for this material.")
    spacing, speed = v["spacing"], v["speed"]
    # tonnes per hour for each litre of bucket volume
    per_litre = 0.0036 * filling * v["bulk_density"] * speed / spacing
    volume = v["bucket_volume"] if v["flow"] is None else v["flow"] / per_litre
    load = filling * volume * v["bulk_density"] / 1000.0
    out = {
        "capacity": per_litre * volume,
        "volume_flow": 3.6 * filling * volume * speed / spacing,
        "needed_volume": volume,
        "filling_used": filling,
        "bucket_load": load,
        "line_load": load / spacing,
        "buckets_per_minute": 60.0 * speed / spacing,
    }
    if limits is not None:
        out["highest_filling"] = limits[1]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and bucket size of a bucket elevator",
        version="1.0.0",
        summary="Flow of a bucket elevator from bucket volume, spacing, speed and filling, the bucket volume for a given flow, and the filling factors of the Indian code by material and discharge.",
        keywords=(
            "bucket elevator capacity",
            "bucket volume",
            "filling factor",
            "bucket spacing",
            "斗式提升机输送量",
            "料斗容积",
            "充满系数",
            "斗距",
            "斗提机",
        ),
        inputs=(
            Param(
                "bucket_volume",
                "Volume of one bucket. Give the volume or the flow.",
                unit="L",
                symbol="C",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow wanted, for the volume.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            BUCKET_SPACING,
            Param("speed", "Speed of belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "filling",
                "Filling of the buckets. Give the filling, or material and discharge for the value of the code.",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "material",
                "Kind of material: powder; grains or lumps up to 60 mm, mild or highly abrasive; larger lumps, mild or highly abrasive; fragile lumps; or sluggish and moist.",
                kind="choice",
                required=False,
                choices=(
                    "powder",
                    "small_mild",
                    "small_abrasive",
                    "large_mild",
                    "large_abrasive",
                    "fragile",
                    "sluggish",
                ),
            ),
            DISCHARGE,
        ),
        outputs=(
            Output("capacity", "Mass flow.", "t/h", "Q_m"),
            Output("volume_flow", "Volume flow.", "m**3/h", "Q_V"),
            Output("needed_volume", "Volume of one bucket for this flow.", "L", "C_1"),
            Output("filling_used", "Filling used.", "1", "φ_1"),
            Output("highest_filling", "Upper value of the code.", "1", "φ_max"),
            Output("bucket_load", "Material in one bucket.", "kg", "W"),
            Output("line_load", "Material per metre of the loaded run.", "kg/m", "m_G"),
            Output("buckets_per_minute", "Buckets that pass per minute.", "1/min", "z_m"),
        ),
        formulas=(
            "W = φ_1·C_1·ρ/1000, m_G = W/S",
            "Q_m = 3.6·m_G·V, Q_V = Q_m/ρ, z_m = 60·V/S",
        ),
        assumptions=("All buckets are filled alike.",),
        limitations=(
            "The volume is that up to the filling line used by the maker of the buckets; makers define it in different ways.",
            "On an inclined elevator the buckets hold less.",
        ),
        sources=(
            elevator_code("Clause 4.2 and table 2", "Read for the capacity and the filling factors."),
            FLOW,
        ),
        related=(
            "mechanical/Z-6503",
            "mechanical/Z-6504",
            "mechanical/Z-6505",
            "mechanical/Z-6507",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)

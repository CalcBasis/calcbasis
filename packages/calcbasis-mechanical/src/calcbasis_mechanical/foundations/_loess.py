"""Collapsible loess to GB 50025 (IDs C-9201, C-9202)."""

from __future__ import annotations

from calcbasis import CalcError, Param

REGIONS = {"longxi": 1.5, "longdong_shanbei_jinxi": 1.2, "guanzhong": 0.9, "other": 0.5}
LIMIT = 0.015
_EDGES = (5.0, 10.0, 20.0, 25.0)

LAYERS = Param(
    "layers",
    "Soil layers from the ground down to the first layer that does not collapse. Start at the design level where the site is cut or filled.",
    kind="table",
    min_rows=1,
    max_rows=60,
    fields=(
        Param("thickness", "Thickness of the layer.", unit="m", symbol="h_i", hard_min=0.0, hard_min_exclusive=True),
        Param(
            "collapse",
            "Coefficient of collapsibility from the test at the design pressure.",
            unit="1",
            symbol="δ_si",
            hard_min=0.0,
            hard_max=0.5,
        ),
        Param(
            "self_weight_collapse",
            "Coefficient of collapsibility at the saturated weight of the soil above.",
            unit="1",
            symbol="δ_zsi",
            hard_min=0.0,
            hard_max=0.5,
        ),
    ),
)
REGION = Param(
    "region",
    "Region of the loess, for the factor β_0. longxi: 陇西. longdong_shanbei_jinxi: 陇东、陕北、晋西. guanzhong: 关中.",
    kind="choice",
    choices=tuple(REGIONS),
)
WATER = Param(
    "water_from_below",
    "yes: ground water may rise into the loess or water comes from the side, so all depths count fully.",
    kind="choice",
    choices=("no", "yes"),
)


def _factors(depth: float, region: str, self_weight: bool, water: bool) -> float:
    """Product α·β at a depth below the base (Tables 4.4.4-1 and 4.4.4-2)."""
    local = REGIONS[region]
    if depth < 5.0:
        beta = 1.5
    elif depth < 10.0:
        beta = max(local, 1.0) if self_weight else 1.0
    elif not self_weight and region in ("longxi", "longdong_shanbei_jinxi"):
        beta = 1.0
    else:
        beta = local
    if water or depth < 10.0:
        alpha = 1.0
    elif depth < 20.0:
        alpha = 0.9
    else:
        alpha = 0.6 if depth < 25.0 else 0.5
    return alpha * beta


def study(v: dict, calc_id: str) -> dict:
    """Collapse of the site and of the ground below the base. Pieces are (top, bottom, mm per m)."""
    own = (
        1000.0
        * REGIONS[v["region"]]
        * sum(r["self_weight_collapse"] * r["thickness"] for r in v["layers"] if r["self_weight_collapse"] >= LIMIT)
    )
    self_weight = own > 70.0
    base = v["base_depth"]
    total_depth = sum(r["thickness"] for r in v["layers"])
    if base >= total_depth:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the base lies below the given layers.",
            hint="Give the layers down to the first one that does not collapse, or reduce base_depth.",
        )
    end = float("inf") if self_weight else max(10.0, v["compression_depth"] or 0.0)
    pieces: list[tuple[float, float, float]] = []
    self_weight_bottom = collapsible_bottom = 0.0
    top = -base
    for r in v["layers"]:
        bottom = top + r["thickness"]
        if bottom > 0.0:
            if r["self_weight_collapse"] >= LIMIT:
                self_weight_bottom = bottom
            if r["collapse"] >= LIMIT:
                collapsible_bottom = bottom
                cuts = sorted({max(top, 0.0), min(bottom, end), *(e for e in _EDGES if max(top, 0.0) < e < bottom)})
                cuts = [c for c in cuts if c <= end]
                for a, b in zip(cuts, cuts[1:], strict=False):
                    rate = 1000.0 * r["collapse"]
                    rate *= _factors(0.5 * (a + b), v["region"], self_weight, v["water_from_below"] == "yes")
                    pieces.append((a, b, rate))
        top = bottom
    return {
        "own": own,
        "self_weight": self_weight,
        "pieces": pieces,
        "total": sum((b - a) * s for a, b, s in pieces),
        "self_weight_bottom": self_weight_bottom,
        "collapsible_bottom": collapsible_bottom,
        "end": end,
    }


def remaining(pieces: list[tuple[float, float, float]], treated: float) -> float:
    """Collapse in mm of the pieces below the treated thickness."""
    return sum((b - max(a, treated)) * s for a, b, s in pieces if b > treated)


def thickness_for(pieces: list[tuple[float, float, float]], allowed: float) -> float:
    """Least treated thickness that leaves no more than the allowed collapse in mm."""
    left = 0.0
    for a, b, s in reversed(pieces):
        part = (b - a) * s
        if left + part > allowed:
            return b - (allowed - left) / s
        left += part
    return 0.0


def grade(total: float, own: float) -> int:
    """Grade of collapse 1 to 4 of the ground, 0 up to 50 mm (Table 4.4.6)."""
    if total <= 50.0:
        return 0
    column = 0 if own <= 70.0 else 1 if own <= 350.0 else 2
    if total <= 100.0:
        return (1, 1, 2)[column]
    if total <= 300.0:
        return (1, 2, 2)[column]
    if total <= 700.0:
        return (2, 3 if total > 600.0 and own > 300.0 else 2, 3)[column]
    return (2, 3, 4)[column]

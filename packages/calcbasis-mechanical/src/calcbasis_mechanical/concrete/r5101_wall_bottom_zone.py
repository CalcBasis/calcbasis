"""mechanical/R-5101 — Strengthened bottom zone of concrete walls (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive, zero
from ._beam import (
    gb50011,
    jgj3,
)
from ._wall import (
    SCOPE_WALL,
)

CALC_ID = "mechanical/R-5101"


def _formula(v, ctx):
    total, two = v["total_height"], v["two_storeys"]
    start = 0.0
    if v["transfer_height"] is not None:
        start = v["transfer_height"]
    by_storeys, by_height = start + two, total / 10.0
    zone = max(by_storeys, by_height)
    low = 0.0
    if v["first_storey"] is not None and start == 0.0 and total <= 24.0:
        if v["first_storey"] >= two:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: first_storey must be below two_storeys.",
                hint="two_storeys is the height of the two lowest storeys together.",
            )
        zone, low = v["first_storey"], 1.0
    if by_storeys > total:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: these storeys are higher than the whole wall.", hint="Check total_height."
        )
    return {
        "zone_height": zone,
        "by_storeys": by_storeys,
        "by_height": by_height,
        "with_basement": zone + v["fixity_depth"],
        "share": 100.0 * zone / total,
        "low_building": low,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strengthened bottom zone of concrete walls (JGJ 3)",
        version="1.0.0",
        summary="Height of the zone at the foot of concrete shear walls that needs extra strength and closer bars in an earthquake, for ordinary walls and walls on transfer storeys, to JGJ 3, 7.1.4 and 10.2.2.",
        keywords=(
            "bottom strengthened zone",
            "plastic hinge zone",
            "shear wall",
            "critical region height",
            "底部加强部位",
            "底部加强区高度",
            "框支剪力墙",
            "转换层",
            "JGJ 3",
        ),
        inputs=(
            positive(
                "total_height",
                "Height of the wall above the top of the basement. With transfer_height, the height of the building.",
                "m",
                "H",
            ),
            positive(
                "two_storeys",
                "Height of the two lowest storeys together. With transfer_height, of the two storeys above the transfer storey.",
                "m",
                "h_2",
            ),
            positive(
                "transfer_height",
                "Height from the top of the basement to the top of the transfer storey. Leave out if no wall stands on columns.",
                "m",
                "h_t",
                False,
            ),
            positive(
                "first_storey",
                "Height of the lowest storey. In a building up to 24 m high this storey alone is enough.",
                "m",
                "h_1",
                False,
            ),
            zero(
                "fixity_depth",
                "Depth from the top of the basement down to the level where the building is taken as fixed.",
                "m",
                "h_d",
                "fixed at the top of the basement",
            ),
        ),
        outputs=(
            Output("zone_height", "Height of the zone above the top of the basement.", "m", "h_z"),
            Output("with_basement", "Height of the zone with the part down to the fixed level.", "m", "h_g"),
            Output("by_storeys", "Height from the storeys.", "m", "h_s"),
            Output("by_height", "A tenth of the height.", "m", "h_H"),
            Output("share", "Zone over the whole height.", "percent", "r_z"),
            Output("low_building", "1 if the rule for buildings up to 24 m was used, else 0.", "1", "k_l"),
        ),
        formulas=(
            "h_z = max(h_s, h_H), h_H = H/10",
            "h_s = h_2, with a transfer storey h_t + h_2",
            "H ≤ 24 m, no transfer storey, h_1 given: h_z = h_1",
            "h_g = h_z + h_d, r_z = h_z/H",
        ),
        assumptions=("The wall bends like a cantilever and yields at its foot.",),
        limitations=(
            SCOPE_WALL,
            "The rule for buildings up to 24 m comes from GB/T 50011, 6.1.10.",
            "Walls need confined ends one storey further up than this zone (JGJ 3, 7.2.14).",
        ),
        sources=(
            jgj3("7.1.4, 10.2.2", "Height of the bottom zone."),
            gb50011("6.1.10", "Bottom zone of low buildings and of walls on transfer storeys."),
        ),
        related=(
            "mechanical/R-5004",
            "mechanical/R-5103",
            "mechanical/R-5105",
        ),
        formula=_formula,
    )
)

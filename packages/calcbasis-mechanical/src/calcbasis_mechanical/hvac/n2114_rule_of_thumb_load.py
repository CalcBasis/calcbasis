"""mechanical/N-2114 — first estimate of a cooling load per floor area."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NPTEL_THUMB

CALC_ID = "mechanical/N-2114"


_TON = 3.5168528  # kW in one ton of refrigeration
_AREA = 92.90304  # m² in 1000 ft²
_PER_AREA = {
    "office_internal": 2.8,
    "computer_room": 9.0,
    "restaurant": 7.0,
    "store_lower": 4.75,
    "store_upper": 4.0,
    "shop": 5.0,
    "bank": 5.0,
}
_GLASS = ((0.25, 3.5), (0.50, 4.5), (0.75, 5.0))
_PER_ROOM = {"hotel_single": 0.6, "hotel_double": 1.0}


def _office(share):
    if share <= _GLASS[0][0]:
        return _GLASS[0][1]
    if share >= _GLASS[-1][0]:
        return _GLASS[-1][1]
    for index in range(len(_GLASS) - 1):
        low, high = _GLASS[index], _GLASS[index + 1]
        if low[0] <= share <= high[0]:
            return low[1] + (share - low[0]) / (high[0] - low[0]) * (high[1] - low[1])
    return _GLASS[-1][1]


def _formula(v, ctx):
    application = v["application"]
    area = v["floor_area"]
    if application in _PER_ROOM:
        if v["rooms"] is None:
            raise CalcError(
                "missing_input",
                "The table counts a hotel by the room.",
                hint="Give the number of rooms as rooms.",
            )
        tons = _PER_ROOM[application] * v["rooms"]
        counted = 2.0
    elif application == "theatre":
        if v["seats"] is None:
            raise CalcError(
                "missing_input",
                "The table counts a theatre or an auditorium by the seat.",
                hint="Give the number of seats as seats.",
            )
        tons = 0.07 * v["seats"]
        counted = 3.0
    else:
        if area is None:
            raise CalcError(
                "missing_input",
                "The table counts this kind of building by the area of its floor.",
                hint="Give the floor area as floor_area.",
            )
        per_1000 = _office(v["glass_share"]) if application == "office_external" else _PER_AREA[application]
        tons = per_1000 * area / _AREA
        counted = 1.0
    before = tons * _TON
    capacity = before * v["diversity"]
    out = {
        "capacity": capacity,
        "refrigeration_tons": capacity / _TON,
        "before_diversity": before,
        "counted_by": counted,
    }
    if area is not None:
        out["capacity_per_area"] = capacity * 1000.0 / area
        out["area_per_capacity"] = area / capacity
        if capacity * 1000.0 / area > 300.0:
            ctx.warn(
                "very_large",
                "The estimate is above 300 W for every m² of floor, which is more than almost any building needs.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="First estimate of a cooling load from the area of the floor (rules of thumb of Croome and Roberts)",
        version="1.0.0",
        summary=(
            "First estimate of the cooling capacity a building needs from the area of its floor, with the rules "
            "of thumb of table 35.1 of the NPTEL lecture by the kind of building, the share of glass of an "
            "office, and the capacity per room or per seat where the table counts that way."
        ),
        keywords=(
            "rule of thumb cooling load",
            "cooling capacity per floor area",
            "first estimate of a chiller",
            "TR per 1000 square feet",
            "load estimate by building type",
            "冷负荷概算指标",
            "单位面积冷负荷",
            "估算冷量",
            "面积指标",
            "冷机容量估算",
        ),
        inputs=(
            Param(
                "application",
                "Kind of building or zone, as table 35.1 of the lecture lists it.",
                kind="choice",
                choices=[
                    "office_external",
                    "office_internal",
                    "computer_room",
                    "hotel_single",
                    "hotel_double",
                    "restaurant",
                    "store_lower",
                    "store_upper",
                    "shop",
                    "bank",
                    "theatre",
                ],
                default="office_external",
                default_reason="an office zone against the outside wall",
            ),
            Param(
                "floor_area",
                "Floor area of the zone.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "glass_share",
                "Share of the outside wall of an office zone that is glass. Table 35.1 gives a capacity at 25 %, 50 % and 75 %.",
                symbol="g",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="the middle of the three the table holds",
            ),
            Param(
                "rooms",
                "Hotel rooms, where the table counts by the room.",
                symbol="n_r",
                hard_min=0.0,
                hard_max=10000.0,
                whole=True,
                required=False,
            ),
            Param(
                "seats",
                "Seats, where the table counts by the seat.",
                symbol="n_s",
                hard_min=0.0,
                hard_max=100000.0,
                whole=True,
                required=False,
            ),
            Param(
                "diversity",
                "Factor on the sum, for the parts of the building that do not peak together.",
                unit="1",
                symbol="d",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="no allowance, as the rules of thumb are read",
            ),
        ),
        outputs=(
            Output("capacity", "Cooling capacity of the first estimate.", "kW", "Q"),
            Output("capacity_per_area", "Capacity per m² of floor.", "W/m**2", "q"),
            Output("area_per_capacity", "Floor area that one kW of cooling serves.", "m**2/kW", "a"),
            Output("refrigeration_tons", "The same capacity in tons of refrigeration.", "1", "TR"),
            Output("before_diversity", "Capacity before the factor for diversity.", "kW", "Q_0"),
            Output(
                "counted_by",
                "1 when the table counts by floor area, 2 when it counts by the room, 3 when it counts by the seat.",
                "1",
                "c",
            ),
        ),
        formulas=(
            "per floor: Q = (TR per 1000 ft²)·A/(1000 ft²)·3.5169 kW/TR",
            "offices: 3.5 TR at 25 % glass, 4.5 TR at 50 %, 5.0 TR at 75 %, per 1000 ft²",
            "per room: 0.6 TR for a single, 1.0 TR for a double; theatres: 0.07 TR for every seat",
        ),
        assumptions=(
            (
                "The table is a rule of thumb: it takes no account of how well the building is built, of where it "
                "stands or of how it is run, which the lecture itself warns about."
            ),
            "One ton of refrigeration is 3.5169 kW.",
            "Where a range is given, the middle of it is used.",
        ),
        limitations=(
            (
                "These numbers are from 1981 and from buildings in the climate and the way of building of that time. "
                "A building that is well insulated and shaded needs far less; a glassy one in a hot climate needs "
                "more."
            ),
            (
                "The lecture gives them for a first estimate only. The load of a design has to be worked out hour by "
                "hour; use mechanical/N-2101, mechanical/N-2109 or the CLTD calculations."
            ),
            ("The ranges of the table are wide, and the middle that is used here can be a fifth away from either end."),
            "Nothing in the table separates the sensible from the latent part, so no air flow follows from it.",
        ),
        sources=(NPTEL_THUMB,),
        related=(
            "mechanical/N-2101",
            "mechanical/N-2109",
            "mechanical/N-2110",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)

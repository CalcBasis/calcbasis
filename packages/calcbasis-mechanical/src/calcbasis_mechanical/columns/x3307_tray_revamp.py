"""mechanical/X-3307 — capacity gained with new trays."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import own, positive, value_error

CALC_ID = "mechanical/X-3307"


BALANCE = own("Capacity after a revamp", "Ratio of the vapour loads at flooding of both kinds of trays.")


def _formula(v, ctx):
    trays = v["new_capacity_factor"] * v["new_net_area"] * v["target_flooding"]
    trays /= v["old_capacity_factor"] * v["old_net_area"] * v["present_flooding"]
    downcomer = [v["liquid_flow"], v["downcomer_area"], v["downcomer_velocity"]]
    given = sum(x is not None for x in downcomer)
    if given not in (0, 3):
        raise value_error(
            CALC_ID,
            "the check of the downcomers needs the liquid flow, the area and the velocity.",
            "Give all three or none.",
        )
    out, gain = {"vapor_gain": trays}, trays
    if given:
        liquid = 3600.0 * v["downcomer_velocity"] * v["downcomer_area"] / v["liquid_flow"]
        out["downcomer_gain"], gain = liquid, min(trays, liquid)
        out["downcomer_limit"] = 1.0 if liquid < trays else 0.0
    ratio = gain / v["vapor_ratio"]
    out["new_feed"], out["feed_gain"] = v["feed"] * ratio, 100.0 * (ratio - 1.0)
    out["same_trays_gain"] = 100.0 * (v["target_flooding"] / v["present_flooding"] - 1.0)
    if ratio <= 1.0:
        ctx.warn("no_gain", "The new trays do not raise the feed.")
    if v["new_capacity_factor"] > 0.15:
        ctx.warn(
            "high_factor", "A capacity factor above 0.15 m/s is near the system limit: check with mechanical/X-3001."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray revamp: capacity gained with new trays in an existing column",
        version="1.0.0",
        summary=(
            "Feed that an existing column can take with better trays, from the capacity factors and the free "
            "areas, with the check of the downcomers for the larger liquid flow."
        ),
        keywords=(
            "tray revamp",
            "column revamp capacity",
            "retray",
            "high capacity trays gain",
            "debottleneck column",
            "塔板改造",
            "扩能改造",
            "高效塔板 增产",
            "更换塔板",
            "塔 扩能",
        ),
        inputs=(
            positive("feed", "Feed at present.", "kg/h", "F"),
            positive(
                "old_capacity_factor", "Capacity factor of the present trays at flooding.", "m/s", "C_1", hard_max=1.0
            ),
            positive(
                "new_capacity_factor",
                "Capacity factor of the new trays at flooding, at the same flow parameter.",
                "m/s",
                "C_2",
                hard_max=1.0,
            ),
            positive("old_net_area", "Net area for the vapour with the present trays.", "m**2", "A_1"),
            positive("new_net_area", "Net area for the vapour with the new trays.", "m**2", "A_2"),
            positive(
                "present_flooding",
                "Vapour load at present over the flooding load of the present trays.",
                "%",
                "η_1",
                hard_max=150.0,
            ),
            positive(
                "target_flooding",
                "Vapour load planned over the flooding load of the new trays.",
                "%",
                "η_2",
                default=82.0,
                default_reason="usual design value",
                hard_max=100.0,
            ),
            positive(
                "vapor_ratio",
                "Vapour for each unit of feed after the revamp over that at present.",
                "1",
                "r_V",
                default=1.0,
                default_reason="same reflux",
                hard_max=10.0,
            ),
            positive("liquid_flow", "Liquid flow over the trays at present.", "m**3/h", "Q_l", required=False),
            positive("downcomer_area", "Entrance area of the new downcomers.", "m**2", "A_d", required=False),
            positive(
                "downcomer_velocity",
                "Largest velocity of clear liquid allowed at this entrance.",
                "m/s",
                "u_d",
                required=False,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("vapor_gain", "Vapour load after the revamp over that at present, as the trays allow.", "1", "r_T"),
            Output(
                "downcomer_gain",
                "Liquid load after the revamp over that at present, as the downcomers allow.",
                "1",
                "r_D",
            ),
            Output("new_feed", "Feed after the revamp.", "kg/h", "F_2"),
            Output("feed_gain", "More feed than at present.", "%", "δ_F"),
            Output("downcomer_limit", "1 if the downcomers set the limit, 0 if the trays do.", "1", "i_D"),
            Output("same_trays_gain", "More feed that the present trays would allow at the planned load.", "%", "δ_1"),
        ),
        formulas=(
            "r_T = C_2·A_2·η_2/(C_1·A_1·η_1)",
            "r_D = 3600·u_d·A_d/Q_l",
            "F_2 = F·min(r_T, r_D)/r_V",
            "δ_F = 100·(F_2/F − 1)",
            "δ_1 = 100·(η_2/η_1 − 1)",
        ),
        assumptions=(
            (
                "Pressure, densities and surface tension stay, so the vapour load follows the capacity factor and the "
                "area alone."
            ),
            "The liquid load over the trays grows in step with the vapour load.",
        ),
        limitations=(
            ("Reboiler, condenser, pumps, nozzles and piping must also take the new load. They are not checked here."),
            (
                "The capacity factor of new trays comes from the maker or from mechanical/S-4001 with the new tray "
                "spacing. No tray goes beyond the limit of mechanical/X-3001."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/S-4001",
            "mechanical/X-3001",
            "mechanical/X-3004",
            "mechanical/X-7205",
        ),
        formula=_formula,
    )
)

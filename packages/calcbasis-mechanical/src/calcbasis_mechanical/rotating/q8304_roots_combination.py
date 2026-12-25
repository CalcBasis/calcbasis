"""mechanical/Q-8304 — roots pump with a backing pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LEYBOLD_ROOTS, scope_error

CALC_ID = "mechanical/Q-8304"


def _formula(v, ctx):
    ratio = v["roots_speed"] / v["backing_speed"]
    efficiency = v["zero_flow_compression"] / (v["zero_flow_compression"] + ratio)
    speed = efficiency * v["roots_speed"]
    fore = v["forevacuum_pressure"]
    if fore > 110000.0:
        raise scope_error(CALC_ID, "the forevacuum pressure is above that of the air.", "Give it as absolute pressure.")
    inlet = fore * v["backing_speed"] / speed
    if inlet >= fore:
        raise scope_error(
            CALC_ID,
            "the Roots pump does not compress the gas.",
            "It must be larger than the backing pump by more than its slip.",
        )
    swept = v["roots_speed"] / 3600.0
    difference = fore - inlet
    out = {
        "effective_speed": speed,
        "inlet_pressure": inlet,
        "volumetric_efficiency": efficiency,
        "compression": fore / inlet,
        "speed_ratio": ratio,
        "throughput": fore * v["backing_speed"] / 3600.0,
        "pressure_difference": difference,
        "compression_power": swept * difference,
    }
    if v["loss_energy"] is not None:
        out["shaft_power"] = swept * difference + v["loss_energy"] * v["roots_speed"]
    if v["largest_difference"] is not None and difference > v["largest_difference"] * (1.0 + 1e-9):
        ctx.warn(
            "overload", "The pressure difference is above the allowed one: the Roots pump overheats or its valve opens."
        )
    if efficiency < 0.5:
        ctx.warn("poor_match", "More than half of the swept volume flows back: use a larger backing pump.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Roots pump with a backing pump",
        version="1.0.0",
        summary="Pumping speed at the inlet of a Roots pump in front of a backing pump, from the largest compression without flow and the ratio of the two speeds, with the inlet pressure, the volumetric efficiency and the power.",
        keywords=(
            "Roots pump",
            "vacuum booster",
            "backing pump",
            "forepump",
            "zero flow compression",
            "effective pumping speed",
            "罗茨泵",
            "前级泵",
            "机械增压泵",
            "零流量压缩比",
            "有效抽速",
        ),
        inputs=(
            Param(
                "roots_speed",
                "Theoretical pumping speed of the Roots pump: swept volume times speed.",
                unit="m**3/h",
                symbol="S_th",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "backing_speed",
                "Pumping speed of the backing pump at the forevacuum pressure.",
                unit="m**3/h",
                symbol="S_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "forevacuum_pressure",
                "Pressure between the two pumps, absolute.",
                unit="Pa",
                symbol="p_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "zero_flow_compression",
                "Largest compression of the Roots pump without flow at this forevacuum pressure, from the maker.",
                symbol="k_0",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "loss_energy",
                "Losses of bearings, gears and seals per volume swept.",
                unit="W*hour/m**3",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "largest_difference",
                "Largest pressure difference that the Roots pump may carry.",
                unit="Pa",
                symbol="Δp_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_speed", "Pumping speed at the inlet.", "m**3/h", "S_eff"),
            Output("inlet_pressure", "Pressure at the inlet, absolute.", "Pa", "p_a"),
            Output("volumetric_efficiency", "Effective over theoretical pumping speed.", "1", "η"),
            Output("compression", "Compression of the Roots pump.", "1", "k"),
            Output("speed_ratio", "Theoretical speed of the Roots pump over that of the backing pump.", "1", "k_th"),
            Output("throughput", "Gas flow as pressure times volume flow.", "Pa*m**3/s", "q"),
            Output("pressure_difference", "Pressure difference over the Roots pump.", "Pa", "Δp"),
            Output("compression_power", "Power for the compression.", "W", "P_c"),
            Output("shaft_power", "Power with the losses.", "W", "P"),
        ),
        formulas=(
            "k_th = S_th/S_v, η = k_0/(k_0 + k_th)",
            "S_eff = η·S_th, p_a = p_v·S_v/S_eff",
            "k = p_v/p_a = η·k_th",
            "P_c = S_th·(p_v − p_a), P = P_c + c·S_th",
        ),
        assumptions=(
            "The gas keeps its temperature, so pressure times volume flow is the same in both pumps.",
            "No gas flows through an overflow valve.",
            "The gas is air or near to it, as the largest compression depends a little on the gas.",
        ),
        limitations=(
            "The largest compression and the backing pump speed change with the pressure: repeat the calculation along the curve of the backing pump.",
            "Pumping lines before and between the pumps are not included.",
            "Vapours that condense in the backing pump need a check of their own.",
        ),
        sources=(LEYBOLD_ROOTS,),
        related=(
            "mechanical/Q-8303",
            "mechanical/Q-8301",
            "mechanical/Q-8101",
        ),
        formula=_formula,
    )
)

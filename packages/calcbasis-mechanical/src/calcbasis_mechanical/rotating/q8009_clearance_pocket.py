"""mechanical/Q-8009 — capacity control of a reciprocating compressor by clearance."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IDEAL_GAS, one_of, ordered, scope_error

CALC_ID = "mechanical/Q-8009"


def _formula(v, ctx):
    ordered(CALC_ID, v["suction_pressure"], v["discharge_pressure"])
    given = one_of(CALC_ID, v, ("capacity_share", "added_clearance"))
    w = (v["discharge_pressure"] / v["suction_pressure"]) ** (1.0 / v["expansion_exponent"]) - 1.0
    closed = 1.0 - v["other_losses"] - v["clearance"] * w
    if closed <= 0.0:
        raise scope_error(
            CALC_ID,
            "the cylinder delivers nothing even without the pocket.",
            "Lower the pressure ratio or the clearance.",
        )
    if given == "capacity_share":
        share = v["capacity_share"]
        added = (1.0 - share) * closed / w
    else:
        added = v["added_clearance"]
        share = max(0.0, 1.0 - added * w / closed)
        if share == 0.0:
            ctx.warn("no_delivery", "With this pocket the cylinder end delivers nothing; the gas in it only heats up.")
    out = {
        "share": share,
        "pocket_clearance": added,
        "volumetric_efficiency": closed,
        "volumetric_efficiency_open": share * closed,
        "clearance_for_zero": closed / w,
    }
    if v["swept_volume"] is not None:
        out["pocket_volume"] = added * v["swept_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Capacity control of a reciprocating compressor by clearance",
        version="1.0.0",
        summary="Capacity of a compressor cylinder when a clearance pocket is opened, or the pocket volume for a wanted reduction of the capacity, from the pressure ratio and the exponent of the re-expansion.",
        keywords=(
            "clearance pocket",
            "reciprocating compressor capacity control",
            "added clearance volume",
            "volumetric efficiency unloading",
            "余隙调节",
            "余隙容积",
            "气量调节",
            "往复压缩机卸荷",
            "补充余隙",
        ),
        inputs=(
            Param(
                "suction_pressure",
                "Absolute suction pressure.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute discharge pressure.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Clearance without the pocket, over the swept volume.",
                symbol="c_0",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "expansion_exponent",
                "Exponent of the re-expansion of the gas in the clearance.",
                symbol="n_e",
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "other_losses",
                "Loss of volumetric efficiency by heating and leakage.",
                symbol="l",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "capacity_share",
                "Wanted capacity over that without the pocket. Give this or the added clearance.",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "added_clearance",
                "Clearance added by the pocket, over the swept volume.",
                symbol="c_a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "swept_volume",
                "Swept volume of the cylinder end with the pocket.",
                unit="L",
                symbol="V_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("share", "Capacity with the pocket over that without.", "1", "x"),
            Output("pocket_clearance", "Clearance added by the pocket.", "1", "c_a"),
            Output("volumetric_efficiency", "Volumetric efficiency without the pocket.", "1", "η_v0"),
            Output("volumetric_efficiency_open", "Volumetric efficiency with the pocket.", "1", "η_v"),
            Output("pocket_volume", "Volume of the pocket.", "L", "V_a"),
            Output("clearance_for_zero", "Added clearance at which the end stops delivering.", "1", "c_z"),
        ),
        formulas=(
            "w = (p_2/p_1)^(1/n_e) − 1",
            "η_v0 = 1 − l − c_0·w, η_v = 1 − l − (c_0 + c_a)·w",
            "x = η_v/η_v0, c_a = (1 − x)·η_v0/w",
            "V_a = c_a·V_h, c_z = η_v0/w",
        ),
        assumptions=(
            "The gas in the pocket is compressed and expands again without loss.",
            "The other losses do not change when the pocket opens.",
        ),
        limitations=(
            "The pocket works only at a good pressure ratio; near ratio 1 it does nothing.",
            "In a machine with stages the pressures between them move when one cylinder is unloaded.",
        ),
        sources=(IDEAL_GAS,),
        related=(
            "mechanical/Q-8002",
            "mechanical/Q-8003",
            "mechanical/Q-8006",
        ),
        formula=_formula,
    )
)

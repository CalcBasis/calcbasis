"""mechanical/M-2204 — tangential keys: sizes of keyway and key (ISO 3117) and torque."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-2204"
ISO_3117 = Source(
    title="ISO 3117:1977, Tangential keys and keyways (as IS 2291:1990)",
    publisher="ISO, 1977; Bureau of Indian Standards, 1990",
    license_status="cite_only",
    section="Notes 1 to 4 to the table and the note on severe shocks",
    url="https://law.resource.org/pub/in/bis/S01/is.2291.1990.pdf",
    note="Read in the identical Indian Standard. The table of key heights for shafts of 60 to 630 mm is not reproduced; the height is an "
    "input there. Rows of the table are verification cases.",
)
PUSH = Source(
    title="Pressure on a pair of tangential keys",
    license_status="own_derivation",
    note="A pair of keys passes the force F through its narrow side between the wall of the shaft and the wall of the hub. The force acts in "
    "the middle of the height t, so its arm is (d − t)/2, and T = p·(t − s)·l·(d − t)/2 with the chamfer s taken off. One pair works for "
    "each direction of rotation. Friction between hub and shaft is left out.",
)


def _formula(v, ctx):
    d, rule = v["shaft_diameter"], v["proportion"]
    if rule == "given":
        need(CALC_ID, v, "a key height from the table", "key_height")
        t = v["key_height"]
    else:
        if v["key_height"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: key_height is given, but the proportion {rule} calculates it.",
                hint="Leave out key_height, or choose the proportion given.",
            )
        if rule == "large_shaft":
            if d <= 630.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the rule 0.068·d is for shafts above 630 mm, not for {d:g} mm.",
                    hint="Take the height from the table of ISO 3117 and choose the proportion given, or severe_shocks.",
                )
            t = math.floor(0.068 * d + 1e-9)
        else:
            t = 0.1 * d
    if t >= d / 4.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a key height of {t:g} mm is too much for a shaft of {d:g} mm.",
            hint="The height is about 7 to 11 percent of the diameter.",
        )
    deep = t + (0.3 if t <= 10.0 else 0.4 if t <= 45.0 else 0.5)
    out = {
        "key_height_result": t,
        "key_width": math.sqrt(t * (d - t)),
        "shaft_depth": deep,
        "shaft_width": math.sqrt(deep * (d - deep)),
        "height_ratio": t / d,
    }
    hub = v["hub_length"]
    if hub is not None:
        out |= {"key_length_low": 1.1 * hub, "key_length_high": 1.15 * hub}
    if v["torque"] is not None or v["allowable_pressure"] is not None:
        need(CALC_ID, v, "the pressure on the keys", "torque", "hub_length", "chamfer")
        face = t - v["chamfer"]
        if face <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the chamfer of {v['chamfer']:g} mm leaves nothing of the height of {t:g} mm.",
                hint="Chamfers are about a tenth of the key height.",
            )
        force = 2.0 * v["torque"] * 1e3 / (d - t)
        out |= {"key_force": force / 1e3, "pressure": force / (face * hub)}
        if v["allowable_pressure"] is not None:
            out["utilization"] = out["pressure"] / v["allowable_pressure"]
            out["torque_capacity"] = v["torque"] / out["utilization"]
            if out["utilization"] > 1.0 + 1e-9:
                ctx.warn("pressure_too_high", "The pressure on the keys is too high. Use a longer hub or higher keys.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tangential keys: keyway size and pressure",
        version="1.0.0",
        summary="Width and depth of tangential keys and their keyways by ISO 3117 for a shaft diameter, and the pressure on the keys under a "
        "torque.",
        keywords=(
            "tangential key",
            "tangential keyway",
            "ISO 3117",
            "DIN 271",
            "key for heavy shock torque",
            "keys at 120 degrees",
            "Kennedy key",
            "切向键",
            "切向键键槽尺寸",
            "切向键宽度",
            "GB/T 1974",
            "重载冲击 键连接",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "mm", "d"),
            Param(
                "proportion",
                "Where the key height comes from: given from the table, the rule for shafts above 630 mm, or the rule for severe shocks.",
                kind="choice",
                choices=("given", "large_shaft", "severe_shocks"),
                default="given",
                default_reason="height from the table of the standard",
            ),
            optional("key_height", "Height of the key from the table, with the proportion given.", "mm", "t"),
            optional("hub_length", "Length of the hub.", "mm", "l"),
            optional("torque", "Torque in one direction.", "N*m", "T"),
            Param("chamfer", "Chamfer of the key edges.", unit="mm", symbol="s", required=False, hard_min=0.0),
            optional("allowable_pressure", "Allowable pressure of the weakest part, often the hub.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("key_height_result", "Height of the key, also depth of the keyway in the hub.", "mm", "t_1"),
            Output("key_width", "Width of the key and largest width of the keyway in the hub.", "mm", "b"),
            Output("shaft_depth", "Depth of the keyway in the shaft.", "mm", "t_2"),
            Output("shaft_width", "Least width of the keyway in the shaft.", "mm", "b_2"),
            Output("key_length_low", "Key length, lower value.", "mm", "l_k1"),
            Output("key_length_high", "Key length, upper value.", "mm", "l_k2"),
            Output("pressure", "Pressure on the narrow side of the keys.", "MPa", "p"),
            Output("utilization", "Pressure over the allowable pressure.", "1", "p/p_zul"),
            Output("torque_capacity", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("key_force", "Force through one pair of keys.", "kN", "F"),
            Output("height_ratio", "Key height over shaft diameter.", "1", "t/d", intermediate=True),
        ),
        formulas=(
            "large shaft: t = 0.068·d, rounded down to a whole mm; severe shocks: t = 0.1·d",
            "t_1 = t, b = √(t·(d − t))",
            "t_2 = t + 0.3 mm up to t = 10 mm, t + 0.4 mm up to 45 mm, t + 0.5 mm above",
            "b_2 = √(t_2·(d − t_2))",
            "l_k1 = 1.1·l, l_k2 = 1.15·l",
            "F = 2·T/(d − t), p = F/((t − s)·l), T_zul = T·p_zul/p",
        ),
        assumptions=(
            "Two pairs of keys at 120°, each a pair of wedges with a taper of 1:100. Each pair works for one direction.",
            "The pressure is even over the hub length and the height without the chamfer.",
        ),
        limitations=(
            "For shafts up to 630 mm take the height of the next larger diameter in the table.",
            "The force from driving the keys in and the burst stress in the hub are not covered.",
            "The pairs may also sit 180° apart, to make the keyways easier to cut, if maker and buyer agree.",
        ),
        sources=(ISO_3117, PUSH),
        related=("mechanical/M-2205", "mechanical/M-2209"),
        formula=_formula,
    )
)

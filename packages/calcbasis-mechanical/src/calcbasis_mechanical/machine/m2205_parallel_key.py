"""mechanical/M-2205 — parallel key: bearing pressure and shear by the simple method."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

CALC_ID = "mechanical/M-2205"

STATICS = Source(
    title="Equilibrium of a parallel key between shaft and hub",
    license_status="own_derivation",
    note="The tangential force at the shaft surface F = 2T/d is carried by uniform pressure on the flank of the "
    "key and by uniform shear over its width. Statics only; no allowable value is suggested.",
)
IS_2048 = Source(
    title="IS 2048:1983, Specification for parallel keys and keyways",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    section="Fig. 1 (types of key), table 3 (shaft diameters)",
    url="https://law.resource.org/pub/in/bis/S01/is.2048.1983.pdf",
    note="Read for the shapes of the key ends and the usual range of key width. The key size is an input.",
)

# key ends -> how many key widths of the length do not bear on a straight flank
END_LOSS = {"square": 0.0, "one_round": 0.5, "both_round": 1.0}


def _formula(v, ctx):
    torque, d, b, h = v["torque"] * 1e3, v["shaft_diameter"], v["key_width"], v["key_height"]
    length, count = v["key_length"], v["key_count"]
    lost = END_LOSS[v["key_ends"]] * b
    bearing_length = length - lost
    if bearing_length <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a key of {length:g} mm with these ends has no straight flank ({lost:g} mm is lost).",
            hint="key_length is the overall length of the key, including the rounded ends.",
        )
    contact = v["contact_height"]
    if contact is None:
        contact = 0.5 * h
        ctx.default_used("contact_height", contact, "mm", "half of the key height bears on the shaft and on the hub")
    elif contact >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the contact height ({contact:g} mm) must be below the key height ({h:g} mm).",
            hint="It is the height of the key flank inside the hub or inside the shaft, whichever is smaller.",
        )
    force = 2.0 * torque / d
    pressure = force / (contact * bearing_length * count)
    shear = force / (b * bearing_length * count)
    out = {
        "bearing_pressure": pressure,
        "shear_stress": shear,
        "tangential_force": force / 1e3,
        "bearing_length": bearing_length,
    }
    capacity, needed = [], []
    if v["allowable_pressure"] is not None:
        out["pressure_utilization"] = pressure / v["allowable_pressure"]
        capacity.append(v["allowable_pressure"] * contact * bearing_length * count * d / 2e3)
        needed.append(force / (contact * count * v["allowable_pressure"]))
    if v["allowable_shear_stress"] is not None:
        out["shear_utilization"] = shear / v["allowable_shear_stress"]
        capacity.append(v["allowable_shear_stress"] * b * bearing_length * count * d / 2e3)
        needed.append(force / (b * count * v["allowable_shear_stress"]))
    if capacity:
        out["torque_capacity"] = min(capacity)
        out["required_key_length"] = max(needed) + lost
        if torque / 1e3 > min(capacity) * (1.0 + 1e-9):
            ctx.warn(
                "key_overloaded",
                f"The torque is above the capacity of the key, {min(capacity):.4g} N·m; a key length of "
                f"{max(needed) + lost:.4g} mm would be needed.",
            )
    if bearing_length > 1.5 * d:
        ctx.warn(
            "long_key",
            f"The bearing length is {bearing_length / d:.2g} times the shaft diameter. The shaft twists inside the "
            "hub, so a long key is loaded mostly at the end where the torque enters and the mean pressure is too "
            "favourable.",
        )
    if count > 1.0:
        ctx.warn(
            "load_sharing",
            "Equal sharing between the keys is assumed. Manufacturing tolerances make one key carry more; reduce "
            "the allowable values to allow for that.",
        )
    return out


def _allowable(name: str, text: str, symbol: str) -> Param:
    return Param(
        name, text, unit="MPa", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


def _length(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(
        name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Parallel key: bearing pressure, shear stress and torque capacity",
        version="1.0.0",
        summary=(
            "Mean bearing pressure on the flank and shear stress of a parallel key that transmits a torque "
            "between shaft and hub. With allowable values it gives the utilization, the torque the key can "
            "carry and the key length needed."
        ),
        keywords=(
            "parallel key",
            "keyway",
            "feather key",
            "key bearing stress",
            "key shear",
            "key length",
            "shaft hub connection",
            "平键",
            "键连接",
            "键的挤压强度",
            "键的剪切强度",
            "键长计算",
            "键槽",
            "轴毂连接",
        ),
        inputs=(
            Param("torque", "Torque carried by the key connection.", unit="N*m", symbol="T", hard_min=0.0),
            _length("shaft_diameter", "Shaft diameter at the key.", "d"),
            _length("key_width", "Width of the key.", "b"),
            _length("key_height", "Height of the key.", "h"),
            _length("key_length", "Overall length of the key, rounded ends included.", "l"),
            Param(
                "key_ends",
                "Shape of the key ends: both_round, one_round or square.",
                kind="choice",
                choices=("both_round", "one_round", "square"),
                default="both_round",
                default_reason="usual key in an end-milled keyway, and the shortest bearing length",
            ),
            _length(
                "contact_height",
                "Height of key flank that bears, the smaller of the parts in the shaft and in the hub, less "
                "chamfers (optional; half the key height when omitted).",
                "h_c",
                required=False,
            ),
            Param(
                "key_count",
                "Number of keys around the shaft.",
                symbol="n_k",
                default=1.0,
                default_reason="one key",
                hard_min=1.0,
                hard_max=4.0,
                whole=True,
            ),
            _allowable(
                "allowable_pressure",
                "Allowable bearing pressure of the weakest of key, shaft and hub (optional).",
                "p_allow",
            ),
            _allowable("allowable_shear_stress", "Allowable shear stress of the key (optional).", "τ_allow"),
        ),
        outputs=(
            Output("bearing_pressure", "Mean pressure on the key flank.", "MPa", "p"),
            Output("shear_stress", "Mean shear stress in the key.", "MPa", "τ"),
            Output("pressure_utilization", "Pressure over the allowable one.", "1", "u_p"),
            Output("shear_utilization", "Shear stress over the allowable one.", "1", "u_τ"),
            Output("torque_capacity", "Torque at which the first given limit is reached.", "N*m", "T_max"),
            Output("required_key_length", "Overall key length for the given limits.", "mm", "l_req"),
            Output("tangential_force", "Tangential force at the shaft surface.", "kN", "F_t"),
            Output("bearing_length", "Length of straight flank.", "mm", "l_e", intermediate=True),
        ),
        formulas=(
            "F_t = 2·T/d",
            "l_e = l − b (both ends round), l − b/2 (one), l (square)",
            "h_c = h/2 when not given",
            "p = F_t/(h_c·l_e·n_k)",
            "τ = F_t/(b·l_e·n_k)",
        ),
        assumptions=(
            "Pressure and shear are uniform along the key; friction of the fit between hub and shaft carries nothing.",
            "The force acts at the shaft surface.",
        ),
        limitations=(
            "Does not choose the key size for a shaft diameter; take b and h from ISO 773, DIN 6885 or GB/T 1096.",
            "Simple method: load distribution along the key, alternating torque and number of load peaks are "
            "not considered.",
            "The keyway also weakens the shaft; check its fatigue strength separately.",
        ),
        checks=(
            Check(
                "key_narrower_than_shaft",
                "hard",
                "The key must be narrower than the shaft (b < d).",
                lambda v: v["key_width"] < v["shaft_diameter"],
            ),
            Check(
                "usual_key_width",
                "soft",
                "The keys of IS 2048 table 3 are between 0.2 and 0.4 of the shaft diameter wide.",
                lambda v: 0.2 <= v["key_width"] / v["shaft_diameter"] <= 0.4,
                hint="Check that the width, the height and the shaft diameter are not mixed up.",
            ),
        ),
        sources=(STATICS, IS_2048),
        related=("mechanical/M-2001", "mechanical/M-2005", "mechanical/M-2006"),
        formula=_formula,
    )
)

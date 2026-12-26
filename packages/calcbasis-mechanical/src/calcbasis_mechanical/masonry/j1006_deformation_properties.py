"""mechanical/J-1006 — elastic modulus, movement and friction of masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, missing, wrong

CALC_ID = "mechanical/J-1006"


# multiples of f, or MPa for stone, Table 3.2.5-1
_MODULUS = {
    "fired_brick": {"M10": 1600.0, "M7.5": 1600.0, "M5": 1600.0, "M2.5": 1390.0},
    "concrete_brick": {"M10": 1600.0, "M7.5": 1600.0, "M5": 1600.0},
    "autoclaved_brick": {"M10": 1060.0, "M7.5": 1060.0, "M5": 1060.0},
    "concrete_block": {"M10": 1700.0, "M7.5": 1600.0, "M5": 1500.0},
    "light_block": {"M10": 1700.0, "M7.5": 1600.0, "M5": 1500.0},
    "rough_stone": {"M7.5": 5650.0, "M5": 4000.0, "M2.5": 2250.0},
    "fine_stone": {"M7.5": 17000.0, "M5": 12000.0, "M2.5": 6750.0},
}
# 1e-6/K and mm/m, Table 3.2.5-2
_MOVEMENT = {
    "fired_brick": (5.0, 0.1),
    "autoclaved_brick": (8.0, 0.2),
    "concrete_brick": (10.0, 0.2),
    "concrete_block": (10.0, 0.2),
    "light_block": (10.0, 0.3),
    "rough_stone": (8.0, None),
    "fine_stone": (8.0, None),
}
# dry and wet, Table 3.2.5-3
_FRICTION = {
    "masonry_or_concrete": (0.70, 0.60),
    "timber": (0.60, 0.50),
    "steel": (0.45, 0.35),
    "sand_or_gravel": (0.60, 0.50),
    "silt": (0.55, 0.40),
    "clay": (0.50, 0.30),
}


def _formula(v, ctx):
    kind = v["masonry"]
    row = _MODULUS[kind]
    if v["mortar"] not in row:
        raise wrong(CALC_ID, f"the table has no {kind} with mortar {v['mortar']}.", f"It has {', '.join(row)}.")
    modulus = row[v["mortar"]]
    if not kind.endswith("stone"):
        if v["strength"] is None:
            raise missing(CALC_ID, "the modulus of this masonry grows with its strength.", "Give strength.")
        modulus *= v["strength"]
    expansion, shrinkage = _MOVEMENT[kind]
    out = {"elastic_modulus": modulus, "shear_modulus": 0.4 * modulus, "thermal_expansion": expansion * 1e-6}
    if shrinkage is not None:
        out["shrinkage"] = shrinkage * 1e-3
    if v["length"] is not None:
        if v["temperature_change"] is not None:
            out["thermal_length_change"] = expansion * 1e-3 * v["temperature_change"] * v["length"]
        if shrinkage is not None:
            out["shrinkage_shortening"] = shrinkage * v["length"]
    elif v["temperature_change"] is not None:
        raise missing(CALC_ID, "a temperature change needs the length of the wall.", "Give length.")
    if v["sliding_on"] is not None:
        out["friction"] = _FRICTION[v["sliding_on"]][v["surface"] == "wet"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic modulus, movement and friction of masonry (GB 50003)",
        version="1.0.0",
        summary="Elastic modulus and shear modulus of masonry, its thermal expansion and shrinkage with the change of length they cause, and the friction coefficient of masonry on other materials.",
        keywords=(
            "masonry elastic modulus",
            "shear modulus",
            "thermal expansion",
            "shrinkage",
            "friction coefficient",
            "movement joint",
            "砌体弹性模量",
            "剪变模量",
            "线膨胀系数",
            "收缩率",
            "摩擦系数",
            "温度变形",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "masonry",
                "Kind of masonry. rough_stone: dressed stone with rough faces and rubble. fine_stone: dressed stone with smooth faces. The two kinds of block are without grout.",
                kind="choice",
                choices=(
                    "fired_brick",
                    "concrete_brick",
                    "autoclaved_brick",
                    "concrete_block",
                    "light_block",
                    "rough_stone",
                    "fine_stone",
                ),
            ),
            Param(
                "mortar",
                "Strength grade of the mortar, M, Mb or Ms. Choose M10 for all stronger mortars too.",
                kind="choice",
                choices=("M10", "M7.5", "M5", "M2.5"),
            ),
            Param(
                "strength",
                "Design compressive strength of the masonry without the adjustment factor γ_a. Not needed for stone.",
                unit="MPa",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the wall, for its change of length.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_change",
                "Change of the temperature, negative for cooling.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                hard_min=-150.0,
                hard_max=150.0,
            ),
            Param(
                "sliding_on",
                "What the masonry slides on.",
                kind="choice",
                choices=("masonry_or_concrete", "timber", "steel", "sand_or_gravel", "silt", "clay"),
                required=False,
            ),
            Param(
                "surface",
                "State of the sliding face.",
                kind="choice",
                choices=("dry", "wet"),
                required=False,
                default="wet",
                default_reason="the lower friction",
            ),
        ),
        outputs=(
            Output("elastic_modulus", "Elastic modulus.", "MPa", "E"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G"),
            Output("thermal_expansion", "Coefficient of thermal expansion.", "1/K", "α_T"),
            Output("shrinkage", "Shrinkage strain, a shortening. Without a value for stone.", "1", "ε_s"),
            Output("thermal_length_change", "Free change of length from the temperature.", "mm", "ΔL_T"),
            Output("shrinkage_shortening", "Free shortening from shrinkage.", "mm", "ΔL_s"),
            Output("friction", "Friction coefficient.", "1", "μ"),
        ),
        formulas=(
            "E = k·f: fired and concrete brick k = 1600 (M2.5: 1390), autoclaved brick 1060, block 1700, 1600, 1500 for M10, M7.5, M5",
            "stone: E = 5650, 4000, 2250 MPa for M7.5, M5, M2.5; smooth faces three times as much",
            "G = 0.4·E",
            "ΔL_T = α_T·ΔT·L, ΔL_s = ε_s·L",
        ),
        assumptions=(
            "The wall is free to move. Restraint turns the change of length into stress.",
            "The shrinkage is that of masonry whose units have reached the age that the product standard asks for.",
        ),
        limitations=(
            SCOPE,
            "Grouted block masonry has 2000 times its own strength as modulus, see mechanical/J-1003.",
            "The modulus is meant for short loads; creep is not in it.",
            "Poisson's ratio of fired brick masonry may be taken as 0.15.",
        ),
        sources=(gb50003("3.2.5", "Tables 3.2.5-1 to 3.2.5-3 with their notes."),),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1002",
            "mechanical/J-1003",
            "mechanical/J-2104",
        ),
        formula=_formula,
    )
)

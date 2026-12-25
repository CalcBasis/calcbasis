"""mechanical/Q-3207 — wall of a pump casing: cylinder and volute."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import TORUS_SHELL, scope_error

CALC_ID = "mechanical/Q-3207"


def _formula(v, ctx):
    p, bore = v["pressure"], v["inner_diameter"]
    factor = 1.0
    if v["shape"] == "volute":
        if v["centre_radius"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a volute needs centre_radius.", hint="Give it or choose cylinder."
            )
        if v["centre_radius"] <= 0.55 * bore:
            raise scope_error(CALC_ID, "the section reaches the shaft.", "Check centre_radius and inner_diameter.")
        factor = (2.0 * v["centre_radius"] - 0.5 * bore) / (2.0 * (v["centre_radius"] - 0.5 * bore))
    allowed = v["allowed_stress"] * v["quality_factor"]
    if factor * p >= 0.4 * allowed:
        raise scope_error(CALC_ID, "the pressure is too high for a thin wall.", "Use a thick-walled calculation.")
    net = factor * p * bore / (2.0 * allowed - factor * p)
    out = {
        "needed_wall": net + v["allowance"],
        "net_wall": net,
        "shape_factor": factor,
        "test_pressure": v["test_factor"] * p,
    }
    if v["wall"] is not None:
        left = v["wall"] - v["allowance"]
        if left <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the allowance uses up the wall.", hint="Check wall and allowance."
            )
        stress = factor * p * (bore + left) / (2.0 * left)
        out["stress"] = stress
        out["stress_use"] = stress / allowed
        out["test_stress"] = factor * out["test_pressure"] * (bore + v["wall"]) / (2.0 * v["wall"])
        if stress > allowed * (1.0 + 1e-9):
            ctx.warn("wall_too_thin", "The stress is above the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall of a pump casing: cylinder and volute",
        version="1.0.0",
        summary="Wall thickness that a barrel or a volute casing of a pump needs for its pressure, with the volute taken as a torus, the stress in a given wall and the stress at the hydrostatic test.",
        keywords=(
            "pump casing thickness",
            "volute wall",
            "barrel casing",
            "torus stress",
            "hydrostatic test",
            "casing stress",
            "泵壳壁厚",
            "蜗壳壁厚",
            "筒体",
            "环壳应力",
            "水压试验",
        ),
        inputs=(
            Param(
                "pressure",
                "Design pressure of the casing, gauge.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("shape", "Shape of the casing.", kind="choice", choices=("cylinder", "volute")),
            Param(
                "inner_diameter",
                "Inner diameter of the barrel, or of the largest section of the volute.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "centre_radius",
                "Radius from the shaft to the centre of that section, for a volute.",
                unit="mm",
                symbol="R_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Allowed stress of the casing material.",
                unit="MPa",
                symbol="σ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "quality_factor",
                "Factor for castings or welds.",
                symbol="E",
                required=False,
                default=1.0,
                default_reason="full quality",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "allowance", "Allowance for corrosion, wear and casting tolerance.", unit="mm", symbol="c", hard_min=0.0
            ),
            Param(
                "wall",
                "Wall thickness that is present, with the allowance.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_factor", "Hydrostatic test pressure over design pressure.", symbol="k", hard_min=1.0, hard_max=3.0
            ),
        ),
        outputs=(
            Output("needed_wall", "Needed wall with the allowance.", "mm", "t_n"),
            Output("net_wall", "Needed wall without the allowance.", "mm", "t_o"),
            Output("shape_factor", "Hoop stress of the shape over that of a cylinder.", "1", "f"),
            Output("stress", "Stress in the present wall without the allowance.", "MPa", "σ"),
            Output("stress_use", "This stress over the allowed one.", "1", "u"),
            Output("test_pressure", "Test pressure.", "MPa", "p_t"),
            Output("test_stress", "Stress at the test in the new wall.", "MPa", "σ_t"),
        ),
        formulas=(
            "t_o = f·p·d/(2·σ_z·E − f·p), t_n = t_o + c",
            "cylinder: f = 1; volute: f = (2·R_c − r)/[2·(R_c − r)], r = d/2",
            "σ = f·p·(d + s)/(2·s), s = t − c",
            "p_t = k·p, u = σ/(σ_z·E)",
        ),
        assumptions=(
            "The wall is thin, and the hoop stress is even over it.",
            "A volute acts like a closed torus with its largest section; this leaves out the opening to the impeller.",
        ),
        limitations=(
            "The open side of a volute, the tongue, flanges, nozzles and feet bend the wall: this is only a first size.",
            "Loads from the piping and the stiffness needed at the wear rings often ask for more wall.",
            "Casings under a pressure vessel or pump standard must follow that standard.",
        ),
        sources=(TORUS_SHELL,),
        related=(
            "mechanical/Q-3005",
            "mechanical/Q-2206",
            "mechanical/P-101",
        ),
        formula=_formula,
    )
)

"""mechanical/L-5406 — thermal thrust of equipment supports and pipe racks, GB 51006-2014 5.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb51006 import gb51006

CALC_ID = "mechanical/L-5406"

FRICTION = {"concrete": 0.45, "steel": 0.30, "stainless_steel": 0.15, "ptfe": 0.10, "roller": 0.10}


def restraint_factor(count, ratio):
    """k_j of 5.6.10 from the number of pipes and the weight share of the main hot pipe."""
    if count < 3:
        return 1.0
    if count == 3:
        return min(1.0, max(0.5, 0.5 + 0.5 * (ratio - 0.5) / 0.2))
    if ratio >= 0.8:
        return 1.0
    if ratio > 0.6:
        return 0.5 + 0.5 * (ratio - 0.6) / 0.2
    return max(0.2, (13.0 * ratio - 1.0) / (21.0 * ratio + 1.0))


def _formula(v, ctx):
    mu, temperature = FRICTION[v["support"]], v["temperature"]
    if v["object"] == "equipment":
        if temperature < 80.0:
            ctx.warn("thrust_ignored", "Below 80 °C the friction of equipment may be left out (5.6.4).")
        thrust = mu * v["vertical_load"] if temperature >= 80.0 else 0.0
        return {"thrust": thrust, "friction_coefficient": mu, "friction_thrust": mu * v["vertical_load"]}
    if v["pipe_count"] is None or v["main_pipe_load"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a pipe rack needs pipe_count and main_pipe_load.", hint="The restraint factor depends on both (5.6.10).")  # fmt: skip
    if v["main_pipe_load"] > v["vertical_load"]:
        raise CalcError("invalid_value", f"{CALC_ID}: main_pipe_load is part of vertical_load.", hint="Give the load of all pipes as vertical_load.")  # fmt: skip
    count, ratio = int(v["pipe_count"]), v["main_pipe_load"] / v["vertical_load"]
    k = restraint_factor(count, ratio)
    friction = k * mu * v["vertical_load"]
    out = {"friction_coefficient": mu, "friction_thrust": friction, "restraint_factor": k, "main_pipe_share": ratio}
    thrust = friction
    flexible = (v["rack_stiffness"], v["pipe_expansion"], v["rack_height"])
    if any(x is not None for x in flexible):
        if any(x is None for x in flexible):
            raise CalcError("missing_input", f"{CALC_ID}: a flexible rack needs rack_stiffness, pipe_expansion and rack_height.", hint="Leave all three out for a stiff rack.")  # fmt: skip
        out["flexible_thrust"] = 3.0 * v["rack_stiffness"] * k * v["pipe_expansion"] / 1000.0 / v["rack_height"] ** 3
        thrust = min(thrust, out["flexible_thrust"])
    if temperature <= 40.0 or (count >= 10 and temperature < 130.0) or ratio < 0.15:
        ctx.warn("thrust_ignored", "The thrust of a rack with sliding pipes may be left out here (5.6.6).")
        thrust = 0.0
    out["thrust"] = thrust
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal thrust of equipment supports and pipe racks (GB 51006)",
        version="1.0.0",
        summary="Horizontal thrust from the thermal movement of equipment on its supports and of pipes sliding on a rack to GB 51006-2014, with the restraint factor of cold pipes and the relief of a flexible rack.",
        keywords=(
            "GB 51006",
            "pipe rack thermal thrust",
            "friction force of pipes",
            "restraint factor",
            "sliding support friction",
            "anchor force from thermal expansion",
            "管架水平推力",
            "牵制系数",
            "管道摩擦力",
            "设备支座摩擦力",
            "柔性管架",
        ),
        inputs=(
            Param(
                "object",
                "Equipment on its supports, or pipes sliding on a rack.",
                kind="choice",
                choices=("pipe_rack", "equipment"),
                default="pipe_rack",
                default_reason="Sliding pipes.",
            ),
            Param(
                "vertical_load",
                "Operating vertical load on the support, or of all pipes on the beam or rack.",
                unit="kN",
                symbol="G_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support",
                "Surface that the shoe slides on: concrete, steel, stainless steel, PTFE plate, or roller.",
                kind="choice",
                choices=("steel", "concrete", "stainless_steel", "ptfe", "roller"),
            ),
            Param(
                "temperature",
                "Highest temperature of the medium, with steam-out.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
                hard_max=1500.0,
            ),
            Param("pipe_count", "Number of pipes.", symbol="n", whole=True, required=False, hard_min=1, hard_max=500),
            Param(
                "main_pipe_load",
                "Operating weight of the hot pipe with the worst thrust.",
                unit="kN",
                symbol="G_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rack_stiffness",
                "Flexural stiffness EI of the rack columns along the pipes.",
                unit="kN*m^2",
                symbol="B_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_expansion",
                "Thermal movement of the main hot pipe at the rack.",
                unit="mm",
                symbol="Δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rack_height",
                "Height of the rack.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thrust", "Horizontal thrust.", "kN", "F_k"),
            Output("friction_coefficient", "Friction coefficient.", "1", "μ"),
            Output("friction_thrust", "Friction thrust.", "kN", "F_gk"),
            Output("restraint_factor", "Restraint factor.", "1", "k_j"),
            Output("main_pipe_share", "Weight of the main hot pipe over that of all pipes.", "1", "a"),
            Output("flexible_thrust", "Thrust that a flexible rack can take up.", "kN", "F_uk"),
        ),
        formulas=(
            "Equipment: F_k = μ G_k, 0 below 80 °C",
            "Rack: F_gk = k_j μ G_k, F_uk = 3 B_s k_j Δ/H³, F_k = min(F_gk, F_uk)",
            "a = G_1/G_k; n < 3: k_j = 1; n = 3: 0.5 for a ≤ 0.5 to 1 for a ≥ 0.7",
            "n ≥ 4: k_j = (13 a − 1)/(21 a + 1) ≥ 0.2 for a ≤ 0.6, linear to 1 at a = 0.8",
            "F_k = 0 for T ≤ 40 °C, for n ≥ 10 with T < 130 °C, or for a < 0.15",
        ),
        assumptions=(
            "μ: concrete 0.45, steel 0.30, stainless steel 0.15, PTFE plate 0.10, roller 0.10.",
            "B_s is used as the flexural stiffness of a cantilever, which is what the formula 3 B_s Δ/H³ means.",
        ),
        limitations=(
            "Anchor racks also take the spring force of expansion joints and the difference between both sides (5.6.5).",
            "For beams take the pipes of that beam; for columns and foundations those of the whole rack (5.6.9).",
            "Vibrating pipes need an extra factor (5.3.5).",
        ),
        sources=(
            gb51006(
                "5.6.4 to 5.6.10, Eq. 5.6.4, 5.6.7, 5.6.8, 5.6.10",
                "Friction coefficients, restraint factor, flexible racks and the limits below which the thrust is left out.",
            ),
        ),
        related=(
            "mechanical/L-4402",
            "mechanical/L-5405",
        ),
        formula=_formula,
    )
)

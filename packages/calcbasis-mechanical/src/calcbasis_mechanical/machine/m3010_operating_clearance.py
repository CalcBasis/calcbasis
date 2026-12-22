"""mechanical/M-3010 — bearing clearance in operation, after fitting and warming up."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing_fit import LAME, inner_ring, outer_ring
from ._drive import positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-3010"
HEAT = Source(
    title="Thermal expansion of rings and rolling elements",
    license_status="own_derivation",
    note="The race of the inner ring grows by α·F·Δt_i, two rolling elements by α·(E − F)·Δt_w and the race of the outer ring by α·E·Δt_e. "
    "A housing of another material changes the interference of the outer ring by D·(α_h·Δt_h − α·Δt_e).",
)
ROOM = 20.0


def _temperature(name: str, text: str, symbol: str, **more) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-100.0, hard_max=400.0, **more)


def _fit(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="um", symbol=symbol, default=0.0, default_reason="loose fit", hard_min=0.0)


def _formula(v, ctx):
    d, small, large, big = v["bore_diameter"], v["inner_race"], v["outer_race"], v["outside_diameter"]
    if not v["shaft_bore"] < d < small < large < big:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the shaft bore to the outside of the bearing.",
            hint="shaft_bore < bore_diameter < inner_race < outer_race < outside_diameter.",
        )
    e, nu, alpha = v["elastic_modulus"], v["poisson_ratio"], v["expansion"]
    t_in, t_out = v["inner_temperature"] - ROOM, v["outer_temperature"] - ROOM
    t_ball = (t_in + t_out) / 2.0 if v["rolling_temperature"] is None else v["rolling_temperature"] - ROOM
    _, grow, _ = inner_ring(d, small, v["shaft_bore"], e)
    from_inner = grow * v["inner_interference"]
    tight = v["outer_interference"]
    from_outer = cold_outer = 0.0
    warm = None
    if v["housing_diameter"] is None:
        if tight > 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an outer ring with interference needs the outside diameter of the housing.",
                hint="Give housing_diameter, or leave outer_interference at zero for a loose fit.",
            )
    else:
        if v["housing_diameter"] <= big:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the housing is not larger than the bearing.",
                hint="Give the outside diameter of the housing around the bearing.",
            )
        house_alpha = alpha if v["housing_expansion"] is None else v["housing_expansion"]
        t_house = t_out if v["housing_temperature"] is None else v["housing_temperature"] - ROOM
        # interference while warm; a gap at 20 °C is not known, so a loose fit stays loose
        warm = tight + big * (alpha * t_out - house_alpha * t_house) * 1e3 if tight > 0.0 else 0.0
        if tight > 0.0 and warm <= 0.0:
            ctx.warn(
                "outer_ring_loose", "The housing grows more than the outer ring. The ring becomes loose and may creep."
            )
        warm = max(warm, 0.0)
        house_e = v["housing_modulus"] or e
        house_nu = nu if v["housing_poisson"] is None else v["housing_poisson"]
        _, shrink = outer_ring(big, large, v["housing_diameter"], e, nu, house_e, house_nu)
        from_outer, cold_outer = shrink * warm, shrink * tight
    heat = (small * t_in + (large - small) * t_ball - large * t_out) * alpha * 1e3
    start = v["clearance"]
    left = start - from_inner - from_outer - heat
    out = {
        "operating_clearance": left,
        "mounted_clearance": start - from_inner - cold_outer,
        "loss_inner_fit": from_inner,
        "loss_outer_fit": from_outer,
        "loss_heat": heat,
        "clearance_needed": max(start - left + (v["wanted_clearance"] or 0.0), 0.0),
    }
    if warm is not None:
        out["warm_interference"] = warm
    if left < 0.0:
        ctx.warn("preloaded", "No clearance is left; the bearing runs with preload and gets hotter still.")
    elif v["wanted_clearance"] is not None and left < v["wanted_clearance"]:
        ctx.warn("clearance_small", "Less clearance is left than wanted. Take the next larger clearance group.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Operating clearance of a rolling bearing",
        version="1.0.0",
        summary="Radial clearance that is left in a bearing after both rings are fitted and the inner ring runs warmer than the outer ring, and "
        "the clearance the bearing needs before mounting.",
        keywords=(
            "operating clearance",
            "bearing internal clearance",
            "radial play warm bearing",
            "clearance group C3",
            "residual clearance",
            "bearing temperature difference clearance",
            "工作游隙",
            "轴承游隙计算",
            "安装游隙",
            "温差引起游隙减小",
            "C3 游隙选择",
            "径向游隙",
        ),
        inputs=(
            positive("clearance", "Radial clearance before mounting, from the catalogue or a gauge.", "um", "G_r"),
            positive("bore_diameter", "Bore of the bearing.", "mm", "d"),
            positive("inner_race", "Mean diameter of the inner ring at the race side.", "mm", "F"),
            positive("outer_race", "Mean diameter of the outer ring at the race side.", "mm", "E_a"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            _fit("inner_interference", "Interference on the shaft that works, after settling.", "δ_i"),
            _fit("outer_interference", "Interference in the housing that works, after settling.", "δ_e"),
            _temperature("inner_temperature", "Temperature of inner ring and shaft.", "t_i"),
            _temperature("outer_temperature", "Temperature of the outer ring.", "t_e"),
            _temperature(
                "rolling_temperature",
                "Temperature of the balls or rollers. Left out: mean of both rings.",
                "t_w",
                required=False,
            ),
            Param(
                "shaft_bore",
                "Bore of a hollow shaft.",
                unit="mm",
                symbol="d_h",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            optional("housing_diameter", "Outside diameter of the housing around the bearing.", "mm", "D_h"),
            _temperature(
                "housing_temperature", "Temperature of the housing. Left out: as the outer ring.", "t_h", required=False
            ),
            optional(
                "housing_modulus", "Modulus of elasticity of the housing. Left out: as the bearing.", "MPa", "E_h"
            ),
            Param(
                "housing_poisson",
                "Poisson's ratio of the housing. Left out: as the bearing.",
                symbol="ν_h",
                required=False,
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "expansion",
                "Coefficient of thermal expansion of bearing and shaft.",
                unit="1/K",
                symbol="α",
                default=12e-6,
                default_reason="steel",
                hard_min=0.0,
                hard_max=1e-4,
            ),
            optional(
                "housing_expansion",
                "Coefficient of thermal expansion of the housing. Left out: as the bearing.",
                "1/K",
                "α_h",
            ),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the bearing.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "wanted_clearance",
                "Clearance that should be left in operation.",
                unit="um",
                symbol="G_w",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("operating_clearance", "Radial clearance in operation; minus is preload.", "um", "G_op"),
            Output("mounted_clearance", "Radial clearance after mounting at 20 °C.", "um", "G_m"),
            Output("clearance_needed", "Clearance before mounting that leaves the wanted clearance.", "um", "G_req"),
            Output("loss_inner_fit", "Clearance lost by the fit on the shaft.", "um", "Δ G_i"),
            Output("loss_outer_fit", "Clearance lost by the fit in the warm housing.", "um", "Δ G_e"),
            Output("loss_heat", "Clearance lost by the temperatures.", "um", "Δ G_t"),
            Output("warm_interference", "Interference in the housing when warm.", "um", "δ_w"),
        ),
        formulas=(
            "K_i = (F² + d²)/(F² − d²), K_s = (d² + d_h²)/(d² − d_h²), p_i = δ_i·E/[d·(K_i + K_s)]",
            "ΔG_i = 2·p_i·d²·F/[(F² − d²)·E]",
            "δ_w = δ_e + D·[α·(t_e − 20) − α_h·(t_h − 20)]",
            "K_e = (D² + E_a²)/(D² − E_a²), K_h = (D_h² + D²)/(D_h² − D²)",
            "p_e = δ_w/{D·[(K_h + ν_h)/E_h + (K_e − ν)/E]}, ΔG_e = 2·p_e·D²·E_a/[(D² − E_a²)·E]",
            "ΔG_t = α·[F·(t_i − 20) + (E_a − F)·(t_w − 20) − E_a·(t_e − 20)]",
            "G_op = G_r − ΔG_i − ΔG_e − ΔG_t, G_req = G_r − G_op + G_w",
        ),
        assumptions=(
            "The rings are plain cylinders of the mean race diameters.",
            "The inner ring and the shaft have the same temperature and the same material.",
        ),
        limitations=(
            "Tolerances of shaft, housing and clearance add up: calculate the smallest and the largest case.",
            "The spring of the bearing under load gives a little clearance back and is left out.",
            "The clearance groups of ISO 5753-1 are not included.",
        ),
        sources=(LAME, HEAT),
        related=("mechanical/M-3212", "mechanical/M-3011", "mechanical/M-3201"),
        formula=_formula,
    )
)

"""mechanical/J-6411 — instantaneous and final deflection of a timber beam (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DEPTH, EC5_SCOPE, MATERIAL, SERVICE_CLASS, WIDTH, board, en1995, missing

CALC_ID = "mechanical/J-6411"


_LIMITS = {"simple": (300.0, 250.0, 150.0), "cantilever": (150.0, 125.0, 75.0)}  # Table 7.2, the mild ends


def _formula(v, ctx):
    span, area = 1000.0 * v["span"], v["width"] * v["depth"]
    if v["permanent_load"] + v["variable_load"] == 0.0:
        raise missing(CALC_ID, "both loads are zero.", "Give permanent_load, variable_load or both.")
    bending, shear = (5.0 / 384.0, 1.0 / 8.0) if v["beam"] == "simple" else (1.0 / 8.0, 1.0 / 2.0)
    unit = bending * span**4 / (v["mean_modulus"] * area * v["depth"] ** 2 / 12.0)
    if v["shear_modulus"] is not None:
        unit += shear * 1.2 * span**2 / (v["shear_modulus"] * area)
    permanent, variable = unit * v["permanent_load"], unit * v["variable_load"]
    creep = board(CALC_ID, v["material"], v["service_class"])[1]
    now = permanent + variable
    final = permanent * (1.0 + creep) + variable * (1.0 + v["quasi_permanent"] * creep)
    net = final - v["precamber"]
    given = (v["limit_instantaneous"], v["limit_net"], v["limit_final"])
    limits = [own or usual for own, usual in zip(given, _LIMITS[v["beam"]], strict=True)]
    use = max(w * n / span for w, n in zip((now, net, final), limits, strict=True))
    if v["shear_modulus"] is None:
        ctx.warn(
            "no_shear_deflection",
            "Without shear_modulus the deflection is that of bending alone. Shear adds a few percent, more for short and deep beams.",
        )
    if use > 1.0 + 1e-9:
        ctx.warn("too_soft", "A deflection is above its limit.")
    return {
        "utilization": use,
        "instantaneous": now,
        "final": final,
        "net_final": net,
        "from_permanent": permanent,
        "from_variable": variable,
        "creep_factor": creep,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Instantaneous and final deflection of a timber beam (Eurocode 5)",
        version="1.0.1",
        summary="Deflection of a timber beam or cantilever under uniform load at once and after creep, with shear deflection and precamber, against the limits.",
        keywords=(
            "deflection",
            "creep",
            "final deflection",
            "precamber",
            "joist",
            "kdef",
            "挠度",
            "最终挠度",
            "徐变",
            "起拱",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param(
                "beam",
                "simple: on two supports. cantilever.",
                kind="choice",
                choices=("simple", "cantilever"),
                required=False,
                default="simple",
                default_reason="a beam on two supports",
            ),
            Param(
                "span",
                "Span, or length of the cantilever.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WIDTH,
            DEPTH,
            Param("permanent_load", "Characteristic permanent line load.", unit="kN/m", symbol="g", hard_min=0.0),
            Param("variable_load", "Characteristic variable line load.", unit="kN/m", symbol="q", hard_min=0.0),
            Param(
                "quasi_permanent",
                "Factor ψ_2 for the lasting part of the variable load: 0.3 for floors of homes and offices in EN 1990.",
                symbol="ψ_2",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "mean_modulus",
                "Mean modulus of elasticity.",
                unit="MPa",
                symbol="E_mean",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_modulus",
                "Mean shear modulus. Without it shear deflection is left out.",
                unit="MPa",
                symbol="G_mean",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MATERIAL,
            SERVICE_CLASS,
            Param(
                "precamber",
                "Precamber of the beam.",
                unit="mm",
                symbol="w_c",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "limit_instantaneous",
                "Limit of the instantaneous deflection as span over this number.",
                symbol="n_inst",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_net",
                "Limit of the net final deflection as span over this number.",
                symbol="n_net",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_final",
                "Limit of the final deflection as span over this number.",
                symbol="n_fin",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of a deflection to its limit.", "1", "U"),
            Output("instantaneous", "Instantaneous deflection.", "mm", "w_inst"),
            Output("final", "Final deflection after creep.", "mm", "w_fin"),
            Output("net_final", "Final deflection below the straight line.", "mm", "w_net,fin"),
            Output("from_permanent", "Instantaneous part from the permanent load.", "mm", "w_g"),
            Output("from_variable", "Instantaneous part from the variable load.", "mm", "w_q"),
            Output("creep_factor", "Creep factor.", "1", "k_def"),
        ),
        formulas=(
            "simple: w = 5·p·l⁴/(384·E·I) + 1.2·p·l²/(8·G·A)",
            "cantilever: w = p·l⁴/(8·E·I) + 1.2·p·l²/(2·G·A)",
            "w_inst = w_g + w_q",
            "w_fin = w_g·(1 + k_def) + w_q·(1 + ψ_2·k_def), w_net,fin = w_fin - w_c",
            "limits l/300, l/250, l/150 (cantilever l/150, l/125, l/75) unless given",
        ),
        assumptions=(
            "The load is uniform and all parts of the beam creep alike.",
            "There is one variable load, the leading one.",
        ),
        limitations=(
            EC5_SCOPE,
            "The code gives ranges for the limits: l/300 to l/500, l/250 to l/350 and l/150 to l/300. The mildest ones are used unless you give others; many annexes and clients ask for more.",
            "Slip in joints and the vibration of floors are not included.",
        ),
        sources=(en1995("2.2.3, 7.2, Tables 3.2 and 7.2", "Equations 2.2 to 2.4 and 7.2, creep factors and limits."),),
        related=(
            "mechanical/J-5103",
            "mechanical/J-6403",
            "mechanical/J-6404",
        ),
        formula=_formula,
    )
)

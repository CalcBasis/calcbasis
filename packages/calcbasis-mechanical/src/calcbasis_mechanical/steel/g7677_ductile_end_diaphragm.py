"""mechanical/G-7677 — ductile end diaphragm of a steel girder bridge, after FHWA-HRT-06-032, 8.2.1.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7677"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    stiff, base, ductility = v["diaphragm_stiffness"], v["substructure_stiffness"], v["ductility"]
    ratio = stiff / base
    factor = (ductility + ratio) / (1.0 + ratio)
    force = v["elastic_force"] / factor
    drift = ductility * force / stiff
    limit = 0.02 * v["girder_height"]
    out = {
        "response_factor": factor,
        "design_force": force,
        "diaphragm_drift": drift,
        "drift_limit": limit,
        "drift_use": drift / limit,
        "total_displacement": drift + force / base,
        "stiffness_ratio": ratio,
    }
    if drift > limit:
        ctx.warn(
            "drift_exceeded",
            "The diaphragm drifts by more than 2 % of the girder height. Stiffen it or lower its ductility.",
        )
    if factor < 1.5:
        ctx.warn("soft_substructure", "The substructure is so soft that a ductile diaphragm hardly lowers the force.")
    wide, thick, fy = v["flange_width"], v["flange_thickness"], v["yield_strength"]
    given = [x is not None for x in (wide, thick, fy)]
    if any(given):
        if not all(given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bracing needs the flange width, flange thickness and yield strength together. No result is returned.",
                hint="Give all three, or none.",
            )
        out |= {"brace_force": 0.06 * wide * thick * fy / 1000.0, "greatest_unbraced_length": 200.0 * wide / sqrt(fy)}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ductile end diaphragm of a steel girder bridge: response factor and drift",
        version="1.0.0",
        summary="Force reduction, design force and drift of an end diaphragm that yields before the piers and bearings, with the bracing of its beam.",
        keywords=(
            "ductile end diaphragm response modification factor",
            "seismic retrofit steel girder bridge diaphragm",
            "eccentrically braced end diaphragm TADAS shear panel",
            "end diaphragm drift limit 2 percent girder height",
            "延性端横隔 钢梁桥 抗震",
            "端横撑 耗能 折减系数",
            "钢板梁桥 端横联 减震 位移",
        ),
        inputs=(
            Param("elastic_force", "Elastic transverse force at this support.", unit="kN", symbol="F_e", **_POS),
            Param(
                "diaphragm_stiffness",
                "Transverse stiffness of the ductile diaphragms at this support, with the girders.",
                unit="kN/mm",
                symbol="K_d",
                **_POS,
            ),
            Param(
                "substructure_stiffness",
                "Transverse stiffness of the substructure.",
                unit="kN/mm",
                symbol="K_s",
                **_POS,
            ),
            Param(
                "ductility",
                "Ductility of the diaphragm.",
                unit="1",
                symbol="μ",
                default=4.0,
                default_reason="Largest value of the manual.",
                hard_min=1.0,
                hard_max=4.0,
            ),
            Param("girder_height", "Height of the girders.", unit="mm", symbol="h_g", **_POS),
            Param(
                "flange_width", "Flange width of the diaphragm beam.", unit="mm", symbol="b_f", required=False, **_POS
            ),
            Param(
                "flange_thickness",
                "Flange thickness of the diaphragm beam.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength of the diaphragm beam.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("response_factor", "Response modification factor.", "1", "R"),
            Output("design_force", "Force at which the diaphragm yields.", "kN", "F_d"),
            Output("diaphragm_drift", "Largest drift of the diaphragm.", "mm", "Δ"),
            Output("drift_limit", "Drift limit, 2 % of the girder height.", "mm", "Δ_lim"),
            Output("drift_use", "Drift over its limit. At most 1.", "1", "η"),
            Output("total_displacement", "Displacement of the deck.", "mm", "Δ_t"),
            Output("brace_force", "Force for the lateral supports of the beam and their connections.", "kN", "F_b"),
            Output("greatest_unbraced_length", "Greatest unsupported length of the beam.", "mm", "L_b"),
            Output("stiffness_ratio", "Diaphragm over substructure stiffness.", "1", "k", intermediate=True),
        ),
        formulas=(
            "k = K_d/K_s",
            "R = (μ + k)/(1 + k), μ ≤ 4",
            "F_d = F_e/R",
            "Δ = μ·F_d/K_d ≤ 0.02·h_g",
            "Δ_t = Δ + F_d/K_s",
            "F_b = 0.06·b_f·t_f·f_y",
            "L_b = 200·b_f/√f_y (f_y in MPa)",
        ),
        assumptions=(
            "The deck moves as far as it would in the elastic case.",
            "The deck is stiff and carries the force to the end diaphragms. The substructure stays elastic.",
        ),
        limitations=(
            "Forces from the mass of the pier cap are not lowered by the diaphragm and must be added for the substructure.",
            "Bearings, connections and the girder webs must be designed for the overstrength of the diaphragm.",
            "The link, shear panel or triangular plates themselves are not designed here.",
            "The manual dates from 2006 and serves the retrofit of existing highway bridges. Check the rules that your project uses.",
        ),
        sources=(
            fhwa(
                "seismic_retrofit",
                "8.2.1.3",
                "Equation 8-1, the drift limit and the bracing rules. The drift follows from the two springs in series that Equation 8-1 stands for.",
            ),
        ),
        related=(
            "mechanical/G-7675",
            "mechanical/G-7671",
            "mechanical/G-7668",
        ),
        formula=_formula,
    )
)

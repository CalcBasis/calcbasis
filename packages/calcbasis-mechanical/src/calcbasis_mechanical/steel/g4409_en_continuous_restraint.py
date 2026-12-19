"""mechanical/G-4409 — sheeting as continuous lateral and torsional restraint, EN 1993-1-1 annex BB.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4409"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# Table BB.1: K_θ without / with translational restraint
K_THETA = {"1": (4.0, 0.0), "2a": (3.5, 0.12), "2b": (3.5, 0.23), "3": (2.8, 0.0), "4": (1.6, 1.0), "5": (1.0, 0.7)}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="Annex BB.2.1 (BB.2), BB.2.2 (BB.3), (BB.4), table BB.1, with AC2",
    note="A beam connected to trapezoidal sheeting is laterally restrained in the plane of the sheeting if "
    "S ≥ (EI_wπ²/L² + GI_T + EI_zπ²/L²·0.25h²)·70/h²; with fixing at every second rib S is replaced by 0.20S. It is "
    "sufficiently restrained against torsion if C_θ,k > M_pl,k²/(EI_z)·K_θ·K_υ, K_υ = 0.35 (elastic analysis) or 1.00 "
    "(plastic), K_θ from table BB.1 (cases 1, 2a, 2b, 3, 4, 5: 4.0, 3.5, 3.5, 2.8, 1.6, 1.0 without and 0, 0.12, 0.23, "
    "0, 1.0, 0.7 with translational restraint); 1/C_θ,k = 1/C_θR,k + 1/C_θC,k + 1/C_θD,k. G = 81000 MPa (3.2.6). "
    "Method cited; text not reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy with the "
    "corrigenda) on 2026-12-19.",
)


def _formula(v, ctx):
    e, g = v["elastic_modulus"], v["shear_modulus"]
    span = v["length"] * 1000.0
    h = v["depth"]
    out: dict[str, float] = {}
    lateral_inputs = (v["warping_constant"], v["torsion_constant"])
    if all(x is not None for x in lateral_inputs):
        term = (
            e * v["warping_constant"] * math.pi**2 / span**2
            + g * v["torsion_constant"]
            + e * v["inertia_z"] * math.pi**2 / span**2 * 0.25 * h * h
        )
        required = term * 70.0 / (h * h) / 1000.0
        out["required_shear_stiffness"] = required
        if v["shear_stiffness"] is not None:
            eff = v["shear_stiffness"] * (0.2 if v["fixing"] == "every_second_rib" else 1.0)
            out["effective_shear_stiffness"] = eff
            out["shear_ratio"] = required / eff
            if eff < required:
                ctx.warn(
                    "not_laterally_restrained",
                    "S is below the value of (BB.2): the sheeting does not restrain the beam laterally.",
                )
    elif any(x is not None for x in lateral_inputs):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: (BB.2) needs warping_constant and torsion_constant together. No result is returned.",
            hint="Take I_w and I_T from the section table.",
        )
    if v["plastic_moment"] is not None:
        case = v["moment_case"]
        if case not in K_THETA:
            raise CalcError(
                "invalid_value", "moment_case is not recognised.", hint="Use 1, 2a, 2b, 3, 4 or 5 of table BB.1."
            )
        k_theta = K_THETA[case][1 if v["translational_restraint"] == "yes" else 0]
        k_v = 0.35 if v["analysis"] == "elastic" else 1.0
        mpl = v["plastic_moment"] * 1e6  # N·mm
        need = mpl * mpl / (e * v["inertia_z"]) * k_theta * k_v / 1000.0  # kN·m/m per rad
        out["required_rotational_stiffness"] = need
        out["k_theta"] = k_theta
        parts = [
            v[k] for k in ("stiffness_continuum", "stiffness_connection", "stiffness_distortion") if v[k] is not None
        ]
        if parts:
            total = 1.0 / sum(1.0 / p for p in parts)
            out["rotational_stiffness"] = total
            if need > 0.0:
                out["rotational_ratio"] = need / total
            if total <= need:
                ctx.warn("not_torsionally_restrained", "C_θ,k does not exceed the value of (BB.3).")
    elif v["stiffness_continuum"] is not None or v["stiffness_connection"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the rotational stiffness check needs plastic_moment. No result is returned.",
            hint="M_pl,k is the characteristic plastic moment W_pl·f_y.",
        )
    if not out:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give I_w and I_T for (BB.2), or M_pl,k for (BB.3). No result is returned.",
            hint="Either check or both can be run.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sheeting as continuous lateral and torsional restraint of beams (EN 1993-1-1 annex BB.2)",
        version="1.0.0",
        summary=(
            "Whether trapezoidal sheeting fixed to a beam restrains it continuously: the shear stiffness S needed "
            "for lateral restraint (BB.2) and the rotational stiffness C_θ,k needed for torsional restraint (BB.3), "
            "with K_θ from table BB.1 and C_θ,k combined from the continuum, connection and distortion parts (BB.4)."
        ),
        keywords=(
            "EN 1993-1-1 annex BB.2",
            "trapezoidal sheeting shear stiffness",
            "continuous lateral restraint",
            "rotational stiffness C_theta",
            "K_theta table BB.1",
            "欧标",
            "压型钢板",
            "连续侧向约束",
            "蒙皮剪切刚度",
            "转动刚度",
        ),
        inputs=(
            Param("length", "Beam length L.", unit="m", symbol="L", **_POS),
            Param("depth", "Beam depth h.", unit="mm", symbol="h", **_POS),
            Param("inertia_z", "Minor-axis second moment of area I_z.", unit="mm**4", symbol="I_z", **_POS),
            Param(
                "warping_constant",
                "Warping constant I_w, for (BB.2).",
                unit="mm**6",
                symbol="I_w",
                required=False,
                **_POS,
            ),
            Param(
                "torsion_constant",
                "Torsion constant I_T, for (BB.2).",
                unit="mm**4",
                symbol="I_T",
                required=False,
                **_POS,
            ),
            Param(
                "shear_stiffness",
                "Shear stiffness S of the sheeting per unit beam length (EN 1993-1-3), fixed at every rib. Optional.",
                unit="kN",
                symbol="S",
                required=False,
                **_POS,
            ),
            Param(
                "fixing",
                "every_rib or every_second_rib (S × 0.20).",
                kind="choice",
                choices=("every_rib", "every_second_rib"),
                default="every_rib",
                default_reason="sheeting fixed at the bottom of each rib, as (BB.2) assumes",
            ),
            Param(
                "plastic_moment",
                "Characteristic plastic moment M_pl,k, for (BB.3).",
                unit="kN*m",
                symbol="M_pl,k",
                required=False,
                **_POS,
            ),
            Param(
                "moment_case",
                "Moment distribution case of table BB.1: 1, 2a, 2b, 3, 4 or 5.",
                kind="choice",
                choices=tuple(K_THETA),
                default="1",
                default_reason="case 1, sagging moment with K_θ = 4.0, the largest value",
            ),
            Param(
                "translational_restraint",
                "yes if the beam is also restrained against translation.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no translational restraint, the larger K_θ",
            ),
            Param(
                "analysis",
                "elastic (K_υ = 0.35) or plastic (K_υ = 1.00).",
                kind="choice",
                choices=("elastic", "plastic"),
                default="plastic",
                default_reason="K_υ = 1.00, the larger value",
            ),
            Param(
                "stiffness_continuum",
                "C_θR,k of the stabilizing continuum.",
                unit="kN*m/m",
                symbol="C_θR,k",
                required=False,
                **_POS,
            ),
            Param(
                "stiffness_connection",
                "C_θC,k of the connection.",
                unit="kN*m/m",
                symbol="C_θC,k",
                required=False,
                **_POS,
            ),
            Param(
                "stiffness_distortion",
                "C_θD,k from distortion of the beam section; leave out for usual rolled profiles (infinite).",
                unit="kN*m/m",
                symbol="C_θD,k",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="E = 210000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "G.",
                unit="MPa",
                symbol="G",
                default=81000.0,
                default_reason="G ≈ 81000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
        ),
        outputs=(
            Output("required_shear_stiffness", "S needed by (BB.2).", "kN", "S_req"),
            Output("effective_shear_stiffness", "S, or 0.20S with fixing at every second rib.", "kN"),
            Output("shear_ratio", "S_req/S.", "1"),
            Output(
                "required_rotational_stiffness", "M_pl,k²/(EI_z)·K_θ·K_υ of (BB.3), per radian.", "kN*m/m", "C_θ,req"
            ),
            Output("rotational_stiffness", "C_θ,k from (BB.4), per radian.", "kN*m/m", "C_θ,k"),
            Output("rotational_ratio", "C_θ,req/C_θ,k.", "1"),
            Output("k_theta", "K_θ from table BB.1.", "1", "K_θ", intermediate=True),
        ),
        formulas=(
            "S ≥ (EI_wπ²/L² + GI_T + EI_zπ²/L²·0.25h²)·70/h²;   every second rib: 0.20S",
            "C_θ,k > M_pl,k²/(EI_z)·K_θ·K_υ,   K_υ = 0.35 (elastic), 1.00 (plastic)",
            "1/C_θ,k = 1/C_θR,k + 1/C_θC,k + 1/C_θD,k",
        ),
        assumptions=(
            "Rotational stiffnesses are per metre of beam and per radian.",
            "S and the stiffness parts come from EN 1993-1-3 or tests; they are inputs here.",
        ),
        limitations=(
            "The sheeting's own S and C_θR,k are not derived (EN 1993-1-3 10.1).",
            "Clauses marked B (buildings).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4402", "mechanical/G-3307", "mechanical/G-4506"),
        formula=_formula,
    )
)

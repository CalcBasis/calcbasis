"""mechanical/L-8307 — elastic response spectra of ASCE 7-02, EN 1998-1 and GB 50011 at one period."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition
from ._en_seismic import GRAVITY, SPECTRUM, elastic_spectrum, en1998_1
from ._gb_seismic_sources import gb50011, gb55002
from .l6005_asce7_02_design_spectrum import spectrum
from .l8003_gb_seismic_alpha_max import ACCELERATIONS, LEVELS, alpha_max
from .l8005_gb_seismic_coefficient_curve import seismic_coefficient

CALC_ID = "mechanical/L-8307"


def _compare(out, names, what):
    given = [out[n] for n in names if n in out]
    if len(given) < 2:
        raise CalcError("missing_input", f"{CALC_ID}: give the {what} for at least two of the three codes.", hint="A comparison needs two results.")  # fmt: skip
    if min(given) > 0.0:
        out["spread"] = max(given) / min(given)


def _need(v, code, name):
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {code} needs {name}.", hint="Give all inputs of a code, or none of them.")  # fmt: skip


def _formula(v, ctx):
    t = v["period"]
    out = {}
    if v["asce_sds"] is not None:
        _need(v, "ASCE 7-02", "asce_sd1")
        out["asce_acceleration"] = spectrum(t, v["asce_sds"], v["asce_sd1"])
        out["asce_corner"] = v["asce_sd1"] / v["asce_sds"]
        warn_edition(ctx)
    if v["en_ground_acceleration"] is not None:
        _need(v, "EN 1998-1", "en_ground_type")
        shape = SPECTRUM[v["en_spectrum_type"]][v["en_ground_type"]]
        zero = v["en_ground_acceleration"] * shape.soil / GRAVITY
        out["en_acceleration"] = elastic_spectrum(t, zero, 2.5 * zero, shape)
        out["en_equivalent_sds"] = 2.5 * zero
        out["en_equivalent_sd1"] = 2.5 * zero * shape.t_c
        out["en_corner"] = shape.t_c
    if v["gb_design_acceleration"] is not None:
        _need(v, "GB 50011", "gb_characteristic_period")
        top, tg = alpha_max(v["gb_design_acceleration"], v["gb_level"]), v["gb_characteristic_period"]
        if t > 6.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: the curve of GB 50011 ends at 6 s.", hint="Compare at a shorter period.")  # fmt: skip
        out["gb_acceleration"] = seismic_coefficient(t, tg, top)[0]
        out["gb_equivalent_sds"] = top
        out["gb_equivalent_sd1"] = seismic_coefficient(1.0, tg, top)[0]
        out["gb_corner"] = tg
        if v["gb_level"] != "fortification":
            ctx.warn(
                "gb_level",
                "ASCE 7 and EN 1998-1 give the design earthquake; the like level of GB 50011 is fortification.",
            )
    _compare(out, ("asce_acceleration", "en_acceleration", "gb_acceleration"), "spectrum")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Response spectra compared: ASCE 7-02, EN 1998-1 and GB 50011",
        version="1.0.0",
        summary="Elastic spectral acceleration at one period with 5 % damping to ASCE 7-02, EN 1998-1 and GB 50011 side by side, with the ASCE-like parameters S_DS and S_D1 that match the European and Chinese spectra.",
        keywords=(
            "compare seismic codes",
            "ASCE vs Eurocode 8 spectrum",
            "GB 50011 vs ASCE 7 spectrum",
            "equivalent SDS from alpha max",
            "response spectrum comparison",
            "三部规范反应谱对比",
            "中美欧反应谱比较",
            "地震参数对应",
        ),
        inputs=(
            Param(
                "period", "Period at which the spectra are compared.", unit="s", symbol="T", hard_min=0.0, hard_max=10.0
            ),
            Param(
                "asce_sds",
                "Design spectral acceleration at short periods of ASCE 7-02, as a multiple of g.",
                symbol="S_DS",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "asce_sd1",
                "Design spectral acceleration at 1 s of ASCE 7-02, as a multiple of g.",
                symbol="S_D1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "en_ground_acceleration",
                "Design ground acceleration on type A ground of EN 1998-1.",
                unit="m/s^2",
                symbol="a_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param(
                "en_ground_type",
                "Ground type of EN 1998-1.",
                kind="choice",
                choices=("A", "B", "C", "D", "E"),
                required=False,
            ),
            Param(
                "en_spectrum_type",
                "Spectrum type of EN 1998-1; type_2 where the surface-wave magnitude is not above 5.5.",
                kind="choice",
                choices=("type_1", "type_2"),
                default="type_1",
                default_reason="Regions with larger earthquakes.",
            ),
            Param(
                "gb_design_acceleration",
                "Design basic seismic acceleration of the site in China.",
                kind="choice",
                choices=ACCELERATIONS,
                required=False,
            ),
            Param(
                "gb_characteristic_period",
                "Characteristic period of the site (mechanical/L-8004).",
                unit="s",
                symbol="T_g",
                required=False,
                hard_min=0.2,
                hard_max=1.0,
            ),
            Param(
                "gb_level",
                "Earthquake level of the Chinese spectrum.",
                kind="choice",
                choices=LEVELS,
                default="fortification",
                default_reason="Closest to the design earthquake of the other two codes.",
            ),
        ),
        outputs=(
            Output("asce_acceleration", "Spectral acceleration to ASCE 7-02, as a multiple of g.", "1", "S_US"),
            Output("en_acceleration", "Elastic spectral acceleration to EN 1998-1, as a multiple of g.", "1", "S_EN"),
            Output("gb_acceleration", "Spectral acceleration to GB 50011, as a multiple of g.", "1", "S_GB"),
            Output("spread", "Largest spectral acceleration over the smallest.", "1", "r"),
            Output("en_equivalent_sds", "S_DS that gives the plateau of EN 1998-1.", "1", "S_DS,EN"),
            Output("en_equivalent_sd1", "S_D1 that gives the falling branch of EN 1998-1.", "1", "S_D1,EN"),
            Output("gb_equivalent_sds", "S_DS that gives the plateau of GB 50011.", "1", "S_DS,GB"),
            Output("gb_equivalent_sd1", "Ordinate of the GB 50011 spectrum at 1 s.", "1", "S_D1,GB"),
            Output("asce_corner", "End of the plateau, ASCE 7-02.", "s", "T_S"),
            Output("en_corner", "End of the plateau, EN 1998-1.", "s", "T_C"),
            Output("gb_corner", "End of the plateau, GB 50011.", "s", "T_g"),
        ),
        formulas=(
            "S_US = S_DS (0.4 + 0.6 T/T_0), S_DS, or S_D1/T; T_S = S_D1/S_DS, T_0 = 0.2 T_S",
            "S_EN from a_g S/g at T = 0 to 2.5 a_g S/g, then × T_C/T and × T_C T_D/T²",
            "S_GB = α(T): 0.45 α_max at T = 0, α_max, (T_g/T)^0.9 α_max, then a straight line",
            "S_DS,EN = 2.5 a_g S/g, S_D1,EN = T_C S_DS,EN; S_DS,GB = α_max, S_D1,GB = α(1 s)",
        ),
        assumptions=(
            "Damping ratio 5 % and the recommended spectra of EN 1998-1.",
            "No importance factor, behaviour factor or response modification factor; the spectra are elastic.",
        ),
        limitations=(
            "The return periods differ: ASCE 7-02 takes two thirds of the maximum considered earthquake, EN 1998-1 recommends 475 years.",
            "The design forces also depend on R, q and, in China, on the use of the frequent earthquake for strength.",
            "Site classes of the codes do not match one to one.",
            "ASCE 7-02 has no long-period branch; later editions add one.",
        ),
        sources=(
            asce7_02("9.4.1.2.6, Figure 9.4.1.2.6", "Design response spectrum."),
            en1998_1("3.2.2.2, Tables 3.2 and 3.3", "Elastic response spectrum of both types."),
            gb50011("5.1.5, Figure 5.1.5", "Seismic influence coefficient curve."),
            gb55002("4.2.2, Table 4.2.2-1", "Greatest coefficient for the three earthquake levels."),
        ),
        related=(
            "mechanical/L-6005",
            "mechanical/L-7003",
            "mechanical/L-8003",
            "mechanical/L-8005",
        ),
        formula=_formula,
    )
)

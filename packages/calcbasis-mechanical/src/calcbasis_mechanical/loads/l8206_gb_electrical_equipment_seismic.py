"""mechanical/L-8206 — seismic shear and moment of electrical equipment, GB 50260-2013 5.0 and 6.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb50191 import ALPHA_MAX
from .l8005_gb_seismic_coefficient_curve import damping_factors

CALC_ID = "mechanical/L-8206"

AMPLIFICATION = {"none": 1.0, "low_support": 1.2, "floor_2_or_3": 2.0, "on_transformer": 2.0}
SOURCE = Source(
    title="GB 50260-2013, Code for seismic design of electrical installations",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.0.5, 5.0.6, 6.2.1, 6.2.2, 6.2.6, 6.3.7",
    note="Response curve from 0.40 αmax at T = 0, site factor, static method M = a0 Geq (H0 − h)/g and V = a0 Geq/g above 33 Hz, "
    "and amplification 1.2 on low supports, 2.0 on the second and third floor and on transformers. "
    "Read from the text and formula images of a public full-text copy (yuanlin8.com).",
)


def coefficient(period, tg, amax, zeta):
    """Seismic influence coefficient of Eq. 5.0.5-1 for site class II."""
    gamma, eta1, eta2, _, _ = damping_factors(zeta)
    if period < 0.1:
        return amax * (0.40 + (eta2 - 0.40) * period / 0.1)
    if period < tg:
        return eta2 * amax
    if period < 5.0 * tg:
        return (tg / period) ** gamma * eta2 * amax
    return (eta2 * 0.2**gamma - eta1 * (period - 5.0 * tg)) * amax


def _formula(v, ctx):
    beta = v["amplification"] if v["amplification"] is not None else AMPLIFICATION[v["mounting"]]
    if beta < AMPLIFICATION[v["mounting"]]:
        ctx.warn("low_amplification", f"The code gives {AMPLIFICATION[v['mounting']]:g} for this mounting (6.2.6).")
    if v["section_height"] >= v["mass_height"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the section must lie below the centre of gravity.", hint="section_height and mass_height are both measured from the base.")  # fmt: skip
    if v["frequency"] > 33.0:
        if v["design_acceleration"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: the static method above 33 Hz needs design_acceleration.", hint="Design acceleration as a multiple of g, for example 0.2.")  # fmt: skip
        alpha = v["design_acceleration"]
        ctx.warn("static_method", "The equipment is rigid (above 33 Hz); the static method of 6.2.2 is used.")
    else:
        if v["alpha_max"] is None or v["characteristic_period"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: up to 33 Hz alpha_max and characteristic_period are needed.", hint="Take them from mechanical/L-8003 and mechanical/L-8004.")  # fmt: skip
        period = 1.0 / v["frequency"]
        if period > 6.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: the response curve ends at 6 s.", hint="Longer periods need a special study (5.0.3).")  # fmt: skip
        alpha = v["site_factor"] * coefficient(period, v["characteristic_period"], v["alpha_max"], v["damping_ratio"])
        if v["damping_ratio"] > 0.02:
            ctx.warn(
                "damping_ratio", "For porcelain equipment without tests the damping ratio is at most 0.02 (6.3.7)."
            )
    shear = beta * alpha * v["weight"]
    return {
        "shear": shear,
        "moment": shear * (v["mass_height"] - v["section_height"]),
        "seismic_coefficient": alpha,
        "amplification_used": beta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear and moment of electrical equipment (GB 50260)",
        version="1.0.0",
        summary="Seismic shear and bending moment at the base or any section of switchgear, bushings, insulators and other electrical equipment to GB 50260-2013, by the static method or as a single mass on the response curve, with the amplification of the support.",
        keywords=(
            "GB 50260",
            "electrical equipment seismic",
            "switchgear earthquake load",
            "bushing",
            "post insulator",
            "static seismic coefficient",
            "amplification of the support frame",
            "电气设施抗震",
            "电力设施抗震",
            "瓷套管根部弯矩",
            "支架动力放大系数",
            "静力法",
        ),
        inputs=(
            Param(
                "weight",
                "Equivalent gravity load of the equipment with terminals, fittings and conductors.",
                unit="kN",
                symbol="G_eq",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_height",
                "Height of the centre of gravity above the base.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "frequency",
                "Lowest natural frequency of the equipment; above 33 Hz it counts as rigid.",
                unit="Hz",
                symbol="f_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param(
                "design_acceleration",
                "Design ground acceleration as a multiple of g, for rigid equipment.",
                symbol="a_0/g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "alpha_max",
                ALPHA_MAX.description,
                symbol="α_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "characteristic_period",
                "Characteristic period of the site (mechanical/L-8004).",
                unit="s",
                symbol="T_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "damping_ratio",
                "Damping ratio of the equipment.",
                symbol="ζ_d",
                default=0.02,
                default_reason="Upper value for porcelain equipment without tests (6.3.7).",
                hard_min=0.005,
                hard_max=0.3,
            ),
            Param(
                "site_factor",
                "Factor of the response curve for the site class, from Table 5.0.5 of the code.",
                symbol="η_3",
                default=1.0,
                default_reason="Site class II.",
                hard_min=0.5,
                hard_max=1.5,
            ),
            Param(
                "mounting",
                "Where the equipment stands: with its support modelled, on a low support or at ground level without a model of the support, on the second or third floor, or on a transformer or reactor.",
                kind="choice",
                choices=("none", "low_support", "floor_2_or_3", "on_transformer"),
                default="low_support",
                default_reason="Support not known in detail.",
            ),
            Param(
                "amplification",
                "Amplification of the support if known from analysis; it replaces the value of the code.",
                symbol="β_s",
                required=False,
                hard_min=1.0,
                hard_max=10.0,
            ),
            Param(
                "section_height",
                "Height of the section above the base.",
                unit="m",
                symbol="h",
                default=0.0,
                default_reason="Section at the base.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shear", "Seismic shear at the section.", "kN", "V"),
            Output("moment", "Seismic bending moment at the section.", "kN*m", "M"),
            Output("seismic_coefficient", "Force per weight before the amplification.", "1", "α"),
            Output("amplification_used", "Amplification of the support used.", "1", "β"),
        ),
        formulas=(
            "f_1 > 33 Hz: α = a_0 / g",
            "f_1 ≤ 33 Hz: α = η_3 α(T), T = 1 / f_1, curve from 0.40 α_max at T = 0",
            "V = β α G_eq, M = V (H_0 − h)",
            "β = 1.2 (low support), 2.0 (second or third floor, on a transformer or reactor)",
        ),
        assumptions=(
            "Up to 33 Hz the equipment is close to a single mass; the whole weight is used.",
            "The shear is that of the whole equipment, so a section above the base gets a shear on the safe side.",
        ),
        limitations=(
            "Add the effects of internal pressure, terminal pull and a quarter of the design wind (6.2.7).",
            "Tall flexible equipment such as breakers and arresters needs a response spectrum or time history analysis.",
            "Floors above the third need a study of the building.",
            "The tables of the code for αmax, Tg and the site factor are not included.",
        ),
        sources=(SOURCE,),
        related=(
            "mechanical/L-8003",
            "mechanical/L-8004",
            "mechanical/L-8201",
        ),
        formula=_formula,
    )
)

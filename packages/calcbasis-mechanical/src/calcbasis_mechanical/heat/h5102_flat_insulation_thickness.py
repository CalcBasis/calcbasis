"""mechanical/H-5102 — insulation thickness of flat walls and ducts."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import coefficient, positive, scope_error, temperature
from ._insulation import AMBIENT, CONDUCTIVITY, COVER, SURFACE

CALC_ID = "mechanical/H-5102"


def _missing(text, hint):
    return CalcError("missing_input", f"{CALC_ID}: {text}", hint=hint)


def _formula(v, ctx):
    warm, air, k = v["wall_temperature"], v["ambient_temperature"], v["conductivity"]
    drop = warm - air
    if drop == 0.0:
        raise scope_error(CALC_ID, "wall and air have the same temperature.", "Check the temperatures.")
    h, films = v["coefficient"], 1.0 / v["coefficient"]
    inner = 1.0 / v["inner_coefficient"] if v["inner_coefficient"] is not None else 0.0
    films += inner
    out, needed = {}, []
    if v["heat_flux_limit"] is not None:
        out["thickness_flux"] = max(k * (abs(drop) / v["heat_flux_limit"] - films), 0.0) * 1000.0
        needed.append(out["thickness_flux"])
    limit = v["surface_temperature_limit"]
    if limit is not None:
        if not 0.0 < (limit - air) / drop < 1.0:
            raise scope_error(
                CALC_ID, "the limit of the surface does not lie between air and wall.", "Check the temperatures."
            )
        out["thickness_surface"] = max(k * (drop / (h * (limit - air)) - films), 0.0) * 1000.0
        needed.append(out["thickness_surface"])
    if needed:
        out["thickness"] = max(needed)
    elif v["chosen_thickness"] is None:
        raise _missing("nothing to find.", "Give heat_flux_limit, surface_temperature_limit or chosen_thickness.")
    used = v["chosen_thickness"] if v["chosen_thickness"] is not None else out["thickness"]
    if needed and used < out["thickness"] * (1.0 - 1e-9):
        ctx.warn("too_thin", "The chosen thickness is smaller than the thickness needed.")
    flux = drop / (films + used / 1000.0 / k)
    out["heat_flux"] = flux
    out["surface_temperature"] = air + flux / h
    out["interface_temperature"] = warm - flux * inner
    out["bare_flux"] = drop / films
    if v["area"] is not None:
        out["heat_flow"] = flux * v["area"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Insulation thickness of flat walls, ducts and large vessels",
        version="1.0.0",
        summary=(
            "Thickness that keeps the heat flux or the surface temperature of a flat insulated wall within its "
            "limit, which of the two governs, and what a chosen thickness gives: flue gas ducts, filters, "
            "boilers, large tanks, cold rooms."
        ),
        keywords=(
            "insulation thickness flat surface",
            "duct insulation thickness",
            "flue gas duct insulation",
            "insulation thickness large vessel",
            "wall insulation surface temperature limit",
            "平壁保温厚度",
            "烟风道保温厚度",
            "设备平壁保温",
            "大直径设备保温厚度",
            "外表面温度 保温厚度",
        ),
        inputs=(
            temperature(
                "wall_temperature", "Temperature of the wall, or of the medium when inner_coefficient is given.", "t_w"
            ),
            AMBIENT,
            CONDUCTIVITY,
            SURFACE,
            coefficient(
                "inner_coefficient",
                "Surface coefficient from the medium to the wall; left out, wall_temperature is that of the wall.",
                "h_i",
                required=False,
            ),
            positive("heat_flux_limit", "Largest permitted heat flux.", "W/m**2", "q_m", required=False),
            temperature(
                "surface_temperature_limit", "Permitted temperature of the outer surface.", "t_m", required=False
            ),
            positive(
                "chosen_thickness",
                "Thickness to be used; left out, the results hold for the thickness needed.",
                "mm",
                "s_c",
                required=False,
            ),
            positive("area", "Area of the wall.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("thickness", "Thickness needed.", "mm", "s"),
            Output("thickness_flux", "Thickness for the heat flux.", "mm", "s_q"),
            Output("thickness_surface", "Thickness for the surface temperature.", "mm", "s_t"),
            Output("heat_flux", "Heat flux with the thickness used; negative when heat flows in.", "W/m**2", "q"),
            Output("surface_temperature", "Surface temperature with the thickness used.", "degC", "t_s"),
            Output("interface_temperature", "Temperature of the wall under the insulation.", "degC", "t_i"),
            Output("bare_flux", "Heat flux without insulation with the same coefficients.", "W/m**2", "q_0"),
            Output("heat_flow", "Heat flow of the whole area.", "kW", "Q"),
        ),
        formulas=(
            "s_q = k·(|t_w − t_a|/q_m − 1/h_i − 1/h)",
            "s_t = k·((t_w − t_a)/(h·(t_m − t_a)) − 1/h_i − 1/h)",
            "s = max(s_q, s_t, 0)",
            "q = (t_w − t_a)/(1/h_i + s_u/k + 1/h), s_u = s_c or s",
            "t_s = t_a + q/h, t_i = t_w − q/h_i, q_0 = (t_w − t_a)/(1/h_i + 1/h), Q = q·A",
            "without h_i: 1/h_i = 0",
        ),
        assumptions=(
            "Steady heat flow straight through a flat wall.",
            "The surface coefficient does not change with the thickness.",
        ),
        limitations=(
            ("For diameters below about ten times the thickness use the pipe calculations mechanical/P-803 to P-805."),
            "Stiffeners, flanges and pins add heat: see mechanical/H-5103.",
            (
                "A surface that is cooler gives off heat with a smaller coefficient; near the limit check h with "
                "mechanical/H-4008."
            ),
        ),
        sources=(COVER,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-5103",
            "mechanical/H-5111",
            "mechanical/P-805",
        ),
        formula=_formula,
    )
)

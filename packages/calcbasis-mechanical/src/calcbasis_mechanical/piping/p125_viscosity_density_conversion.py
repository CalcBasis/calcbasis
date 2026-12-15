"""mechanical/P-125 — viscosity and density conversions: cP, cSt, SSU, specific gravity, API gravity."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-125"

WATER_60F = 999.016  # kg/m³, water at 60 °F (15.56 °C), the reference of API gravity

DEFINITIONS = Source(
    title="Definitions of kinematic viscosity, specific gravity and API gravity",
    license_status="public_domain",
    note="ν = μ/ρ, so 1 cSt = 1 cP divided by the density in g/cm³. Specific gravity 60/60 °F is the density "
    "divided by that of water at 60 °F, taken as 999.016 kg/m³. API gravity = 141.5/SG − 131.5.",
)
ASTM_D2161 = Source(
    title="ASTM D2161, Conversion of Kinematic Viscosity to Saybolt Universal Viscosity or to Saybolt Furol Viscosity",
    license_status="method_cited",
    note="SUS at 100 °F = 4.6324·ν + (1 + 0.03264·ν)/((3930.2 + 262.7·ν + 23.97·ν² + 1.646·ν³)·1e-5) with ν in "
    "cSt, and SUS at another temperature t (°F) = (1 + 0.000061·(t − 100)) times that. The equation was "
    "compared with the MIT-licensed 'chemicals' library (chemicals.viscosity.Saybolt_universal_eq), which "
    "cites ASTM D2161; the standard itself was not read. The scale starts at about 32 SUS (1.81 cSt).",
)

NU_MIN = 1.81  # cSt, lower end of the Saybolt Universal scale


def saybolt_100f(nu: float) -> float:
    """Saybolt Universal seconds at 100 °F from kinematic viscosity in cSt."""
    return 4.6324 * nu + (1.0e5 + 3264.0 * nu) / (nu * (nu * (1.646 * nu + 23.97) + 262.7) + 3930.2)


def _one_of(v, names, what):
    given = [n for n in names if v[n] is not None]
    if len(given) != 1:
        raise CalcError(
            "missing_input" if not given else "invalid_value",
            f"Give exactly one of {', '.join(names)}" + (f"; {len(given)} were given." if given else "."),
            hint=f"The {what} is taken from the one input given and the other forms are calculated.",
        )
    return given[0]


def _formula(v, ctx):
    key = _one_of(v, ("density", "specific_gravity", "api_gravity"), "density")
    if key == "density":
        rho = v["density"]
    elif key == "specific_gravity":
        rho = v["specific_gravity"] * WATER_60F
    else:
        rho = 141.5 / (v["api_gravity"] + 131.5) * WATER_60F
    sg = rho / WATER_60F
    factor = 1.0 + 0.000061 * (v["temperature"] * 1.8 + 32.0 - 100.0)
    key = _one_of(v, ("dynamic_viscosity", "kinematic_viscosity", "saybolt_universal_seconds"), "viscosity")
    if key == "dynamic_viscosity":
        nu = v["dynamic_viscosity"] / (rho / 1000.0)
    elif key == "kinematic_viscosity":
        nu = v["kinematic_viscosity"]
    else:
        target = v["saybolt_universal_seconds"] / factor
        if target < saybolt_100f(NU_MIN):
            raise CalcError(
                "out_of_scope",
                f"The Saybolt Universal scale starts at about {saybolt_100f(NU_MIN) * factor:.1f} s at this "
                "temperature.",
                hint="Efflux times this short are not valid Saybolt Universal readings; give the viscosity in "
                "mm²/s or mPa·s.",
            )
        low, high = NU_MIN, max(target, 2.0)
        for _ in range(200):
            mid = 0.5 * (low + high)
            if saybolt_100f(mid) < target:
                low = mid
            else:
                high = mid
            if high - low <= 1e-14 * high:
                break
        nu = 0.5 * (low + high)
    out = {
        "kinematic_viscosity": nu,
        "dynamic_viscosity": nu * rho / 1000.0,
        "density": rho,
        "specific_gravity": sg,
        "api_gravity": 141.5 / sg - 131.5,
    }
    if nu >= NU_MIN:
        out["saybolt_universal_seconds"] = saybolt_100f(nu) * factor
    else:
        ctx.warn(
            "below_saybolt_scale",
            f"The viscosity is below {NU_MIN} mm²/s, the lower end of the Saybolt Universal scale, so no SSU "
            "value is given.",
        )
    return out


def _visc(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Viscosity and density unit conversions",
        version="1.0.0",
        summary=(
            "Converts between dynamic viscosity (mPa·s, cP), kinematic viscosity (mm²/s, cSt) and Saybolt "
            "Universal seconds (SSU, ASTM D2161), and between density, specific gravity 60/60 °F and API "
            "gravity. Give one viscosity and one density form; the others are returned."
        ),
        keywords=(
            "cSt to cP",
            "SSU to cSt",
            "Saybolt universal seconds",
            "API gravity to density",
            "specific gravity",
            "粘度换算",
            "运动粘度 动力粘度",
            "API 度 比重",
        ),
        inputs=(
            _visc("dynamic_viscosity", "Dynamic viscosity (1 mPa·s = 1 cP). Give one viscosity form.", "mPa*s", "μ"),
            _visc("kinematic_viscosity", "Kinematic viscosity (1 mm²/s = 1 cSt).", "mm**2/s", "ν"),
            _visc("saybolt_universal_seconds", "Saybolt Universal viscosity (SSU, SUS).", "s", "SUS"),
            _visc("density", "Density at the temperature of the viscosity. Give one density form.", "kg/m**3", "ρ"),
            Param(
                "specific_gravity",
                "Specific gravity relative to water at 60 °F.",
                symbol="SG",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "api_gravity",
                "API gravity in degrees API.",
                symbol="API",
                required=False,
                hard_min=-131.5,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the Saybolt measurement.",
                unit="degC",
                symbol="t",
                default=37.7777777777778,
                default_reason="100 °F, the basic temperature of the Saybolt Universal scale; 210 °F (98.9 °C) is "
                "the other common one",
                hard_min=0.0,
                hard_max=180.0,
            ),
        ),
        outputs=(
            Output("kinematic_viscosity", "Kinematic viscosity.", "mm**2/s", "ν"),
            Output("dynamic_viscosity", "Dynamic viscosity.", "mPa*s", "μ"),
            Output("saybolt_universal_seconds", "Saybolt Universal viscosity.", "s", "SUS"),
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("specific_gravity", "Specific gravity relative to water at 60 °F.", "", "SG"),
            Output("api_gravity", "API gravity, degrees API.", "", "API"),
        ),
        formulas=(
            "ν = μ/ρ",
            "SG = ρ/ρ_w",
            "API = 141.5/SG − 131.5",
            "SUS_100 = 4.6324·ν + (1 + 0.03264·ν)/((3930.2 + 262.7·ν + 23.97·ν² + 1.646·ν³)·10⁻⁵)",
            "SUS_t = (1 + 0.000061·(t − 100))·SUS_100",
        ),
        assumptions=(
            "ρ_w = 999.016 kg/m³, water at 60 °F (15.56 °C).",
            "The density given is the density at the temperature of the viscosity; specific gravity and API "
            "gravity are then taken at face value from it, without a temperature correction.",
            "In the Saybolt temperature correction t is in °F; the input is converted from °C.",
        ),
        limitations=(
            "API gravity is defined at 60 °F. Converting a density at another temperature to API gravity "
            "needs the petroleum volume correction tables, which are not included.",
            "Saybolt Furol, Redwood and Engler scales are not covered.",
            "The Saybolt Universal scale is not defined below about 32 s (1.81 mm²/s).",
        ),
        sources=(DEFINITIONS, ASTM_D2161),
        related=("mechanical/P-122", "mechanical/P-301", "mechanical/P-304"),
        formula=_formula,
    )
)

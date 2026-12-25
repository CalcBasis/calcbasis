"""mechanical/H-2010 — wall heated by gas on one side."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import coefficient, own, positive, scope_error, temperature
from ._thickwall import tube_modes, tube_ratio
from ._transient import LEAST_BIOT, diffusivity, local_ratio, mean_ratio, need_difference, series

CALC_ID = "mechanical/H-2010"


JPL_WALL = Source(
    title="JPL Technical Report 32-1588, Analysis of transient heat flow to thick-walled plates and cylinders",
    publisher="Jet Propulsion Laboratory, California Institute of Technology, for NASA",
    year=1973,
    license_status="public_domain",
    section="Equations 1 to 5, tables 2 to 12",
    url="https://ntrs.nasa.gov/api/citations/19740004463/downloads/19740004463.pdf",
    note="Read for the model and the series of the plate; its tables of the temperature ratio for the plate and for "
    "four tubes heated inside are used as verification.",
)
TUBE_SERIES = own(
    "Series of Bessel functions for a tube with one face insulated",
    "Derived by separation of the variables; the report solves the tube by finite differences instead.",
)


def _formula(v, ctx):
    thick, shape, k = v["wall_thickness"] / 1000.0, v["shape"], v["conductivity"]
    fourier, biot = diffusivity(v) * v["time"] / thick**2, v["coefficient"] * thick / k
    start, gas, depth = v["initial_temperature"], v["gas_temperature"], v["depth"]
    need_difference(CALC_ID, start, gas)
    if depth is not None and depth > v["wall_thickness"] * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the point lies outside the wall.", "The depth counts from the heated face.")
    place = None if depth is None else min(depth / v["wall_thickness"], 1.0)
    slender = 1.0  # volume over heated area, in thicknesses
    if shape == "plate":
        terms = series(CALC_ID, "plate", biot, fourier)

        def at(x):
            return local_ratio("plate", terms, fourier, 1.0 - x)

        mean = mean_ratio(terms, fourier)
    else:
        if v["inner_diameter"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a tube needs inner_diameter.", hint="Give it, or use the plate."
            )
        inner = v["inner_diameter"] / 2.0 / v["wall_thickness"]
        if not 0.05 <= inner <= 1000.0:
            raise scope_error(
                CALC_ID, "inner radius over wall thickness lies outside 0.05 to 1000.", "Use the plate above."
            )
        if fourier < 0.005:
            raise scope_error(
                CALC_ID, f"the Fourier number {fourier:.3g} is below 0.005.", "Use the plate for a short time."
            )
        if not LEAST_BIOT <= biot <= 1e4:
            raise scope_error(
                CALC_ID, f"the Biot number {biot:.3g} lies outside 0.0001 to 10000.", "Check the coefficient."
            )
        inside = shape == "tube_inside"
        hot, cold = (inner, inner + 1.0) if inside else (inner + 1.0, inner)
        slender = (inner + 0.5) / hot
        modes = tube_modes(hot, cold, biot, fourier)

        def at(x):
            return tube_ratio(modes, fourier, hot + x * (cold - hot))

        mean = min(sum(m.mean * math.exp(-min(m.root**2 * fourier, 700.0)) for m in modes), 1.0)
    face, middle = gas + (start - gas) * at(0.0), gas + (start - gas) * mean
    out = {
        "heated_face": face,
        "insulated_face": gas + (start - gas) * at(1.0),
        "mean_temperature": middle,
        "heat_flux": v["coefficient"] * (gas - face) / 1000.0,
        "heat_taken_up": v["density"] * v["specific_heat"] * thick * slender * (middle - start) / 1000.0,
        "fourier": fourier,
        "biot": biot,
    }
    if place is not None:
        out["point_temperature"] = gas + (start - gas) * at(place)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thick plate or tube wall suddenly heated by gas: temperatures",
        version="1.0.0",
        summary=(
            "Temperatures through a thick plate or tube wall whose one face meets a hot or cold gas at once while "
            "the other is insulated, with the heat flux into the wall: combustion chambers, gun barrels, molds, "
            "uncooled nozzles."
        ),
        keywords=(
            "transient temperature of thick walled cylinder",
            "rocket nozzle wall heating",
            "tube heated inside insulated outside",
            "sudden hot gas on wall",
            "heat sink thrust chamber",
            "thick wall transient conduction",
            "厚壁圆筒瞬态温度",
            "厚壁管突然通热气",
            "燃气加热壁面温度",
            "燃烧室壁升温",
            "一侧绝热平板加热",
        ),
        inputs=(
            Param(
                "shape",
                "Plate, tube heated inside with the outside insulated, or tube heated outside with the inside insulated.",
                kind="choice",
                choices=("plate", "tube_inside", "tube_outside"),
            ),
            positive("wall_thickness", "Thickness of the wall.", "mm", "L"),
            positive("inner_diameter", "Inner diameter of the tube.", "mm", "D_i", required=False),
            positive("conductivity", "Thermal conductivity of the wall.", "W/(m*K)", "k"),
            positive("density", "Density of the wall.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the wall.", "J/(kg*K)", "c"),
            temperature("initial_temperature", "Even temperature of the wall at the start.", "t_0"),
            temperature("gas_temperature", "Temperature of the gas; at high speed that of recovery.", "t_g"),
            coefficient("coefficient", "Surface coefficient between gas and wall.", "h"),
            positive("time", "Time since the gas came.", "s", "τ"),
            Param(
                "depth",
                "Distance of a point from the heated face.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("heated_face", "Temperature of the heated face.", "degC", "t_w"),
            Output("insulated_face", "Temperature of the insulated face.", "degC", "t_b"),
            Output("mean_temperature", "Mean temperature of the wall.", "degC", "t_m"),
            Output("point_temperature", "Temperature at the depth.", "degC", "t_x"),
            Output("heat_flux", "Heat flux into the heated face at this time.", "kW/m**2", "q"),
            Output("heat_taken_up", "Heat taken up so far per heated area.", "kJ/m**2", "H"),
            Output("fourier", "Fourier number.", "1", "Fo"),
            Output("biot", "Biot number.", "1", "Bi"),
        ),
        formulas=(
            "Fo = k·τ/(ρ·c·L²), Bi = h·L/k",
            "(t − t_g)/(t_0 − t_g) = Σ c_n·exp(−λ_n²·Fo)·φ_n",
            "φ_n = cos(λ_n·(1 − x/L)), λ_n·tan(λ_n) = Bi (plate)",
            "φ_n = J_0(λ_n·r/L)·Y_1(λ_n·r_b/L) − Y_0(λ_n·r/L)·J_1(λ_n·r_b/L) (tube)",
            "±dφ_n/dr = (h/k)·φ_n at the heated face (+ inside, − outside)",
            "q = h·(t_g − t_w), H = ρ·c·(V/A)·(t_m − t_0)",
        ),
        assumptions=(
            "The wall is uniform, starts at one temperature and lets no heat through its other face.",
            "The gas temperature and the coefficient stay the same from the start on.",
            "Conductivity and specific heat are those at the mean temperature of the wall.",
        ),
        limitations=(
            "No melting, no reaction of the wall and no radiation: put radiation into the coefficient.",
            "Not for the first moments: a Fourier number of 0.0001 (plate) or 0.005 (tube) is needed.",
            "For a coefficient that changes along the tube, take each place by itself.",
        ),
        sources=(
            JPL_WALL,
            TUBE_SERIES,
        ),
        related=(
            "mechanical/H-2004",
            "mechanical/H-2005",
            "mechanical/H-2106",
            "mechanical/V-7015",
        ),
        formula=_formula,
    )
)

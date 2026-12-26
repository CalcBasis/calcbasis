"""Shared inputs, sources and relations of the heating, ventilation, air conditioning and cooling tower calculations.

The state of humid air comes from the relations of the drying calculations (mechanical/D-1001). Units inside the
formulas: temperatures in °C, pressures in kPa, humidity in kg of water per kg of dry air, enthalpies in kJ per kg
of dry air.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..unitops._common import (  # noqa: F401  (used by the calculations of this package)
    ALTITUDE,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    bisect,
    condensation_temperature,
    enthalpy,
    humidity_at_wet_bulb,
    humidity_from,
    one_of,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    vapor_pressure,
    volume,
    wet_bulb,
)

ZERO = 273.15
STEFAN = 5.670374419e-8  # W/(m²·K⁴)

ISO_7730 = Source(
    title="ISO 7730:2005 Ergonomics of the thermal environment: determination of the PMV and PPD indices",
    publisher="International Organization for Standardization; free sample of the publisher",
    year=2005,
    license_status="method_cited",
    section="Clauses 4 to 6, equations 1 to 12",
    url="https://cdn.standards.iteh.ai/samples/39155/9632a0563ca742209edb45856ff69296/ISO-7730-2005.pdf",
    note="Read for all equations, their constants and their ranges. The annexes are not part of the sample.",
)
ISO_7730_NEW = Source(
    title="ISO/FDIS 7730:2025, final draft of the fourth edition",
    publisher="International Organization for Standardization; free sample of the publisher",
    year=2025,
    license_status="method_cited",
    section="Foreword, main changes",
    url="https://cdn.standards.iteh.ai/samples/85803/e7cc390c64fc4a4db98101ead33019bf/ISO-FDIS-7730.pdf",
    note="Read for the list of changes: parts of the text and the tables of PMV were deleted and the computer program "
    "was corrected. No change of the equations is named. The clauses with the equations are not in the sample.",
)
ISO_7730_OLD = Source(
    title="ISO 7730:1984 Moderate thermal environments: determination of the PMV and PPD indices",
    publisher="International Organization for Standardization; free sample of the publisher",
    year=1984,
    license_status="method_cited",
    section="Clause 3.1 with its note, clause 4 and annex A",
    url="https://cdn.standards.iteh.ai/samples/14566/f8d5f8a0d573403c876a28fd7de956f4/ISO-7730-1984.pdf",
    note="Read for the operative temperature, the air velocity that comes from body movement and the comfort ranges "
    "for sedentary activity, which are used as verification cases.",
)
COMFORT_CODE = Source(
    title="pythermalcomfort 4.9.1, models of thermal comfort",
    publisher="F. Tartarini and S. Schiavon (open source, MIT licence)",
    license_status="open_license",
    section="Source code of the models and of the environment functions",
    url="https://pypi.org/project/pythermalcomfort/4.9.1/",
    note="Read for the constants and the limits of the models that it attributes to the standards. The standards "
    "that are only named there were not read.",
)
NPTEL_COMFORT = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 29: inside and outside design conditions",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Equations 29.7 to 29.11",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2029.pdf",
    note="Read for the globe thermometer, the operative temperature, PMV and PPD and adaptive comfort.",
)
NPTEL_AIR = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 30: psychrometry of air conditioning "
    "systems",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Equations 30.1 to 30.17, questions 4 and 6",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2030.pdf",
    note="Read for the balances of the room and of the coil, the sensible heat factors, the bypass factor and the "
    "worked examples, which are used as verification cases.",
)


NPTEL_EVAPORATIVE = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 31: evaporative, winter and all year air "
    "conditioning systems",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Sections 31.2 and 31.3, equations 31.1 to 31.4",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2031.pdf",
    note="Read for the direct, indirect and two-stage evaporative cooler, the definition of the saturation efficiency "
    "and the balances of a room in winter.",
)


def _chinese(title: str, year: int, section: str, url: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="China; text on yuanlin8.com",
        year=year,
        license_status="method_cited",
        section=section,
        url="https://www.yuanlin8.com/guifan/" + url,
        note=note,
    )


JGJ_142 = _chinese(
    "JGJ 142-2012 Technical specification for radiant heating and cooling (辐射供暖供冷技术规程)",
    2012,
    "Clauses 3.1.3, 3.1.4, 3.4.1, 3.4.5 to 3.4.7, 3.5.5, 3.5.11",
    "nuantong/d6732634.html",
    "Read for the heat of radiant surfaces, their mean temperature and its limits, and the length of the loops.",
)
MEASURES_2009 = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 2.3.2, 2.3.3 and 5.6.4",
    "nuantong/ae16f016.html",
    "Read for the area of radiators, the rounding of their sections and the fan power per air flow.",
)
JGJ_440 = _chinese(
    "JGJ/T 440-2018 Technical standard for fresh air systems of residential buildings (住宅新风系统技术标准)",
    2018,
    "Clauses 4.6.1 and 4.6.2",
    "nuantong/4e470d18.html",
    "Read for the needed efficiency of the filters and the dust they have to hold.",
)
GB_50189 = Source(
    title="GB 50189-2015 Design standard for energy efficiency of public buildings (公共建筑节能设计标准)",
    publisher="China",
    year=2015,
    license_status="method_cited",
    section="Clause 4.3.22",
    note="Read for the efficiency 0.855 of motor and drive in the fan power per air flow. The limits of its table are "
    "not reproduced.",
)
GB_51350 = _chinese(
    "GB/T 51350-2019 Technical standard for nearly zero energy buildings (近零能耗建筑技术标准)",
    2019,
    "Annex F, clause F.1.3",
    "jianzhu/841615d23c.html",
    "Read for the definition of the exchange efficiencies of temperature, humidity and enthalpy.",
)
GBT_13754 = Source(
    title="GB/T 13754-2017 Test methods of thermal output of heating radiators (供暖散热器散热量测定方法)",
    publisher="China",
    year=2017,
    license_status="method_cited",
    section="Terms: characteristic equation, standard excess temperature",
    note="Read for the characteristic equation, a power of the excess temperature, and the standard excess temperature "
    "of 44.5 K.",
)


GB_50736 = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings "
    "(民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 3.0.6, 6.1.10, 6.2.6 to 6.2.8, 6.3.5, 6.3.7 to 6.3.9 and 7.3.19, with their explanations",
    "nuantong/908efaf8.html",
    "Read for the rules of fresh air, general ventilation, plant rooms, kitchens, garages and emergency ventilation. "
    "The text on that page lacks some printed equations; those used here follow from balances.",
)
GB_50019 = _chinese(
    "GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings "
    "(工业建筑供暖通风与空气调节设计规范)",
    2015,
    "Clauses 6.1.14 and 6.4.3",
    "nuantong/7ef80fed.html",
    "Read for the sum or the largest of several air flows and for the volume that counts in emergency ventilation.",
)
JGJ_100 = _chinese(
    "JGJ 100-2015 Code for design of parking garage buildings (车库建筑设计规范)",
    2015,
    "Clause 7.3.4 with its explanation",
    "jianzhu/1fd21639.html",
    "Read for the air changes, the flow per car and the height that counts.",
)
JGJ_461 = _chinese(
    "JGJ/T 461-2019 Standard for design of indoor air quality of public buildings (公共建筑室内空气质量控制设计标准)",
    2019,
    "Clauses 3.7.1 and 3.7.2, equations 3.7.1 and 3.7.2",
    "jianzhu/8af3e37389.html",
    "Read for the balance of a pollutant in a room with fresh air, leaks, return air and air cleaners.",
)
JGJ_461_FRESH = _chinese(
    "JGJ/T 461-2019 Standard for design of indoor air quality of public buildings (公共建筑室内空气质量控制设计标准)",
    2019,
    "Clauses 3.6.1 to 3.6.4 and 3.8.2 with their explanations, table 3.6.3, annex D",
    "jianzhu/8af3e37389.html",
    "Read for the fresh air of persons and of the building, the ventilation efficiency of annex D and the clean air of filters by position. Equation 3.8.2-4 of the text differs from its own derivation in the explanation; the derivation is followed.",
)
JGJ_440_AIR = _chinese(
    "JGJ/T 440-2018 Technical standard for fresh air systems of residential buildings (住宅新风系统技术标准)",
    2018,
    "Clauses 4.2.1 to 4.2.3 and 4.6.1 with their explanations, table 4.2.1",
    "nuantong/4e470d18.html",
    "Read for the air changes by living area per person, the check of the bedrooms for carbon dioxide and the efficiency of the filters for fine dust.",
)
NIST_INFECTION = Source(
    title="Capacity models and transmission risk mitigation: an engineering framework to predict the effect of air "
    "disinfection by germicidal ultraviolet radiation",
    publisher="Journal of Research of the National Institute of Standards and Technology, volume 126, article 126057",
    year=2021,
    license_status="method_cited",
    section="Equations 1 and 20 to 27, appendix B",
    url="https://nvlpubs.nist.gov/nistpubs/jres/126/jres.126.057.pdf",
    note="Read for the Wells-Riley equation with masks and for the clean air flow that an inactivation is worth.",
)
EU_1253 = Source(
    title="Commission Regulation (EU) No 1253/2014 implementing Directive 2009/125/EC with regard to ecodesign "
    "requirements for ventilation units",
    publisher="European Union; text as kept by the United Kingdom on legislation.gov.uk",
    year=2014,
    license_status="method_cited",
    section="Annex I part 2, annex III clause 2, annex IX",
    url="https://www.legislation.gov.uk/eur/2014/1253/annex/III",
    note="Read for the definitions, for the limits of the internal specific fan power from 1 January 2018 with the "
    "efficiency bonus, and for the filter correction. In October 2026 the European Commission names this regulation "
    "as the one in force for ventilation units and a revision as under way.",
)
PNL_COIL = Source(
    title="Dry/wet performance of a plate-fin air-cooled heat exchanger with continuous corrugated fins, PNL-3428",
    publisher="Pacific Northwest Laboratory for the United States Department of Energy",
    year=1981,
    license_status="method_cited",
    section="Clause 4.2, table 3, appendix A, equations A-17 to A-42",
    url="https://www.osti.gov/servlets/purl/6547791",
    note="Read for the enthalpy potential of a wet surface and for the transformation of the resistance on the water "
    "side with the slope of the saturation line, which is the saturation specific heat used here.",
)
NPTEL_EVAPORATOR = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 23: evaporators",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 23.7 to 23.13",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2023.pdf",
    note="Read for the heat transfer of a flooded and a dry evaporator, the correlations of flow boiling and the "
    "balance of the evaporator with the fluid that is cooled.",
)
NPTEL_EXPANSION = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 24: expansion devices",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 24.7 to 24.14 and 24.19 to 24.30",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2024.pdf",
    note="Read for the stepwise length of a capillary tube with its choked flow, for the flow through an orifice "
    "with its coefficients and for the force balance of a thermostatic expansion valve.",
)
NPTEL_BALANCE = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 25: analysis of complete "
    "vapour compression refrigeration systems",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 25.1 to 25.13, figures 25.1 to 25.7",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2025.pdf",
    note="Read for the characteristics of compressor, condenser and evaporator as polynomials of the saturation "
    "temperatures and for the balance point of the three.",
)
AHRI_MAP = Source(
    title="AHRI Low-GWP Alternative Refrigerants Evaluation Program, test report 21: compressor calorimeter test of "
    "R-404A alternatives ARM-31a, D2Y-65, L-40 and R-32/R-134a (50/50)",
    publisher="Oak Ridge National Laboratory for the Air-Conditioning, Heating, and Refrigeration Institute",
    year=2013,
    license_status="method_cited",
    section="Appendix A tables A1 to A5, appendix B with the ten coefficients",
    url="https://info.ornl.gov/sites/publications/files/Pub42278.pdf",
    note="Read for the standard form of the ten-coefficient polynomial of ANSI/AHRI 540 and for measured compressor "
    "data with the coefficients fitted to them, which are used as verification cases. ANSI/AHRI 540 itself was not "
    "read.",
)
MEASURES_LOOP = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning (全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 5.13.1 and 5.13.6 with formulas 5.13.6-1 to 5.13.6-4",
    "nuantong/ae16f016.html",
    "Read for the heating of the loop of a water loop heat pump system in winter, with and without interior zones, and for the shares that the clause gives for an estimate.",
)
MEASURES_KITCHEN = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 4.2.3 to 4.2.8, formula 4.2.3",
    "nuantong/ae16f016.html",
    "Read for the exhaust of a kitchen hood, the exhaust by the heat balance with the exhaust temperatures of the "
    "clause, the share of make-up air and the air changes for an estimate. The heat balance of clause 4.2.5 is "
    "written out there only as the sum of its four heats; the balance itself is the usual one.",
)
NPTEL_METABOLIC = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 29: inside and outside design conditions",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Section 29.4, equations 29.1 to 29.6 and table 29.1",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2029.pdf",
    note="Read for the heat balance of a human being, the Du Bois area, the met unit with its table of activities "
    "and the expressions of Belding and Hatch for convection, radiation and evaporation. The lecture prints the "
    "number (29.5) twice, on the skin equations and on the respiration equation.",
)
NPTEL_SOLAR = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 32: cooling and heating load "
    "calculations, estimation of solar radiation",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Sections 32.2.3 and 32.3, equations 32.2 and 32.15 to 32.19, with the worked example",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2032.pdf",
    note="Read for the clear sky model of ASHRAE: the direct normal radiation with its constants A and B, the "
    "diffuse radiation with its constant C, the view factors of a tilted surface and the worked example of a south "
    "facing wall, which is used as a verification case.",
)
NPTEL_FENESTRATION = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 33: cooling and heating load "
    "calculations, solar radiation through fenestration",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Sections 33.1 and 33.2, equations 33.1 to 33.5, with the worked example",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2033.pdf",
    note="Read for the solar heat gain of glass from its transmittance and absorptance, the share of the absorbed "
    "heat that reaches the room, the solar heat gain factor and the shading coefficient. The tables of maximum "
    "solar heat gain factors and of shading coefficients are not included; they are inputs.",
)
NPTEL_CLTD = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 35: cooling and heating load "
    "calculations, estimation of the cooling and heating load of a building",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Sections 35.4 to 35.6, equations 35.3, 35.4 and 35.10 to 35.16",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2035.pdf",
    note="Read for the cooling load of opaque walls with the cooling load temperature difference, of glass with the "
    "solar heat gain factor and the cooling load factor, of people, lights and appliances, and for the heating "
    "load of section 35.6, where the temperature difference of the design day takes the place of that difference.",
)
NPTEL_VENTILATION = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 40: ventilation for cooling",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Section 40.3, equations 40.2, 40.3 and 40.6",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2040.pdf",
    note="Read for the wind equation with its constants and for the sum of squares of wind and stack flow. Its stack "
    "equation 40.5 is not used: the printed constant does not fit the printed units.",
)
NBS_141 = Source(
    title="NBS Handbook 141, Design of smoke control systems for buildings",
    publisher="National Bureau of Standards (J. H. Klote and J. W. Fothergill)",
    year=1983,
    license_status="public_domain",
    section="Chapters 2, 4 and 6",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook141.pdf",
    note="Read for the driving forces of smoke, the flow through gaps with its coefficient of 0.6 to 0.7, effective "
    "areas, door forces, pressurised stairs and smoke zones, with the examples used as verification cases.",
)


GB_50736_LOADS = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings "
    "(民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 4.1.11, 5.2.4 to 5.2.8 and 7.2.5 to 7.2.13 and annex F, with their explanations",
    "nuantong/908efaf8.html",
    "Read for the hourly outdoor temperature, the heating load with its additions, cold air through gaps and the "
    "cooling loads. The equations were read from the pictures on that page. The tables of cooling load temperatures "
    "and factors (annex H) and of directions (annex G) are not included.",
)
NPTEL_LOADS = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 35: cooling and heating load calculations",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Equations 35.1 to 35.16, questions 9 and 10",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2035.pdf",
    note="Read for the balance point, infiltration, internal gains and the load of a coil with a bypass factor. "
    "Questions 9 and 10 with their answers are used as verification cases.",
)


GB_51251 = _chinese(
    "GB 51251-2017 Technical standard for smoke management systems in buildings (建筑防烟排烟系统技术标准)",
    2017,
    "Clauses 3.3.3, 3.4.2 to 3.4.9, 4.3.5, 4.4.12, 4.5 and 4.6 with their explanations",
    "jianzhu/90dda13c.html",
    "Read there and in a scan of the printed standard, which has the worked examples used as verification cases. "
    "Tables 3.4.2, 4.6.3 and annexes A and B are not included.",
)
GB_55036 = _chinese(
    "GB 55036-2022 General code for fire protection facilities (消防设施通用规范)",
    2022,
    "Clauses 11.1.4, 11.2.5 and 11.3.6",
    "jianzhu/db8a8c70d8.html",
    "Mandatory since 2023-03-01. Read for the fan flow of at least 1.2 times the calculated flow, the pressures of "
    "stairs and lobbies and the make-up air, for which it replaces the mandatory clauses of GB 51251-2017.",
)
NISTIR_5516 = Source(
    title="NISTIR 5516, Method of predicting smoke movement in atria with application to smoke management",
    publisher="US National Institute of Standards and Technology",
    year=1994,
    license_status="public_domain",
    section="Chapters 2, 4, 5, 6 and 9, tables 2 and 4",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5516.pdf",
    note="Read for growing fires, the plume equations of Heskestad, smoke filling, exhaust, stratification and air "
    "flow against smoke. It gives the equations of NFPA 92B (1991).",
)


NISTIR_4551 = Source(
    title="NISTIR 4551, Design of smoke management systems for buildings",
    publisher="US National Institute of Standards and Technology (J. H. Klote and J. A. Milke)",
    year=1991,
    license_status="public_domain",
    section="Chapters 3 and 8",
    url="https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir4551.pdf",
    note="Read for the neutral plane, the pressures of moving elevator cars and the worked examples, which are used as "
    "verification cases.",
)
GB_50067 = _chinese(
    "GB 50067-2014 Code for fire protection design of garage, motor repair shop and parking area "
    "(汽车库、修车库、停车场设计防火规范)",
    2014,
    "Clauses 8.2.2, 8.2.5, 8.2.9 and 8.2.10",
    "jianzhu/262632c1.html",
    "Read there with the explanations. The least exhaust flows rise by 1500 m³/h for each metre of height.",
)
CECS_884 = _chinese(
    "T/CECS 884-2021 Technical specification for natural smoke exhaust ventilators (自然排烟窗技术规程)",
    2021,
    "Clauses 3.0.6, 3.0.18 and annex A",
    "xiaofang/3ccac0a7b2.html",
    "Read there for the test of the vent and its coefficient.",
)
SHANGHAI_88 = _chinese(
    "DG/J08-88-2021 Shanghai standard for smoke management systems in buildings (上海市建筑防排烟系统设计标准)",
    2021,
    "Clause 5.2.15",
    "xiaofang/9cb427665c.html",
    "Read there for the least distance between exhaust inlets.",
)


NPTEL_JETS = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 39: space air distribution",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Equations 39.1 to 39.13, table 39.3, questions 10 to 12",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2039.pdf",
    note="Read for round and slot jets, throw, outlets and the air diffusion performance index. Its factor for the "
    "effective draft temperature carries a slip of units (per minute for per second) and is not used.",
)
JET_REVIEW = Source(
    title="Characteristics of diffuser air jets and airflow in the occupied regions of mechanically ventilated rooms: "
    "a literature review (CH-93-12-1)",
    publisher="ASHRAE Transactions (Z. H. Li, J. S. Zhang, A. M. Zhivov and L. L. Christianson)",
    year=1993,
    license_status="method_cited",
    section="Equations 1 to 18",
    url="https://www.aivc.org/sites/default/files/airbase_6532.pdf",
    note="Read for the decay, the path and the separation of jets that are warmer or colder than the room.",
)
FLOW_ELEMENTS = Source(
    title="Flow element models, chapter 2.2 Boundary layer flow (Indoor Environmental Technology, paper 65)",
    publisher="Aalborg University (P. Heiselberg and P. V. Nielsen)",
    year=1996,
    license_status="method_cited",
    section="Equations 2.2.1 to 2.2.44",
    url="https://www.aivc.org/sites/default/files/airbase_11197.pdf",
    note="Read for wall jets, vertical jets, thermal plumes, cold air from walls and the flow in front of an exhaust "
    "opening.",
)
NIELSEN_1999 = Source(
    title="Ventilation in commercial and residential buildings (Gul serie, no. 43)",
    publisher="Aalborg University (P. V. Nielsen)",
    year=1999,
    license_status="method_cited",
    section="Sections on air distribution, ventilation effectiveness and air exchange efficiency",
    url="https://vbn.aau.dk/",
    note="Read for the design of wall jets by their throw, the velocity in the occupied zone and the two indices.",
)
NIST_DRAFT = Source(
    title="Numerical simulation of the performance of building ventilation systems",
    publisher="US National Institute of Standards and Technology (J. B. Fang and R. A. Grot)",
    license_status="public_domain",
    section="Equation 6",
    url="https://www.aivc.org/sites/default/files/airbase_3440.pdf",
    note="Read for the effective draft temperature in SI units and the limits of the air diffusion performance index.",
)
GB_50736_AIR = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings "
    "(民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 6.6.1, 6.6.3, 7.4.7, 7.4.8, 7.4.10 and 7.4.13, with their explanations",
    "nuantong/908efaf8.html",
    "Read for the speeds in ducts and at return grilles, the supply temperature difference and the rules of "
    "displacement and underfloor supply. The tables were read from the pictures on that page.",
)
MEASURES_FLOOR = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 5.16.4 and 5.16.5",
    "nuantong/ae16f016.html",
    "Read for the air flow and return temperature of underfloor supply. Table 5.16.4 is not included.",
)
GB_51251_DUCTS = _chinese(
    "GB 51251-2017 Technical standard for smoke management systems in buildings (建筑防烟排烟系统技术标准)",
    2017,
    "Clause 6.3.3",
    "jianzhu/90dda13c.html",
    "Read in a scan of the printed standard for the leakage that ducts may have.",
)
JGJ_440_DUCTS = _chinese(
    "JGJ/T 440-2018 Technical standard for fresh air systems of residential buildings (住宅新风系统技术标准)",
    2018,
    "Clause 5.4.4",
    "nuantong/4e470d18.html",
    "Read for the same limit in low pressure ducts of fresh air systems.",
)


GB_50736_WATER = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings "
    "(民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 5.9.11, 5.9.14, 5.9.16, 6.5.1, 8.5.12 to 8.5.18, 8.5.23, 8.11.13 and 9.2.5, with their explanations",
    "nuantong/908efaf8.html",
    "Read for the balance of parallel loops, the gravity head, the electricity of circulating pumps, make-up water, "
    "condensate pipes and the authority of control valves. That page prints 0.0015 for a factor of clause 8.11.13 that "
    "is 0.0115 in GB 50189-2015 and by the continuity of the equations.",
)
GB_50189_WATER = _chinese(
    "GB 50189-2015 Design standard for energy efficiency of public buildings (公共建筑节能设计标准)",
    2015,
    "Clauses 4.3.3, 4.3.9 and 4.3.12",
    "nuantong/d45dbcfa.html",
    "Read for the electricity ratio of heating and air conditioning pumps with its coefficients, and for the fresh air "
    "of systems with several zones.",
)
MEASURES_WATER = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 5.4.17, 5.8.2, 5.8.3, 5.10.6, 5.11.4 and 6.9.1 to 6.9.5",
    "nuantong/ae16f016.html",
    "Read for the water flow of a load, the friction of pipes, the loss of valves, the fresh air of several zones, "
    "variable air volume terminals, condensate and make-up water.",
)
JGJ_142_PIPES = _chinese(
    "JGJ 142-2012 Technical specification for radiant heating and cooling (辐射供暖供冷技术规程)",
    2012,
    "Clauses 3.5.11, 3.6.1 to 3.6.3 and 3.6.7, annex D",
    "nuantong/d6732634.html",
    "Read for the friction of plastic, composite and copper pipes and the limits of velocity and pressure loss.",
)


JGJ_142_LOADS = _chinese(
    "JGJ 142-2012 Technical specification for radiant heating and cooling (辐射供暖供冷技术规程)",
    2012,
    "Clauses 3.3.2, 3.3.3, 3.3.4, 3.3.6 and 3.3.7 with table 3.3.3 and the explanations of clauses 3.3.3 and 3.3.7",
    "nuantong/d6732634.html",
    "Read for the lower design temperature of a radiant room, the factors of a local radiant system, the addition "
    "for height, and the heat between dwellings with the factor for intermittent heating of table 3 of the "
    "explanation. The tables were read from the pictures on that page.",
)
JGJ_142_CABLE = _chinese(
    "JGJ 142-2012 Technical specification for radiant heating and cooling (辐射供暖供冷技术规程)",
    2012,
    "Clauses 3.7.1 to 3.7.4 with formulas 3.7.2-1 and 3.7.2-2 and table 3.7.2",
    "nuantong/d6732634.html",
    "Read for the length and the spacing of a heating cable, the share of its power that goes downwards, and the "
    "least spacing and the distances to the walls. Table 3.7.2 was read from the picture on that page.",
)
MEASURES_GROUND = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 2.2.7 and 2.2.9 with formula 2.2.7 and table 2.2.7-1",
    "nuantong/ae16f016.html",
    "Read for the heat that a floor on the ground loses with the mean transfer coefficient of an uninsulated floor, "
    "and for the addition for the height of a room. Table 2.2.7-2, for a room with two outside walls, is a whole "
    "table of values and is not included.",
)
MEASURES_UNIT_HEATER = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 2.8.10, 2.8.11 and 2.8.12 with formulas 2.8.10 and 2.8.12",
    "nuantong/ae16f016.html",
    "Read for the correction of the rated output of a unit heater to another entering air temperature, the air "
    "changes, the supply temperature and the mounting height of small hung unit heaters, and the throw of one that "
    "blows horizontally.",
)
MEASURES_RISE = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clauses 5.2.4, 5.2.5 and 5.2.7 with formula 5.2.5",
    "nuantong/ae16f016.html",
    "Read for the temperature a fan adds to the air, for the additions that belong in the load of the cold source, "
    "and for the loss of a supply duct that leaks. The tables of estimated rises of ducts, pumps and pipes are "
    "whole tables of values and are not included; the page also leaves the fan efficiency of formula 5.2.5 unnamed.",
)
MEASURES_CONTROL_VALVE = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(全国民用建筑工程设计技术措施 暖通空调·动力)",
    2009,
    "Clause 11.3.3 with formulas 11.3.3-1 to 11.3.3-3",
    "nuantong/ae16f016.html",
    "Read for the flow capacity of a control valve on water and on steam, with the critical flow when the pressure "
    "after the valve falls to half of the pressure before it, and for the relation Cv = 1.167·Kv.",
)
GB_50736_PANEL = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings "
    "(民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 5.4.11 to 5.4.15 with table 5.4.14, and clauses 5.6.3 to 5.6.6",
    "nuantong/908efaf8.html",
    "Read for the heights and water temperatures of hot water ceiling panels, the correction of their output when "
    "they hang at an angle, the safety factor of 1.18 when the flow is not turbulent, and the rules for gas fired "
    "radiant heaters. Table 5.4.15, of the highest mean water temperature, is a whole table of values and is not "
    "included.",
)
GB_50736_EXCHANGER = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings "
    "(民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 8.11.1 to 8.11.3 with table 8.11.3",
    "nuantong/908efaf8.html",
    "Read for the number of heat exchangers of a substation, the factor added to the design load when they are "
    "chosen, and the heat that the rest have to carry when one of them stops.",
)


GB_50736_TOILET = _chinese(
    "GB 50736-2012 Design code for heating ventilation and air conditioning of civil buildings "
    "(\u6c11\u7528\u5efa\u7b51\u4f9b\u6696\u901a\u98ce\u4e0e\u7a7a\u6c14\u8c03\u8282\u8bbe\u8ba1\u89c4\u8303)",
    2012,
    "Clause 6.3.6 with table 3 of its explanation",
    "nuantong/908efaf8.html",
    "Read for the air changes of public toilets, showers, bath rooms and the rooms that belong to them, and for "
    "the rule that they are kept under pressure against the changing room. The table was read from the picture "
    "on that page.",
)
GB_50736_OUTLETS = _chinese(
    "GB 50736-2012 Design code for heating ventilation and air conditioning of civil buildings "
    "(\u6c11\u7528\u5efa\u7b51\u4f9b\u6696\u901a\u98ce\u4e0e\u7a7a\u6c14\u8c03\u8282\u8bbe\u8ba1\u89c4\u8303)",
    2012,
    "Clauses 6.6.4 and 6.6.5 with tables 6.6.4-1, 6.6.4-2 and 6.6.5",
    "nuantong/908efaf8.html",
    "Read for the air velocities of the inlets and outlets of natural and mechanical ventilation and of the "
    "shafts of a natural system. The tables were read from the pictures on that page.",
)
JGJ_461_SOURCES = _chinese(
    "JGJ/T 461-2019 Standard for indoor air quality of civil buildings "
    "(\u6c11\u7528\u5efa\u7b51\u5ba4\u5185\u7a7a\u6c14\u8d28\u91cf\u63a7\u5236\u8bbe\u8ba1\u6807\u51c6)",
    2019,
    "Clauses 3.4.1 and 3.4.2 with table 3.4.1 and their explanations",
    "jianzhu/8af3e37389.html",
    "Read for the source strength of fine dust from the people in a room and for the release of a chemical "
    "pollutant as the release rate times the load of each source. The table was read from the picture on that "
    "page.",
)
JGJ_461_EMISSION = _chinese(
    "JGJ/T 461-2019 Standard for indoor air quality of civil buildings "
    "(\u6c11\u7528\u5efa\u7b51\u5ba4\u5185\u7a7a\u6c14\u8d28\u91cf\u63a7\u5236\u8bbe\u8ba1\u6807\u51c6)",
    2019,
    "Annex B, clauses B.0.1 and B.0.2 with formulas 12 to 17 of the explanation",
    "jianzhu/8af3e37389.html",
    "Read for the steady release rate from a measured concentration, the first order decay model, and the "
    "corrections of the release rate for temperature and for humidity, with the constants of formaldehyde from "
    "boards. Table B.0.2 is a whole table of values and is not included; the two formulas of the explanation "
    "reproduce it.",
)
MEASURES_BOILER = _chinese(
    "National technical measures for design of civil construction 2009: heating, ventilation, air conditioning "
    "(\u5168\u56fd\u6c11\u7528\u5efa\u7b51\u5de5\u7a0b\u8bbe\u8ba1\u6280\u672f\u63aa\u65bd \u6696\u901a\u7a7a\u8c03\u00b7\u52a8\u529b)",
    2009,
    "Clause 4.4.4 and clause 8.3.2 with formulas 8.3.2-1 to 8.3.2-4 and table 8.3.2-2",
    "nuantong/ae16f016.html",
    "Read for the air changes of a boiler room by fuel and by where it is, the rule that the supply is the "
    "exhaust plus the air the burners need, and the flow and the pressure of the forced and the induced draught "
    "fan with the corrections for temperature and for the pressure of the place. Table 8.3.2-2 was read from the "
    "picture on that page.",
)
IS_3103 = Source(
    title="IS 3103:1975 Code of practice for industrial ventilation (first revision)",
    publisher="Indian Standards Institution; copy of law.resource.org",
    year=1975,
    license_status="method_cited",
    section="Clauses 4.3.1.1, 4.3.1.3 and 4.5.2.2 with table 2",
    url="https://law.resource.org/pub/in/bis/S03/is.3103.1975.pdf",
    note="Read for the air that carries the sensible and the latent heat away, with the allowed temperature rise "
    "by the height of the outlet, and for the air that dilutes the vapour of a solvent down to its threshold "
    "limit value. The two formulas are written for kcal/h; they are converted here.",
)
NPTEL_WILSON = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 23: evaporators",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Section 23.13 with equations 23.13 to 23.17",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2023.pdf",
    note="Read for Wilson's plot: the overall coefficient from the measured duty, the straight line of 1/U "
    "against 1/v^n, the intercept that holds the outside coefficient and the wall, and the exponent of 0.8 for "
    "water in tubes and 0.65 for air over a finned surface.",
)
NPTEL_AMMONIA = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 16: vapour absorption refrigeration, ammonia-water",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 16.15 to 16.34",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2016.pdf",
    note="Read for the mass, species and energy balances of mixing, of a heat exchanger and of a separator, the "
    "lever rule of a separator, and the generator with the dephlegmator that together rectify the vapour.",
)
NPTEL_THUMB = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 35: cooling and heating load calculations",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Section 35.3 with table 35.1 (Croome and Roberts, 1981)",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2035.pdf",
    note="Read for the rules of thumb that give a cooling capacity per 1000 ft2 of floor by the kind of "
    "building, which the lecture itself calls a first estimate only.",
)
NPTEL_FANS = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 40: ventilation for cooling",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Sections 40.5 and 40.6 with equation 40.7 and table 40.1",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2040.pdf",
    note="Read for the power a ventilating fan takes, the blade size of a ceiling fan by the area it serves, the "
    "height it is hung at, and the raised thermostat setting and the saving that a ceiling fan allows.",
)


NPTEL_COMPRESSOR = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 18: reciprocating compressors, ideal cycle",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 18.12 to 18.24, questions 6 to 8",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2018.pdf",
    note="Read for the displacement, the clearance volumetric efficiency, the limiting pressure ratio and the examples, which are used as verification cases.",
)
NPTEL_COMPRESSOR_ACTUAL = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 19: performance of reciprocating compressors",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 19.9 and 19.10, question 3",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2019.pdf",
    note="Read for the isentropic efficiency, the actual volumetric efficiency with superheat and leakage, and the example.",
)
NPTEL_COMPRESSOR_L19 = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 19: performance of reciprocating compressors",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 19.1 to 19.10, question 3",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2019.pdf",
    note="Read for the compression index, the pressure ratio and the discharge temperature of equation 19.8.",
)
NPTEL_CONDENSER = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 22: condensers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 22.1 to 22.10, question 8",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2022.pdf",
    note="Read for the heat rejection ratio, the mean temperature difference and the example, which is used as a verification case.",
)
NPTEL_CONDENSER_COIL = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 22: condensers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 22.11 to 22.24 and 22.30, tables 22.2 and 22.3",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2022.pdf",
    note="Read for the areas and the heat transfer coefficient of a finned coil and of a tube bank, the pressure drop of each, and the Nusselt number of film condensation.",
)
GB_50736_COLD = _chinese(
    "GB 50736-2012 Design code for heating, ventilation and air conditioning of civil buildings (民用建筑供暖通风与空气调节设计规范)",
    2012,
    "Clauses 8.3.1 and 8.3.2 with the explanation, annex J",
    "nuantong/908efaf8.html",
    "Read for the output of air source heat pumps in winter with its corrections for temperature and defrosting, and for the size of ice storage.",
)
GB_50189_COLD = _chinese(
    "GB 50189-2015 Design standard for energy efficiency of public buildings (公共建筑节能设计标准)",
    2015,
    "Clauses 2.0.11, 4.2.12 and 4.2.13 with their explanations",
    "nuantong/d45dbcfa.html",
    "Read for the definition of SCOP and what counts in it, and for the weights and conditions of the IPLV.",
)
JGJ_158 = _chinese(
    "JGJ 158-2018 Technical standard for cool storage air conditioning (蓄能空调工程技术标准)",
    2018,
    "Clauses 3.3.1 and 3.3.11 with their explanations",
    "nuantong/b33c4226.html",
    "Read for the storage loss of ice systems and the volume of water storage.",
)
GB_50072_OLD = _chinese(
    "GB 50072-2010 Code for design of cold store (冷库设计规范)",
    2010,
    "Clauses 6.1.1 to 6.1.9",
    "nuantong/a95f01fa.html",
    "Read for the sum of the heat flows of cold rooms and its factors. The edition of 2021 replaces it and was not read.",
)
GB_50073 = _chinese(
    "GB 50073-2013 Code for design of clean room (洁净厂房设计规范)",
    2013,
    "Clauses 3.0.1 and 6.2.1 to 6.2.4 with their explanations",
    "jianzhu/8cbc75eb.html",
    "Read for the formula of the classes, the pressure steps and the two ways to find the air flow that keeps the pressure.",
)
GBT_50050 = _chinese(
    "GB/T 50050-2017 Code for design of industrial recirculating cooling water treatment (工业循环冷却水处理设计规范)",
    2017,
    "Clauses 5.0.6 and 5.0.7",
    "jipaishui/557337c8.html",
    "Read for the balance of make-up water and the factor of evaporation by air temperature. The factors were compared with table 4.8.6 of XJJ 070-2020, a standard of Xinjiang.",
)


def _tower(lecture: int, section: str, note: str) -> Source:
    return Source(
        title=f"NPTEL course 103103035, Mass Transfer Operation 1, module 6, lecture {lecture}: cooling towers",
        publisher="NPTEL (Indian Institutes of Technology)",
        license_status="method_cited",
        section=section,
        url=f"https://archive.nptel.ac.in/content/storage2/courses/103103035/module6/lec{lecture}.pdf",
        note=note,
    )


NPTEL_TOWER = _tower(
    5, "Equations 6.16 to 6.38", "Read for the operating line, the Merkel equation and transfer units."
)
NPTEL_WATER = _tower(
    7,
    "Section 6.7, equations 6.38 to 6.40; example 6.1",
    "Read for the water balance, the rule for evaporation and the example, which is used as a verification case.",
)
NPTEL_EXAMPLES = _tower(8, "Examples 6.2 and 6.3", "Read for the examples, which are used as verification cases.")
EGG_TOWER = Source(
    title="Cooling Tower Design and Optimization, EGG-GTH-5775",
    publisher="EG&G Idaho for the U.S. Department of Energy",
    year=1981,
    license_status="method_cited",
    section="Sections II and III, examples 1 to 3",
    url="https://www.osti.gov/servlets/purl/5281927",
    note="Read for the energy balance, the tower characteristic, how it changes with the ratio of water to air, and "
    "the examples, which are used as verification cases.",
)


NIST_CONTAM = Source(
    title="CONTAM User Guide and Program Documentation, version 3.4, NIST Technical Note 1887r1",
    publisher="National Institute of Standards and Technology (NIST)",
    year=2020,
    license_status="method_cited",
    section="Section 3.15 on wind, and section 8.3.3 on airflow elements: equations 18 to 21, 26 to 36 and 64 to 79",
    url="https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1887r1.pdf",
    note="Read for the power law of a crack or an opening, the orifice form, the effective leakage area and its "
    "conversion into a flow coefficient, the cracks of Clarke, the stairwell of Achakji and Tamura, the two way "
    "flow through a large opening and the wind pressure on a wall with the terrain coefficients. The table of "
    "flows of the single opening model prints the heading Δρ < 0 over both columns; the second one is Δρ > 0.",
)
LBNL_LEAKAGE = Source(
    title="Analysis of U.S. Residential Air Leakage Database, LBNL-53367",
    publisher="Lawrence Berkeley National Laboratory",
    year=2003,
    license_status="method_cited",
    section="Section 2, equations 1 to 6",
    url="https://www.osti.gov/servlets/purl/816784",
    note="Read for the power law of a pressurisation test, the effective leakage area at a reference pressure, the "
    "flow exponent of 0.65 that the report assumes when none is measured, and the normalised leakage.",
)
LBNL_INFILTRATION = Source(
    title="Infiltration in ASHRAE's Residential Ventilation Standards, LBNL-1419E",
    publisher="Lawrence Berkeley National Laboratory",
    year=2008,
    license_status="method_cited",
    section="Sections on air tightness and the infiltration model, equations 1 to 5",
    url="https://www.osti.gov/servlets/purl/943513",
    note="Read for the infiltration model of Lawrence Berkeley: the specific infiltration from the stack and wind "
    "factors, the factors of ASHRAE Standard 119 for usual houses, and the air changes from the normalised leakage.",
)
EGG_TOWER_SIZING = Source(
    title="Cooling Tower Design and Optimization, EGG-GTH-5775",
    publisher="EG&G Idaho for the U.S. Department of Energy",
    year=1981,
    license_status="method_cited",
    section="Sections II.B, II.D to II.G and III, with examples 1 to 3",
    url="https://www.osti.gov/servlets/purl/5281927",
    note="Read for the outlet air temperature and the ratio of water to air, the loading factor with the base area "
    "and the fill height, the water that is lost, the power of the pump and of the fan with one horsepower for "
    "each 8000 actual cubic feet per minute, and the characteristic curve against the ratio of water to air.",
)
JGJ_158_SYSTEM = _chinese(
    "JGJ 158-2018 Technical standard for cool storage air conditioning (蓄能空调工程技术标准)",
    2018,
    "Clauses 3.1.8, 3.3.5, 3.3.27 and 3.4.2 with their explanations",
    "nuantong/b33c4226.html",
    "Read for the storage rate, the electricity the secondary refrigerant pumps take for the cold they carry with "
    "its limit, the expansion volume of the solution of an ice system and the power of an electric heat storage "
    "boiler.",
)
GB_50787 = _chinese(
    "GB 50787-2012 Code for design of renewable energy applications in civil buildings (民用建筑太阳能空调工程技术规范)",
    2012,
    "Clauses 4.2.1 and 4.2.2",
    "jianzhu/9b6a6260dd.html",
    "Read for the heat a solar cooling system has to collect, the area of the collectors with the loss of the pipes "
    "and the tank, and the flow of the collector loop.",
)
GB_50495_OLD = _chinese(
    "GB 50495-2009 Technical code for solar heating system (太阳能供热采暖工程技术规范)",
    2009,
    "Clause 3.4.3",
    "nuantong/c9247024.html",
    "Read for the area of the collectors of a short term heating system from the solar fraction. The edition of "
    "2019 replaces it and was not read.",
)


LBNL_SUPERPOSITION = Source(
    title="Infiltration in ASHRAE's Residential Ventilation Standards, LBNL-1419E",
    publisher="Lawrence Berkeley National Laboratory",
    year=2008,
    license_status="method_cited",
    section="Sections on superposition and infiltration efficiency, equations 11 and 12, tables 1 to 3",
    url="https://www.osti.gov/servlets/purl/943513",
    note="Read for the way the report adds mechanical ventilation to infiltration: a balanced flow adds "
    "straight, an unbalanced flow and the infiltration add in quadrature, and the infiltration counts only "
    "with its efficiency. The efficiencies of the tables are for the cities and the exposure periods of the "
    "report.",
)
GBT_51350 = _chinese(
    "GB/T 51350-2019 Technical standard for nearly zero energy buildings "
    "(\u8fd1\u96f6\u80fd\u8017\u5efa\u7b51\u6280\u672f\u6807\u51c6)",
    2019,
    "Annex A, clauses A.1.5 to A.1.11 and A.3.1, A.3.2, with table A.1.11",
    "jianzhu/841615d23c.html",
    "Read for the energy use of a building brought to one figure with the conversion factors, for the share of "
    "renewable energy, and for the two saving rates of a public building. The formulas and the table were read "
    "from the pictures on that page, and the worked example of the explanation is one of the cases here.",
)
RFJ_013_ISOLATION = _chinese(
    "RFJ 013-2010 Code for design of chemical defence of civil air defence works "
    "(\u4eba\u6c11\u9632\u7a7a\u5de5\u7a0b\u9632\u5316\u8bbe\u8ba1\u89c4\u8303)",
    2010,
    "Clause 4.1.4 with tables 4.1.1 and 4.1.4",
    "xiaofang/bd3e5c9c.html",
    "Read for the time a shut work can hold out on the air inside it before the carbon dioxide reaches the "
    "level its chemical defence grade allows. The formula and the tables were read from the pictures on that "
    "page.",
)
RFJ_013_FILTER = _chinese(
    "RFJ 013-2010 Code for design of chemical defence of civil air defence works "
    "(\u4eba\u6c11\u9632\u7a7a\u5de5\u7a0b\u9632\u5316\u8bbe\u8ba1\u89c4\u8303)",
    2010,
    "Clauses 5.2.5 and 5.2.6",
    "xiaofang/bd3e5c9c.html",
    "Read for the air a work takes in through its filters: the larger of what the people need and what keeps "
    "the work above the outside pressure with the air changes of the smallest gas lock, and for the 1.2 the "
    "fan is chosen with. The formulas were read from the picture on that page.",
)
UFC_3_410_01 = Source(
    title="UFC 3-410-01 Heating, ventilating, and air conditioning systems (change 1)",
    publisher="United States Department of Defense, Whole Building Design Guide",
    year=2025,
    license_status="method_cited",
    section="Clauses 2-5.12 and 2-5.13",
    url="https://www.wbdg.org/FFC/DOD/UFC/ufc_3_410_01_2025_c1.pdf",
    note="Read for the two stages of exhaust of a vehicle maintenance area, 0.75 and 1.50 cfm per square foot, "
    "for the 1400 cfm of a vehicle exhaust inlet and the one pair of detectors every eight repair bays, and "
    "for the kitchen rules that at most 75 % of the air may be recirculated and that about 25 % of the "
    "dishwashing exhaust is taken at ceiling level.",
)
EU_1253_SEC = Source(
    title="Commission Regulation (EU) No 1253/2014 implementing Directive 2009/125/EC with regard to ecodesign "
    "requirements for ventilation units",
    publisher="European Union; text as kept by the United Kingdom on legislation.gov.uk",
    year=2014,
    license_status="method_cited",
    section="Annex II and annex VIII with table 1",
    url="https://www.legislation.gov.uk/eur/2014/1253/data.html",
    note="Read for the specific energy consumption of a residential ventilation unit, for the defaults of the "
    "three climates and of the control, the typology and the drive, and for the limits of 0 and -20 kWh/(m²·a) "
    "that a unit has to meet.",
)
EU_1254_LABEL = Source(
    title="Commission Delegated Regulation (EU) No 1254/2014 with regard to energy labelling of residential "
    "ventilation units",
    publisher="European Union; text as kept by the United Kingdom on legislation.gov.uk",
    year=2014,
    license_status="method_cited",
    section="Annex II table 1 and annex VIII",
    url="https://www.legislation.gov.uk/eur/2014/1254/data.html",
    note="Read for the classes of the specific energy consumption from A+ to G and for the yearly electricity "
    "and the yearly heating saved that go on the label.",
)
AHRI_210_240 = Source(
    title="ANSI/AHRI Standard 210/240-2023 (2020) Performance rating of unitary air-conditioning and air-source "
    "heat pump equipment",
    publisher="Air-Conditioning, Heating, and Refrigeration Institute; copy of law.resource.org",
    year=2023,
    license_status="method_cited",
    section="Clauses 6.1.3.1, 6.1.3.2, 11.2.1.1 and 11.2.2.1 with table 14",
    url="https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ahri.0210-0240.2020.2023.pdf",
    note="Read for SEER2 of a single stage system and for HSPF2 over the eighteen temperature bins of a climate "
    "region, with the load line, the capacity and power between the test points, the part load factor, the "
    "resistance heat and the defrost factor.",
)
AHRI_600 = Source(
    title="ANSI/AHRI Standard 600-2023 (I-P) Performance rating of water-source heat pumps",
    publisher="Air-Conditioning, Heating, and Refrigeration Institute; copy of law.resource.org",
    year=2023,
    license_status="method_cited",
    section="Clauses 6.3.5 to 6.3.9 with tables 9 and 10",
    url="https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ahri.0600.2023.pdf",
    note="Read for the four rating points of the integrated energy efficiency ratio of a water-source heat "
    "pump, for the power of the pump and the tower that is added at each point, for the cyclic degradation "
    "where the unit cannot turn down far enough, and for the weights of the mean.",
)
GB_50495_LOSS = _chinese(
    "GB 50495-2009 Technical code for solar heating system (\u592a\u9633\u80fd\u4f9b\u70ed\u91c7\u6696"
    "\u5de5\u7a0b\u6280\u672f\u89c4\u8303)",
    2009,
    "Annex D, clauses D.0.1 to D.0.5",
    "nuantong/c9247024.html",
    "Read for the heat a solar heating system loses from its pipes and its tank and for the share of the "
    "collected heat that this is. The formulas were read from the pictures on that page. The edition of 2019 "
    "replaces it and was not read.",
)
GB_50495_BENEFIT = _chinese(
    "GB 50495-2009 Technical code for solar heating system (\u592a\u9633\u80fd\u4f9b\u70ed\u91c7\u6696"
    "\u5de5\u7a0b\u6280\u672f\u89c4\u8303)",
    2009,
    "Annex F, clauses F.0.1 to F.0.6 with table F.0.6",
    "nuantong/c9247024.html",
    "Read for the energy a solar heating system saves in a year, for the money it saves over its life with the "
    "discount factor, for the cost of each kWh saved and for the carbon dioxide that is not given off. The "
    "formulas and the table were read from the pictures on that page. The edition of 2019 replaces it and was "
    "not read.",
)


GB_50019_SIMPLIFIED = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Annex B, clauses B.0.1 to B.0.6",
    url="https://gf.cabr-fire.com/article-35517.htm",
    note="Read for the simplified way to work the outdoor design temperatures out of the monthly and extreme values of a weather station. The formulas were read from the pictures on that page.",
)
GB_50019_STATISTICS = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Clauses 4.2.1 to 4.2.10 and 4.2.24 with their explanations, and table 4.2.10",
    url="https://gf.cabr-fire.com/article-35408.htm",
    note="Read for the rank each outdoor design parameter takes in the sorted record of a weather station, for the days and hours a year that are not guaranteed, for the least number of years, and for the hourly temperature of the summer design day.",
)
GB_50019_INFILTRATION = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Annex F, clauses F.0.1, F.0.5 and F.0.6 with tables F.0.5 and F.0.6",
    url="https://gf.cabr-fire.com/article-35522.htm",
    note="Read for the heat that warms the cold air coming in through gaps, for the air changes method and for the share of the envelope loss that the percentage method gives. The formulas and the tables were read from the pictures on that page.",
)
GB_50019_MIN_RESISTANCE = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Clause 5.1.6 with tables 5.1.6-1 to 5.1.6-6",
    url="https://gf.cabr-fire.com/article-35425.htm",
    note="Read for the smallest heat transfer resistance an envelope of a heated industrial building may have, with the correction factor, the allowed temperature drop at the inner surface and the inner film. The formulas and the tables were read from the pictures on that page.",
)
GB_50019_LOAD = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Clauses 8.2.5 to 8.2.9 with table 8.2.5",
    url="https://gf.cabr-fire.com/article-35458.htm",
    note="Read for the sol-air temperature of an industrial building, hourly and as a daily mean, for the mean temperature of a room next door, and for the hourly cooling load of walls, roofs, windows and inner walls. The formulas and the table were read from the pictures on that page.",
)
GB_50019_NATURAL = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Annex H, clauses H.0.1 to H.0.4 with tables H.0.2, H.0.3-1 and H.0.3-2 and figure H.0.3",
    url="https://gf.cabr-fire.com/article-35524.htm",
    note="Read for the air a hot workshop moves by stack effect alone, for the temperature at the outlet, for the effective heat coefficient as the product of three factors, and for the area of the inlets and the outlets. The formulas, the tables and the figure were read from the pictures on that page.",
)
GB_50019_RECEIVING_HOOD = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Clause 6.6.7",
    url="https://gf.cabr-fire.com/article-35444.htm",
    note="Read for the air a receiving hood above a hot source takes: the flow of the rising stream at the face plus the air drawn in over the enlarged face at 0.5 m/s to 0.7 m/s. The formula was read from the picture on that page.",
)
GB_50019_SPOT_COOLING = Source(
    title="GB 50019-2015 Design code for heating, ventilation and air conditioning of industrial buildings (工业建筑供暖通风与空气调节设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2015,
    license_status="method_cited",
    section="Annex J, clauses J.0.1 to J.0.4 with figure J.0.2",
    url="https://gf.cabr-fire.com/article-35525.htm",
    note="Read for an air shower over a work place: the width of the stream where it arrives, the velocity and the temperature it has to leave the outlet with, and the flow of the outlet. The formulas and the figure were read from the pictures on that page.",
)
CJJ_122_HEAT = Source(
    title="CJJ 122-2017 Technical specification for water supply and drainage of swimming pools (游泳池给水排水工程技术规程)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2017,
    license_status="method_cited",
    section="Clauses 7.2.1 to 7.2.4",
    url="https://gf.cabr-fire.com/article-45317.htm",
    note="Read for the heat a pool loses by evaporation, for the 20 % of it that stands for the pool shell, the pipes and the plant, and for the heat that warms the make-up water. The formulas were read from the pictures on that page.",
)
CJJ_122_MOISTURE = Source(
    title="CJJ 122-2017 Technical specification for water supply and drainage of swimming pools (游泳池给水排水工程技术规程)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2017,
    license_status="method_cited",
    section="Clause 9.5.2",
    url="https://gf.cabr-fire.com/article-45359.htm",
    note="Read for the moisture a pool hall has to take out: the people on the deck, the wet deck itself, the open water surface and the fresh air. The formulas were read from the pictures on that page.",
)
GB_50073_SAMPLING = Source(
    title="GB 50073-2013 Code for design of clean room (洁净厂房设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2013,
    license_status="method_cited",
    section="Annex A, clause A.3.5",
    url="https://gf.cabr-fire.com/article-17880.htm",
    note="Read for the least number of sampling points of a clean room, for the volume of each sample and for the 2 L and the one minute that every sample has to reach. The formulas were read from the pictures on that page.",
)
GB_50073_EVALUATION = Source(
    title="GB 50073-2013 Code for design of clean room (洁净厂房设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2013,
    license_status="method_cited",
    section="Annex A, clauses A.5.1 and A.5.2",
    url="https://gf.cabr-fire.com/article-17998.htm",
    note="Read for the way the counts of a clean room test are judged: with ten points or fewer the mean, the standard deviation, the standard error and the upper 95 % confidence limit, and with more than ten points the mean alone.",
)
GB_50333_SUPPLY = _chinese(
    "GB 50333-2013 Code for design of clean operating department of hospitals (医院洁净手术部建筑技术规范)",
    2013,
    "Clauses 8.2.1 and 8.2.3 with their explanations",
    "jianzhu/ef80bf1a.html",
    "Read for the supply face of an operating room, for the share of that face the clean stream really covers, "
    "and for the unevenness of the velocity over the cross section 1.2 m above the floor. The formulas were "
    "read from the pictures on that page.",
)
GB_50072_TONNAGE = Source(
    title="GB 50072-2021 Standard for design of cold store (冷库设计标准)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the "
    "China Academy of Building Research",
    year=2021,
    license_status="method_cited",
    section="Clauses 3.0.1 to 3.0.5 with table 1 of the explanation of clause 3.0.3",
    url="https://gf.cabr-fire.com/article-39158.htm",
    note="Read for the capacity a cold store counts as, from the nominal volume of each room, the share of "
    "that volume the goods take and the density of the goods. The formula and the table were read from the "
    "pictures on that page.",
)
GB_50072_CAPACITY = _chinese(
    "GB 50072-2010 Code for design of cold store (冷库设计规范)",
    2010,
    "Clauses 6.2.1, 6.2.2 and 6.2.4 with table 6.2.2",
    "jianzhu/fcfcfdb4ed.html",
    "Read for the goods a chilling room or a freezing room can work through in a day, on overhead rails or on "
    "shelf freezers. The formulas and the table were read from the pictures on that page. The edition of 2021 "
    "replaces it and was not read.",
)
GB_50072_FLOOR = Source(
    title="GB 50072-2021 Standard for design of cold store (冷库设计标准)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the "
    "China Academy of Building Research",
    year=2021,
    license_status="method_cited",
    section="Annex A, clauses A.0.1 to A.0.7",
    note="Read for the heat a ventilated floor of a cold store has to be given to keep the ground from "
    "freezing and for the air that carries it. The formulas were read from the pictures on that page.",
    url="https://gf.cabr-fire.com/article-39229.htm",
)
OSHA_SPRAY = Source(
    title="29 CFR 1910.94 Ventilation (spray finishing operations)",
    publisher="United States Occupational Safety and Health Administration; text on law.cornell.edu",
    year=2024,
    license_status="method_cited",
    section="Paragraph (c)(6) with table G-10",
    url="https://www.law.cornell.edu/cfr/text/29/1910.94",
    note="Read for the velocity that has to be kept into the openings of a spray booth and for the air that "
    "dilutes the solvent to a quarter of its lower explosive limit, with the worked example of toluene.",
)


GB_50050_BALANCE = Source(
    title="GB/T 50050-2017 Code for design of industrial recirculating cooling water treatment (工业循环冷却水处理设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2017,
    license_status="method_cited",
    section="Clause 5.0.6 with table 5.0.6, and clause 3.1.11 on article-45645",
    url="https://gf.cabr-fire.com/article-45781.htm",
    note="Read for the water an open recirculating cooling system needs: the evaporation from the tower, the blowdown and the drift, how the make-up follows from the cycles of concentration, and the evaporation coefficient against the air temperature at the tower. The formulas and the table were read from the pictures on those pages.",
)
GB_50050_SIDESTREAM = Source(
    title="GB/T 50050-2017 Code for design of industrial recirculating cooling water treatment (工业循环冷却水处理设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2017,
    license_status="method_cited",
    section="Clauses 4.0.3 and 4.0.4",
    url="https://gf.cabr-fire.com/article-45780.htm",
    note="Read for the side stream a system needs to hold a substance or the suspended solids at their limit, with the dust the tower washes out of the air and the settling coefficient of 0.2. The formulas were read from the pictures on that page.",
)
GB_50050_VOLUME = Source(
    title="GB/T 50050-2017 Code for design of industrial recirculating cooling water treatment (工业循环冷却水处理设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2017,
    license_status="method_cited",
    section="Clauses 3.2.1 to 3.2.3",
    url="https://gf.cabr-fire.com/article-45744.htm",
    note="Read for the water a recirculating cooling system holds and for the time the treatment chemicals stay in it. The formulas were read from the pictures on that page.",
)
GB_50050_DOSING = Source(
    title="GB/T 50050-2017 Code for design of industrial recirculating cooling water treatment (工业循环冷却水处理设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2017,
    license_status="method_cited",
    section="Clauses 3.3.5 to 3.3.7, and clause 3.5.6 on article-45778",
    url="https://gf.cabr-fire.com/article-45749.htm",
    note="Read for the first charge and the running dose of the scale and corrosion inhibitor, for the dose of the oxidising biocide and for the sulphuric acid that holds the alkalinity down. The formulas were read from the pictures on those pages.",
)
GB_50346_LEAK = Source(
    title="GB 50346-2011 Architectural and technical code for biosafety laboratories (生物安全实验室建筑技术规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2011,
    license_status="method_cited",
    section="Clauses 10.1.7 and 10.1.8",
    url="https://gf.cabr-fire.com/article-48225.htm",
    note="Read for the way a high efficiency filter of a biosafety laboratory is scanned for leaks: the concentration the upstream side has to reach, the counts and the transmittance that count as a leak, and the efficiency the filter has to show when it is judged by its efficiency instead.",
)
GB_21455_SEER = Source(
    title="GB 21455-2019 Minimum allowable values of the energy efficiency and energy efficiency grades for room air conditioners (房间空气调节器能效限定值及能效等级)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2019,
    license_status="method_cited",
    section="Annex A, clauses A.1 to A.4 with tables A.1 to A.4",
    url="https://gf.cabr-fire.com/article-54439.htm",
    note="Read for the seasonal energy efficiency ratio of a room air conditioner: the building load line, the capacity and the power against the outdoor temperature, the part load factor with its degradation coefficient, and the sums over the temperature bins, for a fixed speed and for a variable speed machine. The formulas were read from the pictures on that page.",
)
GB_50157_VENT = Source(
    title="GB 50157-2013 Code for design of metro (地铁设计规范)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2013,
    license_status="method_cited",
    section="Clauses 13.2.3 to 13.2.9 and 13.2.13 to 13.2.21",
    url="https://gf.cabr-fire.com/article-11693.htm",
    note="Read for the fresh air a passenger of a metro station or a running tunnel has to be given, for the carbon dioxide and the dust the air may hold, for the temperatures the air has to stay within and for the share of fresh air of the supply.",
)
JGJ_174_SYSTEM = Source(
    title="JGJ 174-2010 Technical specification for multi-connected split air conditioning system (多联机空调系统工程技术规程)",
    publisher="China; text on gf.cabr-fire.com, the standards site of the fire research institute of the China Academy of Building Research",
    year=2010,
    license_status="method_cited",
    section="Clauses 3.4.2 and 3.4.4 with their explanations",
    url="https://gf.cabr-fire.com/article-10940.htm",
    note="Read for what a multi-split system has to satisfy: the equivalent length of the refrigerant pipes, the coefficient of performance it still has to reach at full load, the height differences, and the corrections that carry the rated capacity of the outdoor unit to the design condition.",
)
AHRI_550_590 = Source(
    title="ANSI/AHRI Standard 550/590 (I-P)-2023 Performance rating of water-chilling and heat pump "
    "water-heating packages using the vapor compression cycle",
    publisher="Air-Conditioning, Heating, and Refrigeration Institute; free text of the publisher",
    year=2023,
    license_status="method_cited",
    section="Clause 5.4.3 with equations 22 to 31 and table 6",
    url="https://www.ahrinet.org/system/files/2023-06/ANSI%20AHRI%20Standard%20550%20590-2023%20%28I-P%29.pdf",
    note="Read for the part load efficiency of a chiller: the weights of the four load points, the condenser "
    "temperatures each point is run at, the way a machine that cannot unload that far is handled, and what "
    "separates the non-standard rating from the integrated one.",
)
APMV_PAPER = Source(
    title="Zhang, Yao and Li, An improved approach for solving the adaptive coefficient in the aPMV index, "
    "Building and Environment 256 (2024) 111481",
    publisher="Elsevier; author copy on the mirror of the repository of the University of Reading",
    year=2024,
    license_status="method_cited",
    section="Section 2.1 with table 1",
    url="https://reading-clone.eprints-hosting.org/116593/1/aPMV%20calculation-R2%20Cent%20AUR.pdf",
    note="Read for the adaptive predicted mean vote of GB/T 50785-2012, aPMV = PMV/(1 + lambda*PMV), and for "
    "the adaptive coefficients that standard gives for the climate zones of China and for two kinds of "
    "building. The standard itself was not read; the paper quotes its coefficients.",
)


def own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


def degrees(name: str, description: str, symbol: str, low: float, high: float, **kwargs) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, hard_min=low, hard_max=high, **kwargs)


def missing(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("missing_input", f"{calc_id}: {text}", hint=hint)


def saturated_enthalpy(t: float, pressure: float) -> float:
    return enthalpy(t, saturated_humidity(t, pressure))


def saturation_from_enthalpy(h: float, pressure: float) -> float:
    """Temperature of saturated air with this enthalpy."""
    return bisect(lambda t: saturated_enthalpy(t, pressure) - h, -50.0, 90.0)


def coil_dew_point(t1: float, w1: float, t2: float, w2: float, pressure: float) -> float | None:
    """Where the line from state 1 through the cooler state 2 meets the saturation curve; None if it misses it."""
    slope = (w1 - w2) / (t1 - t2)

    def gap(t: float) -> float:
        return saturated_humidity(t, pressure) - (w1 - slope * (t1 - t))

    if slope <= 1e-12:
        return condensation_temperature(pressure * w1 / (MOLAR_RATIO + w1))
    low, high = -60.0, t1
    for _ in range(200):  # the gap is convex: find its least value
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if gap(a) < gap(b):
            high = b
        else:
            low = a
    foot = 0.5 * (low + high)
    if gap(foot) > 0.0:
        return None
    return bisect(gap, foot, t1)


WATER = 4187.0  # J/(kg·K), heating water


def excess_temperature(flow: float, back: float, room: float, mean: str) -> float:
    """Excess temperature of a radiator: arithmetic or logarithmic mean over the room."""
    a, b = flow - room, back - room
    if mean == "arithmetic":
        return 0.5 * (a + b)
    if b <= 0.0:
        return 0.0
    if abs(a - b) < 1e-9 * a:
        return a
    return (a - b) / math.log(a / b)


GRAVITY = 9.80665  # m/s²


def air_density(t: float, pressure: float) -> float:
    """Density of dry air in kg/m³ at t in °C and the pressure in kPa."""
    return 1000.0 * pressure / (287.05 * (t + ZERO))


def two_openings(low: float, high: float, discharge: float, rho_low: float, rho_high: float, drive: float) -> float:
    """Mass flow in kg/s through two openings in series that share the pressure difference drive in Pa."""
    resistance = 1.0 / (2.0 * rho_low * (discharge * low) ** 2) + 1.0 / (2.0 * rho_high * (discharge * high) ** 2)
    return math.sqrt(drive / resistance)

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
NPTEL_CONDENSER = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 22: condensers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 22.1 to 22.10, question 8",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2022.pdf",
    note="Read for the heat rejection ratio, the mean temperature difference and the example, which is used as a verification case.",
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
NPTEL_CONDENSER = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 22: condensers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 22.1 to 22.10, question 8",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2022.pdf",
    note="Read for the heat rejection ratio, the mean temperature difference and the example, which is used as a verification case.",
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
NPTEL_CONDENSER = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 22: condensers",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 22.1 to 22.10, question 8",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2022.pdf",
    note="Read for the heat rejection ratio, the mean temperature difference and the example, which is used as a verification case.",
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

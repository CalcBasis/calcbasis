"""Shared inputs, sources and relations of the process vessel and equipment sizing calculations.

Units inside the formulas: SI (m, s, kg, Pa) after conversion from the declared units: flow m³/h, dynamic
viscosity mPa·s, droplet and particle size µm, density kg/m³.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

G = 9.80665

FLUIDS = "https://github.com/CalebBell/fluids"
DRAG_CORRELATION = Source(
    title="Clift and Gauvin (1970) drag coefficient of a smooth sphere, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.drag, function Clift_Gauvin",
    url=FLUIDS,
    note="Read in the library documentation, which gives a range up to a Reynolds number of 200,000. The original "
    "paper was not read. The same documentation quotes example 7-1 of the GPSA handbook, used as a verification case.",
)
FLAGAN = Source(
    title="Fundamentals of Air Pollution Engineering",
    publisher="R. C. Flagan and J. H. Seinfeld; California Institute of Technology",
    year=1988,
    license_status="method_cited",
    section="Sections 5.1 and 5.3.4: drag coefficient and settling of a sphere outside Stokes' law",
    url="https://authors.library.caltech.edu/25069/1/AirPollution88.pdf",
    note="Read for the force balance on a settling sphere and the limits of Stokes' law.",
)
SEPARATOR_K = Source(
    title="York demister K values as a function of pressure, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.separator, functions K_separator_demister_York and v_Souders_Brown",
    url=FLUIDS,
    note="Read in the library documentation, which cites Svrcek and Monnery, Design two-phase separators within "
    "the right limits (Chemical Engineering Progress, October 1993). That paper was not read.",
)
PETROWIKI = Source(
    title="PEH: Oil and Gas Separators (Petroleum Engineering Handbook, online)",
    publisher="Society of Petroleum Engineers, PetroWiki",
    license_status="method_cited",
    url="https://petrowiki.spe.org/PEH:Oil_and_Gas_Separators",
    note="Read for the guide values in the text: K about 0.1 m/s for mesh pads and 0.15 to 0.25 m/s for vane packs, "
    "inlet momentum about 1,000 Pa for a plain pipe and 9 kPa for vane inlets.",
)
DECANTER_LECTURE = Source(
    title="Lecture on the design of decanters (liquid-liquid separators)",
    publisher="Al-Mustaqbal University",
    year=2024,
    license_status="method_cited",
    section="Vertical and horizontal decanter, two worked examples",
    url="https://uomus.edu.iq/img/lectures21/MUCLecture_2024_4232530.pdf",
    note="Read for the method (150 µm droplets, at most 4 mm/s, dispersion band of 10 % of the height) and the "
    "worked numbers. The lecture rounds the settling velocity to 1.2 mm/s.",
)
ZWIETERING = Source(
    title="Just-suspended speed after Zwietering (1958), as restated in later open papers and reports",
    publisher="Savannah River Site (sti.srs.gov, tr2004153); University of Alberta (mixed slurries with A310 impellers)",
    license_status="method_cited",
    url="https://sti.srs.gov/fulltext/tr2004153/tr2004153.pdf",
    note="Both were read for the exponents. X as mass of solids per 100 mass of liquid follows the Alberta paper "
    "(https://sites.ualberta.ca/~jos/pbl/ces79p163pdf). The report gives 5 to 7 as typical values of S. The paper of "
    "1958 was not read.",
)
POWER_NUMBERS = Source(
    title="Savannah River Site report on tank mixing (tr2004153), equation 2 and table 1",
    publisher="Savannah River Site",
    license_status="method_cited",
    url="https://sti.srs.gov/fulltext/tr2004153/tr2004153.pdf",
    note="Read for the definition of the power number and its turbulent values: fluid foil 0.3, propeller 0.6, "
    "pitched blade turbine 1.27, flat blade impeller 4.0, flat blade disc impeller 5.0.",
)
GRENVILLE = Source(
    title="Presentation on impeller power and flow by R. Grenville",
    publisher="Institution of Chemical Engineers",
    license_status="method_cited",
    url="https://www.icheme.org/media/9459/richard-grenville.pdf",
    note="Read for the definitions of power, torque and flow number, for Fl = 0.77·Po^0.33 of axial impellers and "
    "for Fl = 0.63 of Rushton turbines.",
)
SCALE_UP_GUIDE = Source(
    title="Mixing, agitation and agitator scale-up (study guide)",
    publisher="OpenExamPrep",
    license_status="method_cited",
    url="https://open-exam-prep.com/study-guides/pe-chemical/advanced-fluid-dynamics/mixing-agitation-scaleup",
    note="Read for the scale-up rules and its worked examples, which are used as verification cases.",
)
CYCLONE_SLIDES = Source(
    title="Cyclones (lecture slides on the Lapple method)",
    publisher="SlideShare",
    license_status="method_cited",
    url="https://www.slideshare.net/slideshow/cyclones-47222507/47222507",
    note="Read for the effective turns, the cut diameter, the grade efficiency, the proportions of standard cyclones "
    "and the worked example (D = 1 m, 150 m³/min, cut diameter 5.79 µm).",
)
CYCLONE_GUIDE = Source(
    title="Cyclone design after Leith and Licht, with the table of standard proportions",
    publisher="PowderProcess.net",
    license_status="method_cited",
    url="https://powderprocess.net/Equipments%20html/Cyclone_Design_Leith_Licht.html",
    note="Read for the proportions of standard cyclones and for the pressure drop with 16·a·b/D_e² inlet velocity heads.",
)
CYCLONE_VELOCITY = Source(
    title="Velocity effects on operating parameters of series cyclones",
    publisher="M. N. Gillum and S. E. Hughs, US Department of Agriculture; Transactions of the ASAE",
    year=1983,
    license_status="method_cited",
    url="https://gaftp.epa.gov/ap42/ch09/s07/reference/bref11_c09s07_ch2_1996.pdf",
    note="Read for the inlet velocity of 15.2 m/s, called the industry standard. The lecture slides use 20 m/s.",
)
ERGUN = Source(
    title="Ergun (1952) equation, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.packed_bed, function Ergun",
    url=FLUIDS,
    note="Read in the library documentation, whose example is used as a cross-check. The paper of 1952 was not read.",
)
WEN_YU = Source(
    title="Determination and correlation of hydrodynamic variables in a three-phase fluidized bed (ORNL/MIT-219)",
    publisher="Oak Ridge National Laboratory",
    year=1975,
    license_status="method_cited",
    section="Equation 10, after Wen and Yu (1966)",
    url="https://www.osti.gov/servlets/purl/7358606",
    note="Read for the constants 33.7 and 0.0408.",
)
FLUIDIZATION_TEST = Source(
    title="Minimum fluidization velocity of lightweight aggregate, measured and calculated",
    publisher="Annals of Faculty Engineering Hunedoara",
    year=2015,
    license_status="method_cited",
    section="Tables 1 to 3",
    url="https://annals.fih.upt.ro/pdf-full/2015/ANNALS-2015-1-38.pdf",
    note="Read for measured velocities and those after Wen and Yu; the measured ones are 7 to 13 % lower.",
)
NPTEL_DROPS = Source(
    title="NPTEL lecture on settling of drops (course 103103033), Module 5, Lecture 3",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 5.3.1 and 5.3.2: rigid sphere and Hadamard-Rybczynski",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103033/module5/lecture3.pdf",
    note="Read for the relation and for the remark that small drops settle like rigid spheres.",
)
CYCLONE_REVIEW = Source(
    title="Cyclone performance and optimization, twelfth quarterly report (DOE/PC/79922-T5)",
    publisher="US Department of Energy",
    year=1990,
    license_status="method_cited",
    section="Tables 3 and 4: pressure drop models compared with tests on 98 cyclone designs",
    url="https://www.osti.gov/servlets/purl/6273743",
    note="Read for the scatter of the Shepherd-Lapple model.",
)
EXPANSION_TANK = Source(
    title="Expansion tank worksheet (Mathcad 11.2)",
    publisher="PTC user community",
    license_status="method_cited",
    url="https://www.ptcusercommunity.com/sejnu66972/attachments/sejnu66972/PTCMathcad/176180/1/"
    "11.2%20Expansion%20Tank.pdf",
    note="Its equations could not be read; its numbers for both kinds of tank are used as verification cases and "
    "agree with the relations derived here. The standards ASHRAE and EN 12828 were not read.",
)
NPTEL_TRAY = Source(
    title="NPTEL course 103103027, Module 7: process design of mass transfer columns",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 7.1 to 7.14 and the acetone-water design example",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod7.pdf",
    note="Read for the equations of sieve trays and the numbers of the example, which are used as verification "
    "cases. The charts for the capacity factor, the orifice coefficient and the weep constant are inputs "
    "here.",
)
TRIESTE = Source(
    title="Staged column design (lecture slides 09)",
    publisher="University of Trieste",
    license_status="method_cited",
    section="Overall efficiency, height and general criteria of tray columns",
    url="https://moodle2.units.it/pluginfile.php/395399/mod_resource/content/1/09_StagedColumnDesign.pdf",
    note="Read for the height Z = (N - 1)·H plus the spaces at both ends, for the flow parameter and for the "
    "efficiency example (0.480 gives 0.59 on O'Connell's chart).",
)
OCONNELL = Source(
    title="A new model for distillation tray efficiency, with the correlation of O'Connell (1946) as equation 13",
    publisher="AIDIC, Chemical Engineering Transactions 69",
    year=2018,
    license_status="method_cited",
    section="Equation 13",
    url="https://www.aidic.it/cet/18/69/116.pdf",
    note="Read for the constants 0.503 and -0.226 and for the comparison with sieve tray data: 17 % low on "
    "average, 20 % mean absolute deviation. The paper of 1946 was not read.",
)
SHORTCUT = Source(
    title="Shortcut distillation (Fenske, Underwood, Gilliland and Kirkbride), engineering reference",
    publisher="CheCalc",
    license_status="method_cited",
    url="https://checalc.com/shortcut_distillation.html",
    note="Read for the four relations with the constants of the Gilliland fit and the exponent 0.206 of "
    "Kirkbride. The constants of the fit agree with a paper of King Saud University that cites Molokanov "
    "et al. (1972).",
)
WANKAT = Source(
    title="Separation Process Engineering, 5th edition, chapter 7 (excerpt online), examples 7-1 and 7-2",
    publisher="P. C. Wankat; Pearson, InformIT",
    license_status="method_cited",
    section="Sections 7.1 and 7.2",
    url="https://www.informit.com/articles/article.aspx?p=3167983&seqNum=3",
    note="Read for the examples with benzene, toluene and cumene, which are used as verification cases. The "
    "equations are images there and were not read.",
)
KREMSER = Source(
    title="NPTEL course 103103035, Module 4, Lecture 4: number of ideal stages, Kremser equations",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Equations 4.33 to 4.37 and example 4.2",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module4/lec4.pdf",
    note="Read for absorption and stripping with straight equilibrium and operating lines. The example gives "
    "7.75 ideal stages.",
)
EPA_ABSORBER = Source(
    title="EPA Air Pollution Control Cost Manual, Section 5.2, Chapter 1: Wet scrubbers for acid gas",
    publisher="US Environmental Protection Agency",
    license_status="method_cited",
    section="Equations 1.24 to 1.28 and the example problem in Section 1.6",
    url="https://www.epa.gov/sites/default/files/2020-11/documents/cs5-2ch1.pdf",
    note="Read for the least wetting rates 0.85 and 1.3 ft²/h, for the height of packing as number times "
    "height of the transfer units, and for the numbers of the example.",
)
STICHLMAIR = Source(
    title="Stichlmair, Bravo and Fair (1989) model of packed columns, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.packed_tower, functions Stichlmair_dry, Stichlmair_wet and Stichlmair_flood",
    url=FLUIDS,
    note="Read in the library documentation, whose example matches the one of the paper. The paper was not read.",
)
ROBBINS = Source(
    title="Robbins (1991) pressure drop of packed columns, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.packed_tower, function Robbins",
    url=FLUIDS,
    note="Read in the library documentation, whose example is used as a cross-check. The paper was not read; "
    "the documentation gives no limits of validity.",
)
MESH_PAD = Source(
    title="El-Dessouky et al. (2000) correlations of wire mesh mist eliminators, as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.packed_tower, functions dP_demister_wet_ElDessouky and separation_demister_ElDessouky",
    url=FLUIDS,
    note="Read in the library documentation with the range of the tests. The paper was not read.",
)
BLENDING = Source(
    title="Blend time, helical ribbon and static mixer relations of the Handbook of Industrial Mixing (2004), as documented in the fluids library",
    publisher="C. Bell and contributors (open source, MIT licence)",
    license_status="open_license",
    section="fluids.mixing, functions agitator_time_homogeneous, Kp_helical_ribbon_Rieger, time_helical_ribbon_Grenville and COV_motionless_mixer, and the table StatixMixers",
    url=FLUIDS,
    note="Read in the library documentation and source, whose examples are used as cross-checks. The handbook "
    "was not read.",
)
HOLDICH_SETTLING = Source(
    title="Fundamentals of Particle Technology, chapter 6: hindered systems and rheology",
    publisher="R. G. Holdich; particles.org.uk",
    year=2002,
    license_status="method_cited",
    section="Equation 6.1 with the table of exponents after Richardson and Zaki",
    url="https://particles.org.uk/particle_technology_book/chapter_6.pdf",
    note="Read for the exponents and their ranges of the Reynolds number, with the terms for a narrow vessel.",
)
HOLDICH_FILTRATION = Source(
    title="Fundamentals of Particle Technology, chapter 4: filtration of liquids",
    publisher="R. G. Holdich; particles.org.uk",
    year=2002,
    license_status="method_cited",
    section="Equations 4.11, 4.18 and 4.19",
    url="https://particles.org.uk/particle_technology_book/chapter_4.pdf",
    note="Read for the general filtration equation, its integral at constant pressure and the power law of "
    "compressible cakes.",
)
HOLDICH_CENTRIFUGE = Source(
    title="Fundamentals of Particle Technology, chapter 8: centrifugal separation",
    publisher="R. G. Holdich; particles.org.uk",
    year=2002,
    license_status="method_cited",
    section="Equations 8.8 to 8.10",
    url="https://www.particles.org.uk/particle_technology_book/chapter_8.pdf",
    note="Read for the sigma of a tubular bowl and of the process. The relation was derived again from the "
    "settling path.",
)
DISC_STACK = Source(
    title="Separation processes for biochemical products (course 10.445), lecture 4: centrifugation",
    publisher="MIT OpenCourseWare",
    year=2005,
    license_status="method_cited",
    section="Throughput of a disc stack centrifuge",
    url="https://mitocw.ups.edu.ec/courses/chemical-engineering/10-445-separation-processes-for-biochemical-products-summer-2005/lecture-notes/lecture_4.pdf",
    note="Read for the projected area of the discs, integrated from the inner to the outer radius.",
)
FLASH_TANK = Source(
    title="Technical Bulletin, October 2023: Steam flash tanks",
    publisher="National Institutes of Health, Office of Research Facilities",
    year=2023,
    license_status="public_domain",
    url="https://orf.od.nih.gov/TechnicalResources/Documents/Technical%20Bulletins/23TB/Steam%20Flash%20Tanks%20-%20October%202023%20Technical%20Bulletin_508.pdf",
    note="Read for the velocities: 10 ft/s of flash steam in the tank and 60 ft/s in the steam outlet.",
)
KLA = Source(
    title="Mass transfer and power characteristics of stirred tanks with Rushton impellers (paper with the correlations of Van't Riet as equations 3 and 4)",
    publisher="Chemical and Biochemical Engineering Quarterly, Hrcak",
    license_status="method_cited",
    section="Equations 3 and 4",
    url="https://hrcak.srce.hr/file/149663",
    note="Read for the constants 0.026, 0.4, 0.5 (water) and 0.002, 0.7, 0.2 (electrolyte solutions). The "
    "first set agrees with the source code of the biosteam library. The paper of Van't Riet (1979) was "
    "not read.",
)
AGITATION_SCALE = Source(
    title="Take mixing to the max",
    publisher="Chemical Processing",
    license_status="method_cited",
    section="Agitation scale from 1 to 10",
    url="https://www.chemicalprocessing.com/home/article/11379185/take-mixing-to-the-max",
    note="Read for the scale: pumping rate over the cross-section of the tank in ft/min, divided by 6, and for "
    "the words that describe the levels.",
)
JET_MIXING = Source(
    title="Effect of Jet Nozzle Position on Mixing Time in Large Tanks (preprint 202306.0185)",
    publisher="Preprints.org; published in Processes 11 (2023) 2200",
    year=2023,
    license_status="open_license",
    section="Equations 2 and 10",
    url="https://www.preprints.org/manuscript/202306.0185/v1",
    note="Read for the circulation model of Grenville and Tilton with the constants 9.34 and 13.8 and its "
    "range 0.4 to 1 of liquid height over diameter. Their papers were not read.",
)
JET_RECIRCULATION = Source(
    title="Control of the mixing time in vessels agitated by submerged recirculating jets",
    publisher="Royal Society Open Science",
    year=2018,
    license_status="open_license",
    section="Equation 1.2",
    url="https://pmc.ncbi.nlm.nih.gov/articles/PMC5792894/",
    note="Read for the relation of Fossett and Prosser (1949) with the constant 9.",
)
CYCLONE_RATIOS = Source(
    title="Cyclones (lecture slides), table of standard cyclone proportions",
    publisher="SlideShare",
    license_status="method_cited",
    section="Table of the proportions after Stairmand (1951), Swift (1969) and Lapple (1951)",
    url="https://www.slideshare.net/slideshow/cyclones-47222507/47222507",
    note="Read for the proportions of the six standard cyclones. The papers named there were not read.",
)
CYCLONE_RATIOS_2 = Source(
    title="Chapter on industrial cyclone separators, table 1",
    publisher="IntechOpen",
    license_status="open_license",
    section="Table 1",
    url="https://www.intechopen.com/chapters/6738",
    note="Second source, read for the high efficiency proportions of Stairmand, which agree.",
)
HYDROCYCLONE = Source(
    title="The sizing and selection of hydrocyclones",
    publisher="R. A. Arterburn; copy at 911metallurgist.com",
    license_status="method_cited",
    section="Equations 2 to 6",
    url="https://www.911metallurgist.com/blog/wp-content/uploads/2015/10/SIZING-AND-SELECTION-OF-HYDROCYCLONES.pdf",
    note="Read for the base cut size, the three corrections and the example, whose printed factors 1.1 and "
    "0.93 follow from the equations.",
)
HYDROCYCLONE_FLOW = Source(
    title="NPTEL course 103103027, Module 5, Lecture 5: hydrocyclones",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103027/pdf/mod5.pdf",
    note="Read for the capacity of a standard cyclone, 0.0094 m³/h for 1 kPa and 1 cm.",
)
THICKENER = Source(
    title="Settling tank capacity calculations",
    publisher="911 Metallurgist",
    license_status="method_cited",
    section="Area formula and the example of the Tigre pulp",
    url="https://www.911metallurgist.com/blog/settling-tank-capacity-calculations/",
    note="Read for the area by the method of Coe and Clevenger. The example, 14:1 thickened to 2.3:1 at 0.78 "
    "ft/h, is used as a cross-check.",
)
EBCT = Source(
    title="Granular activated carbon (GAC) fact sheet",
    publisher="Water Quality Association",
    year=2016,
    license_status="method_cited",
    section="Empty bed contact time",
    url="https://wqa.org/wp-content/uploads/2022/09/2016_GAC.pdf",
    note="Read for the definition with its example (1 ft³ at 2.5 US gal/min gives 3 min) and for the usual "
    "times and surface flows.",
)
MIST_ELIMINATORS = Source(
    title="Mesh and vane mist eliminators: engineering design manual (MeshVaneSM)",
    publisher="AMACS",
    license_status="method_cited",
    section="Table 2 and the sizing example",
    url="https://amacs.com/wp-content/uploads/2012/09/MeshVaneSM.pdf",
    note="Read for the design values 0.35 and 0.42 ft/s (mesh), 0.50 and 0.65 ft/s (vanes), 1.0 ft/s (double- "
    "pocket vanes), the working range of 30 to 110 per cent and the example with 48.8 square feet.",
)
FLARE_DRUM = Source(
    title="Flare knockout drum sizing: design guide",
    publisher="EPCLand",
    license_status="method_cited",
    section="Design criteria",
    url="https://epcland.com/flare-knockout-drum-sizing-design-guide/",
    note="Read for the usual droplet size of 300 to 600 micrometres and the liquid of 20 to 30 minutes, which "
    "it attributes to API 521. API 521 itself was not read.",
)
OIL_SEPARATOR = Source(
    title="Survey of oil-water separators (report 38606), section 2.1 on conventional separators",
    publisher="Pollution Prevention Infohouse",
    license_status="method_cited",
    section="Equations 1 to 7, figure 4 and the example",
    url="https://p2infohouse.org/ref/39/38606.pdf",
    note="Read for the design rules of the American Petroleum Institute that it restates: 150 micrometres, 15 "
    "times the rise velocity or 3 ft/min, 160 square feet per channel, the limits of width and depth and "
    "the factor F at five points.",
)
PLATE_SEPARATOR = Source(
    title="Oil-water separator sizing reference (BMP T5.110, coalescing plate separators)",
    publisher="City of Spokane",
    license_status="method_cited",
    section="Equations 5.22 and 5.23",
    url="https://static.spokanecity.org/documents/publicworks/wastewater/business/fats-oils-and-grease/oil-water-separator-sizing-reference.pdf",
    note="Read for the projected plate area, the droplet of 60 micrometres, the angle of 45 to 60 degrees, the "
    "least spacing of 0.75 in and the laminar flow below a Reynolds number of 500.",
)
DISTRIBUTOR = Source(
    title="Chemical design optimization: achieve good packed tower efficiency",
    publisher="Chemical Processing",
    year=2008,
    license_status="method_cited",
    section="Pour points and orifices",
    url="https://www.chemicalprocessing.com/processing-equipment/design-simulation/article/11374508/chemical-design-optimization-achieve-good-packed-tower-efficiency-chemical-processing",
    note="Read for 4 to 10 pour points per square foot, the orifice coefficient 0.707 of punched holes, the "
    "least depth of 2 in and the effect of a wave of a quarter inch.",
)
MIXING_GUIDE = Source(
    title="Mastering mixing fundamentals",
    publisher="Hayward Gordon; copy at SlideShare",
    license_status="method_cited",
    section="Impeller position, power numbers and baffles",
    url="https://www.slideshare.net/slideshow/5f0fb1ab557f5a798e0edaadmastering-mixing-fundamentals-1pdf/260144991",
    note="Read for the clearances, the highest liquid for one and two impellers, the power numbers 1.62, 3.60 "
    "and 4.75, four baffles and their gap of one sixth of the width.",
)
BAGHOUSE = Source(
    title="EPA air pollution control cost manual, section 6, chapter 1: baghouses and filters (EPA/452/B-02-001)",
    publisher="U.S. Environmental Protection Agency",
    year=2002,
    license_status="public_domain",
    section="Equation 1.11, table 1.4 and section 1.6",
    url="https://www.epa.gov/sites/default/files/2020-10/documents/cs6ch1.pdf",
    note="Read for the factor method of pulse-jet filters with its five constants and limits. The place of the "
    "constants was confirmed with the example, 4.69 ft/min.",
)
DEAERATOR = Source(
    title="Pressurised deaerators",
    publisher="Spirax Sarco",
    license_status="method_cited",
    section="Example 3.21.1 and the notes on venting and storage",
    url="https://www.spiraxsarco.com/learn-about-steam/the-boiler-house/pressurised-deaerators",
    note="Read for the vent of 0.5 to 2 kg per 1000 kg of capacity, the storage of 10 to 20 minutes and the "
    "example with 334 kg/h of steam.",
)
RETENTION = Source(
    title="Fundamentals of separation of gases, liquids, and solids",
    publisher="Laurance Reid Gas Conditioning Conference, University of Oklahoma",
    year=2018,
    license_status="method_cited",
    section="Table 5, typical retention times",
    url="https://ou.edu/content/dam/pacs/laurance-reid/documents/general/fundamentals_2018_for_website.pdf",
    note="Read for the usual retention times by service. The table names no source of its own.",
)
VERTICAL_HEIGHTS = Source(
    title="Fundamentals of separation of gases, liquids, and solids",
    publisher="Laurance Reid Gas Conditioning Conference, University of Oklahoma",
    year=2018,
    license_status="method_cited",
    section="Separator sizing methods, equations 22 to 35 and example 1",
    url="https://ou.edu/content/dam/pacs/laurance-reid/documents/general/fundamentals_2018_for_website.pdf",
    note="Read for the height rules that it attributes to the GPSA data book and to Svrcek and Monnery, and "
    "for the example with 68.09 in, 7.4 ft and 6.6 ft. The data book and the article were not read.",
)
VERTICAL_CLEARANCES = Source(
    title="Computer program enhances guidelines for gas-liquid separator designs",
    publisher="Oil & Gas Journal",
    license_status="method_cited",
    section="Rules for vertical separators",
    url="https://www.ogj.com/home/article/17222980/computer-program-enhances-guidelines-for-gasliquid-separator-designs",
    note="Read for the clearances above and below the feed nozzle and for the range of 3 to 5 for the height "
    "over the diameter.",
)
RATIO_LINES = Source(
    title="BioSTEAM 2.56.2, source code of the flash unit",
    publisher="BioSTEAM Development Group",
    year=2023,
    license_status="method_cited",
    section="Flash, horizontal and vertical vessel design",
    url="https://pypi.org/project/biosteam/2.56.2/",
    note="Read for the ratio of length to diameter as a function of the pressure and for the heights with and "
    "without a mist eliminator. The code names Chemical Engineering Progress, October 1993, as its "
    "source, which was not read.",
)
RATIO_BANDS = Source(
    title="Vertical vapor-liquid separator",
    publisher="SlideShare",
    license_status="method_cited",
    section="Length to diameter ratio by vessel pressure",
    url="https://www.slideshare.net/slideshow/vertical-vapor-liquid-separator/230186692",
    note="Read for 2.5 below 17 barg, 3 to 4 up to 35 barg and 4 to 6 above, which agrees with the ranges used here.",
)
INLET_DEVICES = Source(
    title="NeqSim documentation: enhanced separator entrainment modeling",
    publisher="Equinor",
    license_status="method_cited",
    section="Stage 3, inlet devices",
    url="https://equinor.github.io/neqsim/process/equipment/separator-entrainment-modeling",
    note="Read for the greatest momentum of each device. It refers to Bothamley, Gas/liquid separators: "
    "quantifying separation performance (2013), whose table could not be read.",
)
PLATE_HEIGHT = Source(
    title="Determining packing height with accuracy",
    publisher="Chemical Engineering",
    license_status="method_cited",
    section="Equations 14 to 20, table 1 and example 1",
    url="https://www.chemengonline.com/determining-packing-height-with-accuracy/",
    note="Read for the relation of transfer units and ideal stages, table 1 and the example with a slope ratio "
    "of 0.2 and a bed of 90 in.",
)
DROP_SIZE = Source(
    title="Analysis of immiscible liquid-liquid mixing in stirred tanks by electrical resistance tomography (preprint)",
    publisher="Maluta, Montante and Paglianti, University of Bologna",
    year=2020,
    license_status="method_cited",
    section="Equation 9 and the test at 500 rpm",
    url="https://cris.unibo.it/bitstream/11585/776754.2/2/11585-776754_maluta_preprint.pdf",
    note="Read for the formula with 0.053, which it takes from Leng and Calabrese, the scatter of a factor of "
    "2, and the 72 micrometres calculated and 47.6 micrometres measured.",
)
AGITATOR_CODE = Source(
    title="IS 9522: Code of practice for agitator equipment",
    publisher="Bureau of Indian Standards; copy at Public.Resource.Org",
    year=1980,
    license_status="method_cited",
    section="Clauses 8.2 and 10.2",
    url="https://law.resource.org/pub/in/bis/S08/is.9522.1980.pdf",
    note="Read for the losses of gland and drive, the starting torque of 2.5 times the rated one and the "
    "jammed impeller at 75 per cent of the blade.",
)
ENTRAINMENT_INCEPTION = Source(
    title="Review of entrainment phenomena and application to vertical two-phase countercurrent flooding",
    publisher="Electric Power Research Institute; copy at OSTI",
    license_status="method_cited",
    section="Equations 2-1 to 2-12, criteria of Ishii and Grolmes",
    url="https://www.osti.gov/servlets/purl/5378707",
    note="Read in the scanned pages for the criteria and their regimes. A second report "
    "(https://www.osti.gov/servlets/purl/7317608) gives the same constants 11.78 and 1.35. The paper of "
    "Ishii and Grolmes was not read.",
)
GAS_COALESCER = Source(
    title="High performance liquid/gas coalescers for compressor protection (GDS116)",
    publisher="Pall Corporation",
    license_status="method_cited",
    section="Media velocity and annular velocity",
    url="https://www.pall.com/content/dam/pall/oil-gas/literature-library/non-gated/GDS116.pdf",
    note="Read for the two velocities, the annular area and the factor of 3.1 of the treated cartridge of this maker.",
)
REENTRAINMENT = Source(
    title="Fundamentals of gas-liquid separation with a focus on gas processing",
    publisher="FTC Filters",
    year=2023,
    license_status="method_cited",
    section="Forces on a coalesced droplet",
    url="https://ftcfilters.com/wp-content/uploads/Gas-Liquid_Technical-Report_6.23.23.pdf",
    note="Read for the balance of drag and weight that limits the annular velocity.",
)
LIQUIDS_GUIDE = Source(
    title="EFRC guidelines: how to avoid liquid problems in reciprocating compressor systems, version 3",
    publisher="European Forum Reciprocating Compressors",
    year=2018,
    license_status="method_cited",
    section="Section 4.3, table 2, section 4.4.5 and annex I",
    url="https://www.recip.org/wp-content/uploads/2020/04/EFRC-Guidelines-for-Liquids-Version-3-August-2018.pdf",
    note="Read for the K values, the pulsating flow, heights, hold-up times and the example of annex I with "
    "3.04 per cent, 3.85 m/s and 7.34 m/s. The square root over the speed of sound was confirmed with "
    "that example. API 618, which it quotes, was not read.",
)
PULSATION_GUIDE = Source(
    title="Pulsation analysis fundamentals: reciprocating compressors",
    publisher="MidstreamCalculator",
    license_status="method_cited",
    section="Bottle volume and allowable pulsation",
    url="https://midstreamcalculator.com/engineering/compressors/recip-pulsation-fundamentals.html",
    note="Read for the bottle volume as a multiple of the swept volume by service, called a rule of thumb "
    "there, and for the limit at the cylinder flange, the lesser of 7 per cent and three times the "
    "pressure ratio.",
)
STEAM_DRUM = Source(
    title="Free HRSG design tutorial: designing the steam separation drums",
    publisher="Esteem Projects",
    license_status="method_cited",
    section="Vapour velocity, hold-up, chevron scrubbers and centrifugal separators",
    url="https://www.esteemprojects.com/library/HRSG-Design/page8_2.html",
    note="Read for the constants 0.65 ft/s and 1080 ft/h, the hold-up of two minutes and the split of the "
    "steam over both sides of each outlet. The page asks for a check by a specialist.",
)
HOLDUP_RULES = Source(
    title="Solutions for R&D to design, June 2015",
    publisher="PreFEED Corporation",
    year=2015,
    license_status="method_cited",
    section="Heuristics for drums",
    url="https://www.prefeed.com/common/pdf/1507E.pdf",
    note="Read for 5 minutes in a reflux drum that is half full and for a length of 2.5 to 5 diameters, "
    "usually 3. Course slides of the Colorado School of Mines give the same 5 minutes on product plus "
    "reflux.",
)
FIBRE_COALESCER = Source(
    title="Liquid-liquid coalescer design manual",
    publisher="ACS Separations; copy at AMACS",
    license_status="method_cited",
    section="Equations 4 and 5, tables 2 and 3, case studies 1 and 3",
    url="https://amacs.com/wp-content/uploads/2012/09/ACS-Coalescer.pdf",
    note="Read for the target efficiency of a fibre, the media and the printed depths of 22.4 in and 14.3 in, "
    "which are reproduced here.",
)
OIL_TREATER = Source(
    title="Design guide for sizing vertical oil treaters",
    publisher="Cheresources.com community",
    license_status="method_cited",
    section="Equations 1 to 7",
    url="https://www.cheresources.com/invision/blog/4/entry-377-design-guide-for-sizing-vertical-oil-treaters/",
    note="Read for the droplet size, the settling and retention equations and the heat. Its settling constant "
    "agrees with Stokes' law and its two droplet equations meet at 70 mPa·s, which confirms the "
    "exponents.",
)
HUNT_ENTRAINMENT = Source(
    title="Entrainment in an air/water system inside a sieve tray column (thesis)",
    publisher="E. C. Uys, Stellenbosch University",
    year=2010,
    license_status="method_cited",
    section="Equation 2.2 and table 2.1, after Hunt, Hanson and Wilke (1955)",
    url="https://scholar.sun.ac.za/handle/10019.1/4237",
    note="Read for the constants 0.22, 73, 2.5 and 3.2, the tested range and the warning that measurements "
    "differed clearly from it. A Chinese course design "
    "(http://m.showdoc.cn/xuelitisheng/chengrenjiaoyu/521.html) gives the same relation in SI units and "
    "the limit of 0.1. The paper of 1955 was not read.",
)
VALVE_TRAY = Source(
    title="Distillation and absorption column equipment (lecture slides, in Chinese)",
    publisher="SlideServe",
    year=2012,
    license_status="method_cited",
    section="Section 3-1-3, float valve trays",
    url="https://www.slideserve.com/nerice/364551",
    note="Read for the kinetic factor of 9 to 12 of F1 valves, the hole of 39 mm and the lower limit of 5 to 6 "
    "at which about 10 per cent of the liquid weeps.",
)
STRUCTURED_PACKING = Source(
    title="A new pressure drop model for structured packing",
    publisher="Distillation and Absorption 2002, paper 6-15; copy at NTNU",
    year=2002,
    license_status="method_cited",
    section="Equations 1 to 9",
    url="https://skoge.folk.ntnu.no/prost/proceedings/distillation02/dokument/6-15.pdf",
    note="Read for the film model, the friction factor of 0.44 and its change with the angle. The equations "
    "for loading and flooding could not be read safely and are not used.",
)
GASSED_POWER = Source(
    title="Power drawn by impellers in multiple impeller systems (chapter 6 of a mixing handbook)",
    publisher="Copy at resi.com.tw",
    license_status="method_cited",
    section="Equations 6.2-1 to 6.2-3, after Calderbank (1958) and Michel and Miller (1962)",
    url="https://www.resi.com.tw/Mixing/06DOC.pdf",
    note="Read for both correlations. The constant 0.08 for horsepower, rpm, feet and cubic feet per minute "
    "was converted to 0.706 in SI units, which a second page prints. The constant 0.62 of Calderbank "
    "follows a thesis (https://core.ac.uk/download/162922513.pdf), because one digit is illegible here.",
)
GAS_FLOODING = Source(
    title="Gas-liquid mixing in a stirred tank at high gas rates (accepted manuscript)",
    publisher="University of Manchester",
    license_status="method_cited",
    section="Regime boundaries after Nienow and others (1985)",
    url="https://pure.manchester.ac.uk/ws/files/69639609/Manuscript_Revised.pdf",
    note="Read for the boundaries of flooding and of complete dispersion. A review of fermentation scale-up "
    "(https://scispace.com/pdf/the-scale-up-of-microbial-batch-and-fed-batch-fermentation-451xa1m6ls.pdf) "
    "prints the same flooding relation and warns against the correlation of Michel and Miller at large "
    "scale.",
)
BED_SUPPORT = Source(
    title="Tailoring support media to optimize reactor reliability and performance",
    publisher="Saint-Gobain NorPro",
    license_status="method_cited",
    section="Layers of support balls",
    url="https://www.norpro.saint-gobain.com/news%20and%20articles/tailoring-support-media-optimize-reactor-reliability-and-performance",
    note="Read for the two rules: balls at most twice as large as those of the next layer, and layers at least "
    "100 mm deep.",
)
DOUBLE_BARREL = Source(
    title="Fundamentals of separation of gases, liquids, and solids",
    publisher="Laurance Reid Gas Conditioning Conference, University of Oklahoma",
    year=2018,
    license_status="method_cited",
    section="Vessel configuration and separator sizing methods",
    url="https://ou.edu/content/dam/pacs/laurance-reid/documents/general/fundamentals_2018_for_website.pdf",
    note="Read for what two barrels are for: gas and liquid capacity in two separate diameters, no re- "
    "entrainment, gas with very low liquid rates. Its example for this type prints no results.",
)
TWO_BARRELS = Source(
    title="PEH: Oil and Gas Separators (Petroleum Engineering Handbook, online)",
    publisher="Society of Petroleum Engineers",
    license_status="method_cited",
    section="Horizontal separators, figure 2.21",
    url="https://petrowiki.spe.org/PEH:Oil_and_Gas_Separators",
    note="Read for the use of a second barrel at low liquid rates and for the usual length of 3 to 5 diameters.",
)
PACKED_FLOODING = Source(
    title="EPA Air Pollution Control Cost Manual, Section 5.2, Chapter 1: Wet scrubbers for acid gas",
    publisher="US Environmental Protection Agency",
    license_status="method_cited",
    section="Equations 1.17 to 1.22, Section 1.6 and Appendix C",
    url="https://www.epa.gov/sites/default/files/2020-11/documents/cs5-2ch1.pdf",
    note="Read for the flooding line, the share of 0.60 to 0.75 and the example with 0.207, 0.681 lb/(s ft²), "
    "60 ft² and 8.74 ft. The table of the example confirms the coefficients of the line.",
)
PACKED_SLIDES = Source(
    title="Separation processes: packed column design (lecture slides)",
    publisher="M. Fermeglia, University of Trieste",
    year=2021,
    license_status="method_cited",
    section="Slides 17 to 21",
    url="https://moodle2.units.it/pluginfile.php/396008/mod_resource/content/3/10_PackedColumnDesign.pdf",
    note="Read for the exponent 0.2 of the viscosity, the ratio of the densities of water and liquid and the "
    "limit of 80 per cent of flooding.",
)
MECHANICS = Source(
    title="CalcBasis derivation from continuity, geometry and the balance of forces",
    license_status="own_derivation",
    note="No empirical coefficient is involved.",
)


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def share(name: str, description: str, symbol: str, **kwargs) -> Param:
    """A fraction above 0 and up to 1."""
    text = description + " Between 0 and 1, or in percent with the unit %."
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=1.0, **kwargs)


GAS_FLOW = positive("gas_flow", "Gas flow at the pressure and temperature in the vessel.", "m**3/h", "Q_g")
GAS_DENSITY = positive(
    "gas_density", "Density of the gas at the pressure and temperature in the vessel.", "kg/m**3", "ρ_g"
)
LIQUID_DENSITY = positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l")
GAS_VISCOSITY = positive("gas_viscosity", "Dynamic viscosity of the gas (air at 20 °C: 0.018 mPa·s).", "mPa*s", "μ_g")


def liquid_heavier(calc_id: str, liquid: float, gas: float) -> None:
    if liquid <= gas:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the liquid must be denser than the gas. No result is returned.",
            hint="Check whether the two densities were swapped, and that the gas density is the one at pressure.",
        )


def drag_coefficient(reynolds: float) -> float:
    """Clift and Gauvin, smooth sphere, up to Re = 2e5."""
    return 24.0 / reynolds * (1.0 + 0.152 * reynolds**0.677) + 0.417 / (1.0 + 5070.0 * reynolds**-0.94)


RE_MAX = 2e5


def _solve_reynolds(residual, calc_id: str) -> float:
    """Root of a function that rises with the logarithm of the Reynolds number."""
    low, high = math.log(1e-12), math.log(RE_MAX)
    if residual(math.exp(high)) < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the Reynolds number would be above {RE_MAX:g}, beyond the drag formula. No result is returned.",
            hint="Check the size, the densities and the viscosity; droplets this large break up.",
        )
    if residual(math.exp(low)) > 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the motion is too slow to be calculated. No result is returned.",
            hint="Check the units of the size and of the viscosity.",
        )
    for _ in range(200):
        mid = 0.5 * (low + high)
        if residual(math.exp(mid)) < 0.0:
            low = mid
        else:
            high = mid
    return math.exp(0.5 * (low + high))


def terminal_velocity(d: float, delta: float, rho: float, mu: float, calc_id: str) -> tuple[float, float]:
    """Velocity (m/s) and Reynolds number of a sphere of diameter d (m) with the density difference delta."""
    target = 4.0 * G * d**3 * rho * delta / (3.0 * mu**2)
    re = _solve_reynolds(lambda x: drag_coefficient(x) * x * x - target, calc_id)
    return re * mu / (rho * d), re


def diameter_for_velocity(w: float, delta: float, rho: float, mu: float, calc_id: str) -> tuple[float, float]:
    """Diameter (m) and Reynolds number of the sphere that settles with the velocity w (m/s)."""
    target = 4.0 * G * mu * delta / (3.0 * rho**2 * w**3)
    re = _solve_reynolds(lambda x: target - drag_coefficient(x) / x, calc_id)
    return re * mu / (rho * w), re


def segment_area(diameter: float, depth: float) -> float:
    """Area of a circle filled to the given depth from its lowest point."""
    r = 0.5 * diameter
    depth = min(max(depth, 0.0), diameter)
    return r * r * math.acos((r - depth) / r) - (r - depth) * math.sqrt(depth * (diameter - depth))


def fluidization_velocity(d: float, delta: float, rho: float, mu: float) -> float:
    """Minimum fluidization velocity (m/s) of Wen and Yu for particles of diameter d (m)."""
    ar = rho * delta * G * d**3 / mu**2
    return 0.0408 * ar / (math.sqrt(33.7**2 + 0.0408 * ar) + 33.7) * mu / (rho * d)


def upright_diameter(flow: float, velocity: float) -> float:
    """Diameter (m) of the circle that passes the flow (m³/s) with the velocity (m/s)."""
    return math.sqrt(4.0 * flow / (math.pi * velocity))


def droplet_velocity(d: float, delta: float, mu: float) -> float:
    """Settling or rise velocity (m/s) of a small droplet of diameter d (m) by Stokes' law."""
    return G * d**2 * delta / (18.0 * mu)

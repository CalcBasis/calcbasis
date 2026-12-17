"""The committed catalog must match what the code generates (PRD section 11.5)."""

import json
from pathlib import Path

import calcbasis_mechanical
from calcbasis import catalog, changelog, validation

ROOT = Path(__file__).parent.parent
REGENERATE = "uv run python -m calcbasis.catalog --pack calcbasis_mechanical --cases validation"


def _catalog():
    return catalog.build(
        cases=validation.load_cases(ROOT / "validation"),
        cases_root=ROOT,
        presentation=calcbasis_mechanical.CATALOG_PRESENTATION,
        planned_source=Path(calcbasis_mechanical.planned.__file__),
        changes=calcbasis_mechanical.CATALOG_CHANGES,
    )


def test_catalog_entries_are_complete():
    assert catalog.problems(_catalog()) == []


def test_committed_catalog_is_up_to_date():
    built = _catalog()
    lock = catalog.finish(built)
    on_disk = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    # "updated" comes from git history, not from the code, so it is not compared.
    assert catalog.without_dates(on_disk) == catalog.without_dates(built), f"Run: {REGENERATE}"
    assert (ROOT / "CATALOG.md").read_text(encoding="utf-8") == catalog.render_markdown(built), f"Run: {REGENERATE}"
    assert json.loads((ROOT / "catalog.lock.json").read_text(encoding="utf-8")) == lock, (
        f"A calculation's definition changed. Bump its version and add a CATALOG_CHANGES entry, then run: {REGENERATE}"
    )
    assert (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") == changelog.render_markdown(
        calcbasis_mechanical.CATALOG_CHANGES
    ), f"Run: {REGENERATE}"


def test_every_calculation_has_a_change_history():
    built = _catalog()
    for entry in built["calculations"]:
        if entry["availability"] == "available":
            assert entry["changes"][-1]["kind"] == "added", entry["id"]
            assert entry["changes"][0]["version"] == entry["version"], entry["id"]


def test_change_history_rules():
    first = {"version": "1.0.0", "date": "2026-12-14", "kind": "added", "summary": "First release."}
    assert changelog.problems("x/A", [first], "1.0.0") == []
    assert changelog.problems("x/A", [], "1.0.0")
    # the code moved to 1.0.1 without an entry
    assert changelog.problems("x/A", [first], "1.0.1")
    fix = {
        "version": "1.0.0", "date": "2026-12-20", "kind": "correction", "summary": "Sign of the friction term.",
        "reason": "Reported error.", "effect_on_results": "Torque up to 3 % higher.", "erratum": "E-0001", "issue": 7,
    }  # fmt: skip
    # a correction needs a new version
    assert changelog.problems("x/A", [first, fix], "1.0.0")
    assert changelog.problems("x/A", [first, {**fix, "version": "1.0.1"}], "1.0.1") == []
    # and a reason, the effect on results and an erratum
    assert changelog.problems(
        "x/A", [first, {"version": "1.0.1", **{k: fix[k] for k in ("date", "kind", "summary")}}], "1.0.1"
    )
    shown = changelog.history([first, {**fix, "version": "1.0.1"}])
    assert shown[0]["version"] == "1.0.1" and shown[0]["references"][0]["url"].endswith("/issues/7")


def test_definition_change_needs_a_new_version():
    old = {"x/A": {"version": "1.0.0", "fingerprint": "aaaa"}}
    assert changelog.lock_problems(old, {"x/A": {"version": "1.0.0", "fingerprint": "bbbb"}}, set())
    assert changelog.lock_problems(old, {"x/A": {"version": "1.0.1", "fingerprint": "bbbb"}}, set()) == []
    assert changelog.lock_problems(old, {"x/A": {"version": "1.0.0", "fingerprint": "bbbb"}}, {"x/A"}) == []
    assert changelog.lock_problems(old, {"x/B": {"version": "1.0.0", "fingerprint": "cccc"}}, set()) == []


def test_catalog_lists_closed_tier_calculations_without_details():
    entries = {e["id"]: e for e in _catalog()["calculations"]}
    hosted = entries["mechanical/B-04"]
    assert hosted["availability"] == "hosted" and hosted["tier"] == "cloud"
    assert "inputs" not in hosted and "formulas" not in hosted
    assert entries["mechanical/B-14"]["availability"] == "hosted"
    available = entries["mechanical/W-03"]
    assert available["availability"] == "available" and available["verification"]["cases"] >= 3
    assert available["verification"]["file"] == "validation/mechanical/W-03.yaml"


def test_schema_2_fields_for_the_website():
    built = _catalog()
    assert built["schema_version"] == 2
    assert set(built["groups"]) == {
        "bolted-joints",
        "welds",
        "pipe-data",
        "liquid-flow",
        "pressure-design",
        "gas-steam-flow",
        "surge",
        "pipe-stress",
        "pipe-supports",
        "insulation",
        "pressure-relief",
        "steel-sections",
        "steel-columns",
        "steel-beams",
        "vessel-basics",
        "vessel-shells",
        "vessel-flat-covers",
        "exchanger-thermal",
    }
    entries = {e["id"]: e for e in built["calculations"]}
    slugs = [e["slug"] for e in entries.values()]
    assert len(set(slugs)) == len(slugs)
    long_form = entries["mechanical/B-02-long"]
    assert long_form["slug"] == "b-02-long-torque-preload" and long_form["group"] == "bolted-joints"
    assert long_form["formulas"][0]["text"].startswith("T = F") and "\\frac" in long_form["formulas"][0]["latex"]
    assert long_form["featured_case"] == "B-02L-V1"
    symbols = {p["symbol"]: p["symbol_latex"] for p in long_form["inputs"] if "symbol" in p}
    assert symbols["μ_th"] == "\\mu_{\\mathrm{th}}"
    hosted = entries["mechanical/B-14"]
    assert hosted["group"] == "bolted-joints" and hosted["guidance"] and "formulas" not in hosted


def test_published_slugs_never_change():
    """A slug is a public URL. Add new ones here; never edit or remove a line."""
    frozen = {
        "mechanical/B-01": "b-01-metric-thread-geometry",
        "mechanical/B-02-long": "b-02-long-torque-preload",
        "mechanical/B-02-short": "b-02-short-nut-factor-torque",
        "mechanical/B-03": "b-03-preload-scatter",
        "mechanical/B-04": "b-04-joint-stiffness-load-factor",
        "mechanical/B-05": "b-05-bolt-working-stress",
        "mechanical/B-06": "b-06-separation-and-slip",
        "mechanical/B-07": "b-07-thread-stripping",
        "mechanical/B-08": "b-08-bolt-fatigue",
        "mechanical/B-09": "b-09-bolt-group-loads",
        "mechanical/B-10": "b-10-property-class-strength",
        "mechanical/B-11": "b-11-hex-fastener-dimensions",
        "mechanical/B-12": "b-12-bolt-shear-bearing",
        "mechanical/B-13": "b-13-preload-loss-in-service",
        "mechanical/B-14": "b-14-bolted-joint-check",
        "mechanical/B-15": "b-15-unified-inch-thread",
        "mechanical/B-16": "b-16-tightening-stress",
        "mechanical/B-17": "b-17-head-bearing-pressure",
        "mechanical/B-18": "b-18-tension-shear-interaction",
        "mechanical/B-19": "b-19-eurocode-bolt-resistance",
        "mechanical/B-20": "b-20-turn-angle-preload",
        "mechanical/B-21": "b-21-hole-spacing-bearing",
        "mechanical/B-22": "b-22-aisc-bolt-strength",
        "mechanical/B-23": "b-23-aisc-bearing-tearout",
        "mechanical/B-24": "b-24-aisc-slip-critical",
        "mechanical/B-25": "b-25-eurocode-net-section",
        "mechanical/B-26": "b-26-aisc-tension-block-shear",
        "mechanical/B-27": "b-27-thread-stripping-nut-dilation",
        "mechanical/B-28": "b-28-gb50017-bolt-capacity",
        "mechanical/B-29": "b-29-gb50017-friction-bolts",
        "mechanical/B-30": "b-30-prying-action",
        "mechanical/B-300": "b-300-vdi-variable-cone-resiliences",
        "mechanical/B-31": "b-31-bolt-group-instantaneous-centre",
        "mechanical/B-32": "b-32-eccentric-bolted-joint",
        "mechanical/B-33": "b-33-gasketed-flange-bolt-load",
        "mechanical/B-34": "b-34-bolt-group-compression-zone",
        "mechanical/B-35": "b-35-bolt-circle-external-loads",
        "mechanical/B-400": "b-400-ec3-t-stub-tension",
        "mechanical/B-50": "b-50-preload-from-elongation",
        "mechanical/B-51": "b-51-friction-from-test",
        "mechanical/B-52": "b-52-nasa-preload-range",
        "mechanical/B-53": "b-53-nasa-bolt-margins",
        "mechanical/B-54": "b-54-power-screw-torque",
        "mechanical/B-55": "b-55-gb50017-design-values",
        "mechanical/B-56": "b-56-iso898-property-data",
        "mechanical/B-57": "b-57-thread-tolerances",
        "mechanical/B-58": "b-58-embedding-guide-values",
        "mechanical/B-59": "b-59-load-introduction-factor",
        "mechanical/B-100": "b-100-fine-pitch-threads",
        "mechanical/B-101": "b-101-socket-head-cap-screws",
        "mechanical/B-102": "b-102-nut-proof-loads",
        "mechanical/B-103": "b-103-stainless-property-classes",
        "mechanical/B-104": "b-104-inch-bolt-grades",
        "mechanical/B-200": "b-200-tightening-factor",
        "mechanical/B-201": "b-201-friction-classes",
        "mechanical/B-202": "b-202-assembly-preload-torque",
        "mechanical/B-401": "b-401-ec3-punching-shear",
        "mechanical/B-402": "b-402-ec3-long-joint",
        "mechanical/B-403": "b-403-ec3-spacing-limits",
        "mechanical/B-404": "b-404-staggered-net-section",
        "mechanical/B-500": "b-500-aisc-spacing-edge",
        "mechanical/B-600": "b-600-gb50017-long-joint",
        "mechanical/B-601": "b-601-gb50017-spacing-limits",
        "mechanical/B-700": "b-700-bolt-group-properties",
        "mechanical/B-701": "b-701-bolt-group-eccentric-shear",
        "mechanical/B-702": "b-702-bolt-group-tension-bending",
        "mechanical/B-703": "b-703-bracket-bolt-group",
        "mechanical/B-704": "b-704-clevis-pin",
        "mechanical/B-705": "b-705-lug-strength",
        "mechanical/B-706": "b-706-flange-coupling-bolts",
        "mechanical/B-800": "b-800-asme-flange-stresses",
        "mechanical/B-801": "b-801-pcc1-assembly-bolt-stress",
        "mechanical/B-950": "b-950-base-plate-anchor-tension",
        "mechanical/W-01": "w-01-fillet-weld-throat",
        "mechanical/W-02": "w-02-weld-group-properties",
        "mechanical/W-03": "w-03-weld-group-stress",
        "mechanical/W-04": "w-04-directional-method",
        "mechanical/W-05": "w-05-butt-weld-stress",
        "mechanical/W-06": "w-06-fillet-weld-sizing",
        "mechanical/W-07": "w-07-carbon-equivalent-preheat",
        "mechanical/W-08": "w-08-weld-fatigue-fat-class",
        "mechanical/W-09": "w-09-weld-fatigue-spectrum",
        "mechanical/W-10": "w-10-simplified-method",
        "mechanical/W-100": "w-100-weld-group-shapes",
        "mechanical/W-101": "w-101-groove-weld-geometry",
        "mechanical/W-11": "w-11-aisc-fillet-strength",
        "mechanical/W-12": "w-12-fillet-weld-rules",
        "mechanical/W-13": "w-13-partial-penetration-groove",
        "mechanical/W-14": "w-14-heat-input-cooling-time",
        "mechanical/W-15": "w-15-weld-metal-quantity",
        "mechanical/W-16": "w-16-gb50017-fillet-weld",
        "mechanical/W-17": "w-17-circular-fillet-weld",
        "mechanical/W-18": "w-18-beam-shear-flow",
        "mechanical/W-19": "w-19-skewed-fillet-throat",
        "mechanical/W-20": "w-20-plug-slot-weld",
        "mechanical/W-200": "w-200-full-strength-fillet",
        "mechanical/W-21": "w-21-intermittent-fillet-pitch",
        "mechanical/W-22": "w-22-welding-time-cost",
        "mechanical/W-23": "w-23-fat-detail-classes",
        "mechanical/W-24": "w-24-gb50017-butt-weld",
        "mechanical/W-25": "w-25-flare-groove-weld",
        "mechanical/W-26": "w-26-arc-weld-properties",
        "mechanical/W-27": "w-27-ec3-2024-fillet-weld",
        "mechanical/W-30": "w-30-weld-group-instantaneous-centre",
        "mechanical/W-31": "w-31-hot-spot-fatigue",
        "mechanical/W-32": "w-32-eurocode-fatigue-check",
        "mechanical/W-33": "w-33-fatigue-ratio-misalignment",
        "mechanical/W-34": "w-34-effective-notch-stress-fatigue",
        "mechanical/W-35": "w-35-post-weld-improvement-fatigue",
        "mechanical/W-36": "w-36-aisc-fatigue-stress-range",
        "mechanical/W-37": "w-37-combined-normal-shear-fatigue",
        "mechanical/W-38": "w-38-fatigue-crack-growth-life",
        "mechanical/W-39": "w-39-weld-toe-crack-growth",
        "mechanical/W-400": "w-400-aisc-weld-group-combination",
        "mechanical/W-600": "w-600-bs7608-fatigue-check",
        "mechanical/W-601": "w-601-dnv-fatigue-check",
        "mechanical/W-602": "w-602-gb50017-fatigue-check",
        "mechanical/W-603": "w-603-fillet-weld-root-fatigue",
        "mechanical/W-660": "w-660-failure-assessment-diagram",
        "mechanical/W-604": "w-604-bs7608-sn-curves",
        "mechanical/W-605": "w-605-dnv-sn-curves",
        "mechanical/W-606": "w-606-gb50017-fatigue-parameters",
        "mechanical/W-700": "w-700-deposition-rate",
        "mechanical/W-800": "w-800-transverse-shrinkage",
        "mechanical/P-323": "p-323-pipe-network-analysis",
        "mechanical/P-426": "p-426-beggs-brill-two-phase",
        "mechanical/P-508": "p-508-water-hammer-characteristics",
        "mechanical/P-904": "p-904-relief-valve-two-phase",
        "mechanical/P-237": "p-237-effective-area-corrosion",
        "mechanical/P-509": "p-509-surge-tank-air-vessel",
        "mechanical/P-216": "p-216-pressure-area-branch-reinforcement",
        "mechanical/P-625": "p-625-beam-element-stress-analysis",
        "mechanical/P-710": "p-710-saddle-support-stress",
        "mechanical/P-720": "p-720-upheaval-buckling",
        "mechanical/P-721": "p-721-hdd-pullback-force",
        "mechanical/W-900": "w-900-nozzle-weld-strength-paths",
        "mechanical/G-1107": "g-1107-steel-physical-constants",
        "mechanical/G-1201": "g-1201-welded-i-section-properties",
        "mechanical/G-1202": "g-1202-box-hollow-section-properties",
        "mechanical/G-2101": "g-2101-aisc-column-buckling",
        "mechanical/G-2202": "g-2202-en-flexural-buckling",
        "mechanical/G-2302": "g-2302-gb-axial-stability",
        "mechanical/G-2501": "g-2501-effective-length-factor",
        "mechanical/G-1203": "g-1203-circular-hollow-section-properties",
        "mechanical/G-1401": "g-1401-aisc-slender-element-limit",
        "mechanical/G-1403": "g-1403-en-section-classification",
        "mechanical/G-2002": "g-2002-en-tension-resistance",
        "mechanical/G-2003": "g-2003-gb-tension-strength",
        "mechanical/G-2201": "g-2201-en-compression-resistance",
        "mechanical/G-3001": "g-3001-aisc-beam-flexural-strength",
        "mechanical/G-3013": "g-3013-aisc-cb-factor",
        "mechanical/G-1402": "g-1402-aisc-compact-section-limits",
        "mechanical/G-1405": "g-1405-gb-width-thickness-grade",
        "mechanical/G-2203": "g-2203-en-buckling-curve-selection",
        "mechanical/G-2301": "g-2301-gb-compression-strength",
        "mechanical/G-3101": "g-3101-en-bending-resistance",
        "mechanical/G-3104": "g-3104-en-lateral-torsional-buckling",
        "mechanical/G-3105": "g-3105-en-ltb-rolled-sections",
        "mechanical/G-3201": "g-3201-gb-bending-strength",
        "mechanical/G-3205": "g-3205-gb-beam-stability-factor",
        "mechanical/P-101": "p-101-steel-pipe-dimensions",
        "mechanical/P-102": "p-102-stainless-pipe-dimensions",
        "mechanical/P-105": "p-105-pipe-section-properties",
        "mechanical/P-106": "p-106-pipe-roughness",
        "mechanical/P-122": "p-122-water-properties",
        "mechanical/P-128": "p-128-fitting-resistance-data",
        "mechanical/P-309": "p-309-fitting-k-crane",
        "mechanical/P-310": "p-310-fitting-2k-3k",
        "mechanical/P-311": "p-311-enlargement-contraction-losses",
        "mechanical/P-314": "p-314-valve-cv-kv",
        "mechanical/P-126": "p-126-b313-design-factors",
        "mechanical/P-201": "p-201-b313-wall-thickness",
        "mechanical/P-202": "p-202-b313-allowable-pressure",
        "mechanical/P-208": "p-208-barlow-formula",
        "mechanical/P-209": "p-209-lame-thick-cylinder",
        "mechanical/P-211": "p-211-b313-bend-thickness",
        "mechanical/P-217": "p-217-b313-blank-thickness",
        "mechanical/P-220": "p-220-external-pressure-buckling",
        "mechanical/P-227": "p-227-b313-hydrotest-pressure",
        "mechanical/P-231": "p-231-fill-pressurizing-volume",
        "mechanical/P-232": "p-232-trapped-liquid-heating",
        "mechanical/P-203": "p-203-b311-wall-thickness",
        "mechanical/P-204": "p-204-b314-pipeline-wall-thickness",
        "mechanical/P-205": "p-205-b318-gas-pipeline-pressure",
        "mechanical/P-337": "p-337-npsh-available",
        "mechanical/P-338": "p-338-pump-head-power",
        "mechanical/P-339": "p-339-pump-affinity-laws",
        "mechanical/P-308": "p-308-manning-gravity-flow",
        "mechanical/P-322": "p-322-system-head-curve",
        "mechanical/P-324": "p-324-hydraulic-diameter",
        "mechanical/P-335": "p-335-liquid-orifice-leak",
        "mechanical/P-340": "p-340-pump-specific-speed",
        "mechanical/P-321": "p-321-series-parallel-pipes",
        "mechanical/P-341": "p-341-pump-operating-point",
        "mechanical/P-342": "p-342-pumps-series-parallel",
        "mechanical/P-228": "p-228-pneumatic-test-energy",
        "mechanical/P-316": "p-316-restriction-orifice",
        "mechanical/P-315": "p-315-control-valve-liquid",
        "mechanical/P-317": "p-317-orifice-flow-meter",
        "mechanical/P-413": "p-413-gas-orifice-flow",
        "mechanical/P-412": "p-412-control-valve-gas",
        "mechanical/P-330": "p-330-self-venting-flow",
        "mechanical/P-401": "p-401-gas-density-flow",
        "mechanical/P-404": "p-404-speed-of-sound",
        "mechanical/P-405": "p-405-isothermal-gas-flow",
        "mechanical/P-406": "p-406-adiabatic-gas-flow",
        "mechanical/P-408": "p-408-gas-nozzle-orifice-flow",
        "mechanical/P-409": "p-409-gas-transmission-flow",
        "mechanical/P-423": "p-423-homogeneous-two-phase",
        "mechanical/P-424": "p-424-lockhart-martinelli-drop",
        "mechanical/P-430": "p-430-erosional-velocity",
        "mechanical/P-501": "p-501-pressure-wave-speed",
        "mechanical/P-502": "p-502-joukowsky-surge-pressure",
        "mechanical/P-503": "p-503-slow-closure-surge",
        "mechanical/P-504": "p-504-closure-time-surge",
        "mechanical/P-505": "p-505-surge-unbalanced-force",
        "mechanical/P-601": "p-601-pipe-thermal-expansion",
        "mechanical/P-602": "p-602-restrained-thermal-stress",
        "mechanical/P-603": "p-603-pressure-stress-end-thrust",
        "mechanical/P-604": "p-604-b313-allowable-stress-range",
        "mechanical/P-605": "p-605-b313-displacement-stress-range",
        "mechanical/P-606": "p-606-b313-sustained-stress",
        "mechanical/P-607": "p-607-flexibility-sif-factors",
        "mechanical/P-612": "p-612-b313-flexibility-screening",
        "mechanical/P-613": "p-613-guided-cantilever-method",
        "mechanical/P-614": "p-614-expansion-loop-sizing",
        "mechanical/P-701": "p-701-allowable-pipe-span",
        "mechanical/P-801": "p-801-bare-pipe-heat-loss",
        "mechanical/P-802": "p-802-insulated-pipe-heat-loss",
        "mechanical/P-803": "p-803-personnel-protection-insulation",
        "mechanical/P-804": "p-804-condensation-control-thickness",
        "mechanical/P-808": "p-808-fluid-temperature-drop",
        "mechanical/P-813": "p-813-internal-convection-coefficient",
        "mechanical/P-901": "p-901-relief-valve-gas",
        "mechanical/P-902": "p-902-relief-valve-steam",
        "mechanical/P-903": "p-903-relief-valve-liquid",
        "mechanical/P-905": "p-905-relief-orifice-selection",
        "mechanical/P-909": "p-909-fire-relief-load",
        "mechanical/P-911": "p-911-thermal-relief-rate",
        "mechanical/P-107": "p-107-allowable-stress-basis",
        "mechanical/P-110": "p-110-elastic-modulus-temperature",
        "mechanical/P-111": "p-111-thermal-expansion-data",
        "mechanical/P-113": "p-113-flange-pressure-rating",
        "mechanical/P-702": "p-702-support-spacing-table",
        "mechanical/P-628": "p-628-span-natural-frequency",
        "mechanical/P-703": "p-703-span-deflection-slope",
        "mechanical/P-719": "p-719-buried-pipe-buoyancy",
        "mechanical/P-711": "p-711-thrust-block-sizing",
        "mechanical/P-713": "p-713-buried-pipe-earth-load",
        "mechanical/P-715": "p-715-flexible-pipe-deflection",
        "mechanical/P-704": "p-704-support-load-distribution",
        "mechanical/P-714": "p-714-buried-pipe-live-load",
        "mechanical/P-717": "p-717-virtual-anchor-length",
        "mechanical/P-805": "p-805-thickness-for-heat-loss",
        "mechanical/P-809": "p-809-cooling-freezing-time",
        "mechanical/P-810": "p-810-heat-tracing-power",
        "mechanical/P-239": "p-239-corrosion-remaining-life",
        "mechanical/P-913": "p-913-relief-inlet-loss",
        "mechanical/P-915": "p-915-relief-reaction-force",
        "mechanical/P-617": "p-617-expansion-joint-forces",
        "mechanical/P-210": "p-210-high-pressure-wall-thickness",
        "mechanical/P-115": "p-115-en-flange-rating",
        "mechanical/P-117": "p-117-valve-pressure-rating",
        "mechanical/P-118": "p-118-buttweld-fitting-dimensions",
        "mechanical/P-119": "p-119-flange-bolt-dimensions",
        "mechanical/P-120": "p-120-copper-tube-gauges",
        "mechanical/P-234": "p-234-pe-pipe-pressure-rating",
        "mechanical/P-235": "p-235-copper-tube-pressure",
        "mechanical/P-920": "p-920-vent-noise",
        "mechanical/P-630": "p-630-acoustic-induced-vibration",
        "mechanical/P-226": "p-226-gasket-seating-loads",
        "mechanical/P-507": "p-507-valve-dynamic-load-factor",
        "mechanical/P-912": "p-912-tube-rupture-relief-load",
        "mechanical/P-336": "p-336-air-valve-capacity",
        "mechanical/P-814": "p-814-thermal-bridge-losses",
        "mechanical/P-319": "p-319-multistage-orifice-cavitation",
        "mechanical/P-333": "p-333-screen-perforated-plate",
        "mechanical/P-627": "p-627-seismic-static-load",
        "mechanical/P-712": "p-712-restrained-joint-length",
        "mechanical/P-416": "p-416-condensate-line-sizing",
        "mechanical/P-811": "p-811-steam-tracing",
        "mechanical/P-242": "p-242-handling-minimum-thickness",
        "mechanical/P-716": "p-716-buried-pipe-buckling",
        "mechanical/P-346": "p-346-pump-intake-submergence",
        "mechanical/P-917": "p-917-depressuring-orifice",
        "mechanical/P-919": "p-919-flare-radiation-stack-height",
        "mechanical/P-918": "p-918-flare-header-back-pressure",
        "mechanical/P-329": "p-329-economic-pipe-diameter",
        "mechanical/P-706": "p-706-hanger-rod-capacity",
        "mechanical/P-241": "p-241-pressure-variation-allowance",
        "mechanical/P-806": "p-806-economic-insulation-thickness",
        "mechanical/P-218": "p-218-flat-cover-thickness",
        "mechanical/P-219": "p-219-head-reducer-thickness",
        "mechanical/P-121": "p-121-plastic-pipe-sdr",
        "mechanical/P-212": "p-212-bend-thinning-flattening",
        "mechanical/P-427": "p-427-horizontal-flow-regime",
        "mechanical/P-410": "p-410-low-pressure-gas-flow",
        "mechanical/P-411": "p-411-compressed-air-pipe",
        "mechanical/P-334": "p-334-sprinkler-k-factor",
        "mechanical/P-417": "p-417-steam-condensate-load",
        "mechanical/P-327": "p-327-slurry-deposition-velocity",
        "mechanical/P-421": "p-421-joule-thomson-cooling",
        "mechanical/P-318": "p-318-venturi-nozzle-meter",
        "mechanical/P-332": "p-332-coil-pressure-drop",
        "mechanical/P-425": "p-425-friedel-msh-drop",
        "mechanical/P-429": "p-429-void-fraction-slip",
        "mechanical/P-707": "p-707-support-friction-force",
        "mechanical/P-431": "p-431-slug-flow-force",
        "mechanical/P-709": "p-709-riser-support-load",
        "mechanical/P-812": "p-812-buried-pipe-heat-loss",
        "mechanical/P-419": "p-419-vessel-blowdown-time",
        "mechanical/P-815": "p-815-solar-pipe-heating",
        "mechanical/P-230": "p-230-test-pressure-temperature",
        "mechanical/P-326": "p-326-bingham-plastic-drop",
        "mechanical/P-420": "p-420-pipeline-line-pack",
        "mechanical/P-616": "p-616-cold-spring-reactions",
        "mechanical/P-629": "p-629-vortex-shedding-check",
        "mechanical/P-344": "p-344-pump-minimum-flow",
        "mechanical/P-345": "p-345-pump-acceleration-head",
        "mechanical/P-506": "p-506-liquid-column-acceleration",
        "mechanical/P-325": "p-325-power-law-drop",
        "mechanical/P-331": "p-331-tank-drain-time",
        "mechanical/P-807": "p-807-critical-insulation-radius",
        "mechanical/P-103": "p-103-en-pipe-dimensions",
        "mechanical/P-104": "p-104-gb-pipe-dimensions",
        "mechanical/P-622": "p-622-nozzle-load-check",
        "mechanical/P-916": "p-916-storage-tank-venting",
        "mechanical/P-127": "p-127-insulation-thermal-conductivity",
        "mechanical/P-328": "p-328-recommended-pipe-velocity",
        "mechanical/P-907": "p-907-gb-safety-valve",
        "mechanical/P-112": "p-112-line-pipe-grades",
        "mechanical/P-225": "p-225-flange-bolt-torque",
        "mechanical/P-906": "p-906-iso4126-safety-valve",
        "mechanical/P-108": "p-108-en13480-design-stress",
        "mechanical/P-124": "p-124-common-gas-properties",
        "mechanical/P-229": "p-229-code-test-pressure",
        "mechanical/P-206": "p-206-en13480-wall-thickness",
        "mechanical/P-207": "p-207-gb-wall-thickness",
        "mechanical/P-233": "p-233-plastic-pipe-rating",
        "mechanical/P-312": "p-312-pipe-bend-resistance",
        "mechanical/P-313": "p-313-tee-flow-split",
        "mechanical/P-402": "p-402-gas-compressibility-factor",
        "mechanical/P-403": "p-403-gas-viscosity",
        "mechanical/P-407": "p-407-net-expansion-factor",
        "mechanical/P-123": "p-123-steam-properties-if97",
        "mechanical/P-414": "p-414-steam-pipe-sizing",
        "mechanical/P-415": "p-415-flash-steam",
        "mechanical/P-125": "p-125-viscosity-density-conversion",
        "mechanical/P-222": "p-222-flange-equivalent-pressure",
        "mechanical/P-236": "p-236-corroded-pipe-strength",
        "mechanical/P-214": "p-214-branch-reinforcement-area",
        "mechanical/P-609": "p-609-b311-stress-equations",
        "mechanical/P-610": "p-610-pipeline-stresses",
        "mechanical/P-908": "p-908-rupture-disk-sizing",
        "mechanical/P-910": "p-910-fire-relief-gas-vessel",
        "mechanical/P-914": "p-914-relief-outlet-back-pressure",
        "mechanical/P-213": "p-213-miter-bend-pressure",
        "mechanical/P-705": "p-705-spring-hanger-variability",
        "mechanical/P-708": "p-708-expansion-joint-guides",
        "mechanical/P-619": "p-619-equivalent-cycles-factor",
        "mechanical/P-626": "p-626-pipe-wind-load",
        "mechanical/P-301": "p-301-reynolds-number",
        "mechanical/P-302": "p-302-flow-velocity-diameter",
        "mechanical/P-303": "p-303-friction-factor",
        "mechanical/P-304": "p-304-darcy-weisbach-pressure-drop",
        "mechanical/P-305": "p-305-flow-from-pressure-drop",
        "mechanical/P-306": "p-306-diameter-for-pressure-drop",
        "mechanical/P-307": "p-307-hazen-williams",
        "mechanical/P-320": "p-320-line-pressure-drop",
        "mechanical/V-1002": "v-1002-vessel-static-head",
        "mechanical/V-1003": "v-1003-vessel-thickness-chain",
        "mechanical/V-1011": "v-1011-vessel-head-volume",
        "mechanical/V-1012": "v-1012-horizontal-vessel-volume",
        "mechanical/V-1013": "v-1013-vertical-vessel-volume",
        "mechanical/V-1014": "v-1014-sphere-partial-volume",
        "mechanical/V-1015": "v-1015-shell-head-mass",
        "mechanical/V-1301": "v-1301-hydrostatic-test-pressure",
        "mechanical/V-1302": "v-1302-pneumatic-test-pressure",
        "mechanical/V-1304": "v-1304-en-hydrostatic-test-pressure",
        "mechanical/V-1305": "v-1305-gb-pressure-test",
        "mechanical/V-1309": "v-1309-component-mawp",
        "mechanical/V-1310": "v-1310-component-map-new-cold",
        "mechanical/V-2001": "v-2001-membrane-stress-shells",
        "mechanical/V-2002": "v-2002-asme-cylinder-thickness",
        "mechanical/V-2003": "v-2003-asme-sphere-thickness",
        "mechanical/V-2004": "v-2004-asme-thick-shells",
        "mechanical/V-2101": "v-2101-ellipsoidal-head-thickness",
        "mechanical/V-2102": "v-2102-torispherical-head-thickness",
        "mechanical/V-2103": "v-2103-hemispherical-head-thickness",
        "mechanical/V-2201": "v-2201-conical-shell-thickness",
        "mechanical/V-2301": "v-2301-flat-head-thickness",
        "mechanical/V-2302": "v-2302-bolted-flat-cover",
        "mechanical/V-2311": "v-2311-circular-plate-bending",
        "mechanical/V-9001": "v-9001-stream-heat-duty",
        "mechanical/V-9002": "v-9002-log-mean-temperature-difference",
        "mechanical/V-9003": "v-9003-lmtd-correction-factor",
        "mechanical/V-9004": "v-9004-crossflow-correction-factor",
        "mechanical/V-9005": "v-9005-temperature-cross-shells",
        "mechanical/V-9006": "v-9006-effectiveness-ntu-method",
        "mechanical/V-9008": "v-9008-overall-heat-transfer-coefficient",
        "mechanical/V-9011": "v-9011-fouling-allowance-excess-area",
        "mechanical/V-9012": "v-9012-tube-wall-temperature",
        "mechanical/V-9013": "v-9013-preliminary-exchanger-sizing",
    }
    slugs = {e["id"]: e["slug"] for e in _catalog()["calculations"]}
    for calc_id, slug in frozen.items():
        assert slugs[calc_id] == slug, f"{calc_id}: the slug is a public URL and must stay {slug!r}"

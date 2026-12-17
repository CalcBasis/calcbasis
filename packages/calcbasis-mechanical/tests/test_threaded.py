import calcbasis_mechanical  # noqa: F401
import pytest
from calcbasis import api, default_registry

LONG = {
    "nominal_diameter": "12 mm",
    "thread_friction": 0.12,
    "bearing_friction": 0.12,
    "bearing_outer_diameter": "18 mm",
    "hole_diameter": "13.5 mm",
}


def _values(result):
    assert result["status"] == "ok", result
    return {k: v["value"] for k, v in {**result["results"], **result["intermediates"]}.items()}


def test_pack_registers_open_calculations_with_sources():
    ids = [i for i in default_registry.ids() if i.startswith("mechanical/")]
    assert ids == [
        "mechanical/B-01",
        "mechanical/B-02-long",
        "mechanical/B-02-short",
        "mechanical/B-03",
        "mechanical/B-05",
        "mechanical/B-07",
        "mechanical/B-10",
        "mechanical/B-100",
        "mechanical/B-101",
        "mechanical/B-102",
        "mechanical/B-103",
        "mechanical/B-104",
        "mechanical/B-11",
        "mechanical/B-12",
        "mechanical/B-15",
        "mechanical/B-16",
        "mechanical/B-17",
        "mechanical/B-18",
        "mechanical/B-19",
        "mechanical/B-20",
        "mechanical/B-200",
        "mechanical/B-201",
        "mechanical/B-202",
        "mechanical/B-21",
        "mechanical/B-22",
        "mechanical/B-23",
        "mechanical/B-24",
        "mechanical/B-25",
        "mechanical/B-26",
        "mechanical/B-27",
        "mechanical/B-28",
        "mechanical/B-29",
        "mechanical/B-401",
        "mechanical/B-402",
        "mechanical/B-403",
        "mechanical/B-404",
        "mechanical/B-50",
        "mechanical/B-500",
        "mechanical/B-51",
        "mechanical/B-52",
        "mechanical/B-53",
        "mechanical/B-54",
        "mechanical/B-55",
        "mechanical/B-56",
        "mechanical/B-57",
        "mechanical/B-58",
        "mechanical/B-59",
        "mechanical/B-600",
        "mechanical/B-601",
        "mechanical/B-700",
        "mechanical/B-701",
        "mechanical/B-702",
        "mechanical/B-703",
        "mechanical/B-704",
        "mechanical/B-705",
        "mechanical/B-706",
        "mechanical/G-1107",
        "mechanical/G-1201",
        "mechanical/G-1202",
        "mechanical/G-1203",
        "mechanical/G-1401",
        "mechanical/G-1402",
        "mechanical/G-1403",
        "mechanical/G-1405",
        "mechanical/G-2002",
        "mechanical/G-2003",
        "mechanical/G-2101",
        "mechanical/G-2201",
        "mechanical/G-2202",
        "mechanical/G-2203",
        "mechanical/G-2301",
        "mechanical/G-2302",
        "mechanical/G-2501",
        "mechanical/G-3001",
        "mechanical/G-3013",
        "mechanical/G-3101",
        "mechanical/G-3103",
        "mechanical/G-3104",
        "mechanical/G-3105",
        "mechanical/G-3201",
        "mechanical/G-3202",
        "mechanical/G-3203",
        "mechanical/G-3205",
        "mechanical/G-3401",
        "mechanical/G-3406",
        "mechanical/G-4001",
        "mechanical/G-4111",
        "mechanical/G-4201",
        "mechanical/G-4202",
        "mechanical/L-1005",
        "mechanical/L-1006",
        "mechanical/L-2006",
        "mechanical/L-2007",
        "mechanical/L-3005",
        "mechanical/L-4003",
        "mechanical/L-4005",
        "mechanical/P-101",
        "mechanical/P-102",
        "mechanical/P-103",
        "mechanical/P-104",
        "mechanical/P-105",
        "mechanical/P-106",
        "mechanical/P-107",
        "mechanical/P-108",
        "mechanical/P-110",
        "mechanical/P-111",
        "mechanical/P-112",
        "mechanical/P-113",
        "mechanical/P-115",
        "mechanical/P-117",
        "mechanical/P-118",
        "mechanical/P-119",
        "mechanical/P-120",
        "mechanical/P-121",
        "mechanical/P-122",
        "mechanical/P-123",
        "mechanical/P-124",
        "mechanical/P-125",
        "mechanical/P-126",
        "mechanical/P-127",
        "mechanical/P-128",
        "mechanical/P-201",
        "mechanical/P-202",
        "mechanical/P-203",
        "mechanical/P-204",
        "mechanical/P-205",
        "mechanical/P-206",
        "mechanical/P-207",
        "mechanical/P-208",
        "mechanical/P-209",
        "mechanical/P-210",
        "mechanical/P-211",
        "mechanical/P-212",
        "mechanical/P-213",
        "mechanical/P-214",
        "mechanical/P-217",
        "mechanical/P-218",
        "mechanical/P-219",
        "mechanical/P-220",
        "mechanical/P-222",
        "mechanical/P-225",
        "mechanical/P-226",
        "mechanical/P-227",
        "mechanical/P-228",
        "mechanical/P-229",
        "mechanical/P-230",
        "mechanical/P-231",
        "mechanical/P-232",
        "mechanical/P-233",
        "mechanical/P-234",
        "mechanical/P-235",
        "mechanical/P-236",
        "mechanical/P-239",
        "mechanical/P-241",
        "mechanical/P-242",
        "mechanical/P-301",
        "mechanical/P-302",
        "mechanical/P-303",
        "mechanical/P-304",
        "mechanical/P-305",
        "mechanical/P-306",
        "mechanical/P-307",
        "mechanical/P-308",
        "mechanical/P-309",
        "mechanical/P-310",
        "mechanical/P-311",
        "mechanical/P-312",
        "mechanical/P-313",
        "mechanical/P-314",
        "mechanical/P-315",
        "mechanical/P-316",
        "mechanical/P-317",
        "mechanical/P-318",
        "mechanical/P-319",
        "mechanical/P-320",
        "mechanical/P-321",
        "mechanical/P-322",
        "mechanical/P-324",
        "mechanical/P-325",
        "mechanical/P-326",
        "mechanical/P-327",
        "mechanical/P-328",
        "mechanical/P-329",
        "mechanical/P-330",
        "mechanical/P-331",
        "mechanical/P-332",
        "mechanical/P-333",
        "mechanical/P-334",
        "mechanical/P-335",
        "mechanical/P-336",
        "mechanical/P-337",
        "mechanical/P-338",
        "mechanical/P-339",
        "mechanical/P-340",
        "mechanical/P-341",
        "mechanical/P-342",
        "mechanical/P-344",
        "mechanical/P-345",
        "mechanical/P-346",
        "mechanical/P-401",
        "mechanical/P-402",
        "mechanical/P-403",
        "mechanical/P-404",
        "mechanical/P-405",
        "mechanical/P-406",
        "mechanical/P-407",
        "mechanical/P-408",
        "mechanical/P-409",
        "mechanical/P-410",
        "mechanical/P-411",
        "mechanical/P-412",
        "mechanical/P-413",
        "mechanical/P-414",
        "mechanical/P-415",
        "mechanical/P-416",
        "mechanical/P-417",
        "mechanical/P-419",
        "mechanical/P-420",
        "mechanical/P-421",
        "mechanical/P-423",
        "mechanical/P-424",
        "mechanical/P-425",
        "mechanical/P-427",
        "mechanical/P-429",
        "mechanical/P-430",
        "mechanical/P-431",
        "mechanical/P-501",
        "mechanical/P-502",
        "mechanical/P-503",
        "mechanical/P-504",
        "mechanical/P-505",
        "mechanical/P-506",
        "mechanical/P-507",
        "mechanical/P-601",
        "mechanical/P-602",
        "mechanical/P-603",
        "mechanical/P-604",
        "mechanical/P-605",
        "mechanical/P-606",
        "mechanical/P-607",
        "mechanical/P-609",
        "mechanical/P-610",
        "mechanical/P-612",
        "mechanical/P-613",
        "mechanical/P-614",
        "mechanical/P-616",
        "mechanical/P-617",
        "mechanical/P-619",
        "mechanical/P-622",
        "mechanical/P-626",
        "mechanical/P-627",
        "mechanical/P-628",
        "mechanical/P-629",
        "mechanical/P-630",
        "mechanical/P-701",
        "mechanical/P-702",
        "mechanical/P-703",
        "mechanical/P-704",
        "mechanical/P-705",
        "mechanical/P-706",
        "mechanical/P-707",
        "mechanical/P-708",
        "mechanical/P-709",
        "mechanical/P-711",
        "mechanical/P-712",
        "mechanical/P-713",
        "mechanical/P-714",
        "mechanical/P-715",
        "mechanical/P-716",
        "mechanical/P-717",
        "mechanical/P-719",
        "mechanical/P-801",
        "mechanical/P-802",
        "mechanical/P-803",
        "mechanical/P-804",
        "mechanical/P-805",
        "mechanical/P-806",
        "mechanical/P-807",
        "mechanical/P-808",
        "mechanical/P-809",
        "mechanical/P-810",
        "mechanical/P-811",
        "mechanical/P-812",
        "mechanical/P-813",
        "mechanical/P-814",
        "mechanical/P-815",
        "mechanical/P-901",
        "mechanical/P-902",
        "mechanical/P-903",
        "mechanical/P-905",
        "mechanical/P-906",
        "mechanical/P-907",
        "mechanical/P-908",
        "mechanical/P-909",
        "mechanical/P-910",
        "mechanical/P-911",
        "mechanical/P-912",
        "mechanical/P-913",
        "mechanical/P-914",
        "mechanical/P-915",
        "mechanical/P-916",
        "mechanical/P-917",
        "mechanical/P-918",
        "mechanical/P-919",
        "mechanical/P-920",
        "mechanical/V-1002",
        "mechanical/V-1003",
        "mechanical/V-1004",
        "mechanical/V-1009",
        "mechanical/V-1010",
        "mechanical/V-1011",
        "mechanical/V-1012",
        "mechanical/V-1013",
        "mechanical/V-1014",
        "mechanical/V-1015",
        "mechanical/V-1017",
        "mechanical/V-1018",
        "mechanical/V-1020",
        "mechanical/V-1102",
        "mechanical/V-1103",
        "mechanical/V-1111",
        "mechanical/V-1211",
        "mechanical/V-1301",
        "mechanical/V-1302",
        "mechanical/V-1304",
        "mechanical/V-1305",
        "mechanical/V-1309",
        "mechanical/V-1310",
        "mechanical/V-1311",
        "mechanical/V-1313",
        "mechanical/V-1314",
        "mechanical/V-2001",
        "mechanical/V-2002",
        "mechanical/V-2003",
        "mechanical/V-2004",
        "mechanical/V-2011",
        "mechanical/V-2012",
        "mechanical/V-2013",
        "mechanical/V-2014",
        "mechanical/V-2015",
        "mechanical/V-2016",
        "mechanical/V-2101",
        "mechanical/V-2102",
        "mechanical/V-2103",
        "mechanical/V-2201",
        "mechanical/V-2212",
        "mechanical/V-2301",
        "mechanical/V-2302",
        "mechanical/V-2311",
        "mechanical/V-2312",
        "mechanical/V-2508",
        "mechanical/V-2601",
        "mechanical/V-3001",
        "mechanical/V-3003",
        "mechanical/V-3013",
        "mechanical/V-3014",
        "mechanical/V-3101",
        "mechanical/V-3201",
        "mechanical/V-3301",
        "mechanical/V-3305",
        "mechanical/V-4001",
        "mechanical/V-4006",
        "mechanical/V-6001",
        "mechanical/V-6002",
        "mechanical/V-6010",
        "mechanical/V-6011",
        "mechanical/V-6101",
        "mechanical/V-6104",
        "mechanical/V-6107",
        "mechanical/V-6108",
        "mechanical/V-6201",
        "mechanical/V-6304",
        "mechanical/V-6305",
        "mechanical/V-6306",
        "mechanical/V-6308",
        "mechanical/V-6309",
        "mechanical/V-6502",
        "mechanical/V-6503",
        "mechanical/V-6504",
        "mechanical/V-6603",
        "mechanical/V-6604",
        "mechanical/V-7012",
        "mechanical/V-7013",
        "mechanical/V-7014",
        "mechanical/V-7015",
        "mechanical/V-7018",
        "mechanical/V-7101",
        "mechanical/V-7102",
        "mechanical/V-7103",
        "mechanical/V-7104",
        "mechanical/V-7109",
        "mechanical/V-7110",
        "mechanical/V-8008",
        "mechanical/V-8112",
        "mechanical/V-8314",
        "mechanical/V-8316",
        "mechanical/V-8319",
        "mechanical/V-8320",
        "mechanical/V-8401",
        "mechanical/V-8404",
        "mechanical/V-8405",
        "mechanical/V-8407",
        "mechanical/V-8504",
        "mechanical/V-9001",
        "mechanical/V-9002",
        "mechanical/V-9003",
        "mechanical/V-9004",
        "mechanical/V-9005",
        "mechanical/V-9006",
        "mechanical/V-9007",
        "mechanical/V-9008",
        "mechanical/V-9011",
        "mechanical/V-9012",
        "mechanical/V-9013",
        "mechanical/V-9014",
        "mechanical/V-9015",
        "mechanical/V-9016",
        "mechanical/V-9017",
        "mechanical/V-9018",
        "mechanical/V-9101",
        "mechanical/V-9102",
        "mechanical/V-9103",
        "mechanical/V-9201",
        "mechanical/V-9202",
        "mechanical/V-9203",
        "mechanical/V-9204",
        "mechanical/V-9205",
        "mechanical/V-9207",
        "mechanical/V-9208",
        "mechanical/V-9211",
        "mechanical/V-9301",
        "mechanical/V-9302",
        "mechanical/V-9304",
        "mechanical/V-9305",
        "mechanical/V-9306",
        "mechanical/V-9309",
        "mechanical/V-9310",
        "mechanical/V-9401",
        "mechanical/V-9402",
        "mechanical/V-9403",
        "mechanical/V-9404",
        "mechanical/V-9406",
        "mechanical/V-9407",
        "mechanical/V-9501",
        "mechanical/V-9502",
        "mechanical/V-9503",
        "mechanical/V-9505",
        "mechanical/V-9601",
        "mechanical/V-9602",
        "mechanical/V-9603",
        "mechanical/V-9605",
        "mechanical/V-9606",
        "mechanical/V-9607",
        "mechanical/V-9608",
        "mechanical/V-9609",
        "mechanical/W-01",
        "mechanical/W-02",
        "mechanical/W-03",
        "mechanical/W-04",
        "mechanical/W-05",
        "mechanical/W-06",
        "mechanical/W-07",
        "mechanical/W-10",
        "mechanical/W-100",
        "mechanical/W-101",
        "mechanical/W-11",
        "mechanical/W-12",
        "mechanical/W-13",
        "mechanical/W-14",
        "mechanical/W-15",
        "mechanical/W-16",
        "mechanical/W-17",
        "mechanical/W-18",
        "mechanical/W-19",
        "mechanical/W-20",
        "mechanical/W-200",
        "mechanical/W-21",
        "mechanical/W-22",
        "mechanical/W-23",
        "mechanical/W-24",
        "mechanical/W-25",
        "mechanical/W-26",
        "mechanical/W-27",
        "mechanical/W-400",
        "mechanical/W-604",
        "mechanical/W-605",
        "mechanical/W-606",
        "mechanical/W-700",
        "mechanical/W-800",
    ]
    for calc_id in ids:
        info = api.describe_calculation(calc_id)
        assert info["tier"] == "open" and info["sources"] and info["formulas"] and info["assumptions"]


def test_long_form_round_trip_and_torque_shares_add_up():
    forward = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "preload": "40 kN"}))
    back = _values(
        api.run_calculation("mechanical/B-02-long", {**LONG, "torque": {"value": forward["torque"], "unit": "N*m"}})
    )
    assert back["preload"] == pytest.approx(40000.0, rel=1e-12)
    shares = forward["torque_pitch"] + forward["torque_thread_friction"] + forward["torque_bearing_friction"]
    assert shares == pytest.approx(forward["torque"], rel=1e-12)
    assert forward["thread_torque"] == pytest.approx(forward["torque_pitch"] + forward["torque_thread_friction"])


def test_long_and_short_forms_agree_through_the_equivalent_nut_factor():
    long = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "preload": "40 kN"}))
    short = _values(
        api.run_calculation(
            "mechanical/B-02-short",
            {"nominal_diameter": "12 mm", "nut_factor": long["equivalent_nut_factor"], "preload": "40 kN"},
        )
    )
    assert short["torque"] == pytest.approx(long["torque"], rel=1e-12)


def test_more_friction_means_less_preload_for_the_same_torque():
    low = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "torque": "80 N*m"}))
    high = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "thread_friction": 0.2, "torque": "80 N*m"}))
    assert high["preload"] < low["preload"]


def test_chain_geometry_to_torque_to_stress():
    geometry = _values(api.run_calculation("mechanical/B-01", {"nominal_diameter": "12 mm"}))
    tightening = _values(api.run_calculation("mechanical/B-02-long", {**LONG, "torque": "80 N*m"}))
    stress = api.run_calculation(
        "mechanical/B-05",
        {
            "preload": {"value": tightening["preload"], "unit": "N"},
            "external_axial_load": "15 kN",
            "bolt_load_fraction": 0.2,
            "stress_area": {"value": geometry["stress_area"], "unit": "mm**2"},
            "yield_strength": "640 MPa",
            "thread_torque": {"value": tightening["thread_torque"], "unit": "N*m"},
        },
    )
    values = _values(stress)
    assert 1.0 < values["yield_safety_factor"] < 2.0
    assert values["assembly_equivalent_stress"] > tightening["preload"] / geometry["stress_area"]
    assert stress["warnings"] == []


def test_torque_and_energy_units_are_not_confused_with_force():
    result = api.run_calculation("mechanical/B-02-long", {**LONG, "torque": "80 N"})
    assert result["error"]["code"] == "wrong_dimension"


SCATTER = {
    **LONG,
    "thread_friction_min": 0.10,
    "thread_friction_max": 0.16,
    "bearing_friction_min": 0.10,
    "bearing_friction_max": 0.16,
    "torque": "80 N*m",
    "torque_tolerance": 0.1,
}
for _key in ("thread_friction", "bearing_friction"):
    SCATTER.pop(_key)


def test_preload_scatter_limits_match_the_long_form():
    scatter = _values(api.run_calculation("mechanical/B-03", SCATTER))
    low = _values(
        api.run_calculation(
            "mechanical/B-02-long", {**LONG, "thread_friction": 0.16, "bearing_friction": 0.16, "torque": "72 N*m"}
        )
    )
    high = _values(
        api.run_calculation(
            "mechanical/B-02-long", {**LONG, "thread_friction": 0.10, "bearing_friction": 0.10, "torque": "88 N*m"}
        )
    )
    assert scatter["preload_min"] == pytest.approx(low["preload"], rel=1e-12)
    assert scatter["preload_max"] == pytest.approx(high["preload"], rel=1e-12)
    assert scatter["preload_min"] < scatter["preload_nominal"] < scatter["preload_max"]
    assert scatter["tightening_factor"] == pytest.approx(high["preload"] / low["preload"], rel=1e-12)


STRIP = {
    "nominal_diameter": "12 mm",
    "engagement_length": "10 mm",
    "external_shear_strength": "480 MPa",
    "internal_shear_strength": "300 MPa",
}


def test_thread_stripping_defaults_are_declared_and_tolerances_reduce_strength():
    basic = api.run_calculation("mechanical/B-07", STRIP)
    assert {d["param"] for d in basic["defaults_used"]} == {
        "pitch",
        "internal_minor_diameter_max",
        "external_pitch_diameter_min",
        "external_major_diameter_min",
        "internal_pitch_diameter_max",
    }
    assert "basic_dimensions_used" in [w["code"] for w in basic["warnings"]]
    assert "safety_factor" not in basic["results"]
    toleranced = api.run_calculation(
        "mechanical/B-07",
        {
            **STRIP,
            "internal_minor_diameter_max": "10.441 mm",
            "external_pitch_diameter_min": "10.679 mm",
            "external_major_diameter_min": "11.701 mm",
            "internal_pitch_diameter_max": "11.063 mm",
        },
    )
    assert _values(toleranced)["strip_force"] < _values(basic)["strip_force"]
    assert basic["result_hash"] != toleranced["result_hash"]


def test_thread_stripping_scales_linearly_with_engagement_and_inch_input_works():
    one = _values(api.run_calculation("mechanical/B-07", STRIP))
    two = _values(api.run_calculation("mechanical/B-07", {**STRIP, "engagement_length": "15 mm"}))
    assert two["strip_force"] == pytest.approx(1.5 * one["strip_force"], rel=1e-12)
    inch = api.run_calculation(
        "mechanical/B-07",
        {
            "nominal_diameter": "0.5 in",
            "pitch": {"value": 1 / 13, "unit": "in"},
            "engagement_length": "0.5 in",
            "external_shear_strength": "70 ksi",
            "internal_shear_strength": "40 ksi",
        },
        output_units={"strip_force": "lbf"},
    )
    assert inch["status"] == "ok" and inch["results"]["strip_force"]["unit"] == "lbf"


def test_thread_stripping_rejects_implausible_limit_diameters():
    result = api.run_calculation("mechanical/B-07", {**STRIP, "external_major_diameter_min": "10.5 mm"})
    assert result["status"] == "error" and result["error"]["code"] == "out_of_scope" and result["error"]["hint"]


def test_load_introduction_factor_table_is_monotonic():
    from calcbasis_mechanical.threaded.b59_load_introduction_factor import TABLE

    for joint, rows in TABLE.items():
        for row in rows:
            assert list(row) == sorted(row, reverse=True)  # n does not rise with a_k/h
        for index, column in enumerate(zip(*rows, strict=True)):
            if (joint, index) == ("SV6", 2):  # the published table has 0.10 then 0.11 here
                continue
            assert list(column) == sorted(column, reverse=True)  # nor with l_A/h
    corner = [rows[0][0] for rows in TABLE.values()]
    assert corner == sorted(corner, reverse=True)  # and falls from SV1 to SV6

from app import agent, tools


def test_data_valid():
    assert tools.validate(tools.load())["ok"]


def test_largest_jump_is_2025():
    j = max(tools.yoy(tools.load()), key=lambda x: x["delta_pp"])
    assert (j["dari"], j["ke"], j["delta_pp"], j["delta_daerah"]) == (2024, 2025, 3.7, 19)


def test_extremes():
    e = tools.extremes(tools.load())
    assert e["terendah"]["tahun"] == 2024 and e["tertinggi"]["tahun"] == 2018


def test_validate_detects_bad_percent():
    rows = tools.load()
    rows[3]["persen"] = 99.0
    assert not tools.validate(rows)["ok"]


def test_report_without_llm_is_rule_based(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    r = agent.analyze()
    assert r["mode"] == "aturan" and "+3.7 pp" in r["report"] and r["data_ok"]


def test_llm_failure_falls_back(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "x")
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:1/v1")
    assert agent.analyze()["mode"] == "aturan"


def test_grounded_accepts_tool_numbers_and_flags_unknown():
    rows = tools.load()
    res = {"forecast": tools.forecast(rows)}
    assert agent.grounded("turun ke 13,37% dan 12,06%", rows, res) == []
    assert agent.grounded("naik ke 99,5%", rows, res) == ["99,5"]

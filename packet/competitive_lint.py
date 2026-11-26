import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "competitive_research.json"), encoding="utf-8"))
BP = json.load(open(os.path.join(HERE, "best_practice_adoption.json"), encoding="utf-8"))
VALID = {"STRONG", "PARTIAL", "ABSENT"}
CRIT = D["criteria"]
checks = []


def add(cid, name, ok, detail):
    checks.append({"id": cid, "name": name, "passed": bool(ok), "detail": detail})


add("K01", "22 platform rows", len(D["platforms"]) == 22, len(D["platforms"]))
add("K02", "every platform covers all criteria",
    all(set(p["claims"]) == set(CRIT) for p in D["platforms"]),
    [p["id"] for p in D["platforms"] if set(p["claims"]) != set(CRIT)])
add("K03", "every platform has a public https source",
    all(p["urls"] and any(u.startswith("https://") for u in p["urls"]) for p in D["platforms"]), None)
add("K04", "claim labels are only STRONG/PARTIAL/ABSENT",
    all(v in VALID for p in D["platforms"] for v in p["claims"].values()), None)
add("K05", "positioning states where we lag",
    len(D["positioning"]["where_we_lag"]) >= 4 and len(D["positioning"]["where_we_lead"]) >= 4,
    {"lead": len(D["positioning"]["where_we_lead"]), "lag": len(D["positioning"]["where_we_lag"])})
add("K06", "standards are separated from platforms",
    len(D["standards"]) >= 3, len(D["standards"]))
add("K07", "method discloses no independent benchmark",
    "not verified performance" in D["method"], D["method"])
add("K08", "best-practice adoption has all three statuses",
    {b["status"] for b in BP["items"]} == {"ADOPTED", "PARTIAL", "NOT_ADOPTED"},
    BP["counts"])
add("K09", "best-practice counts match items",
    BP["counts"] == {s: sum(1 for b in BP["items"] if b["status"] == s)
                     for s in ("ADOPTED", "PARTIAL", "NOT_ADOPTED")}, BP["counts"])

out = {"schema": "uibc-competitive-validation/2",
       "checks_total": len(checks), "checks_passed": sum(1 for c in checks if c["passed"]),
       "platforms": len(D["platforms"]), "criteria": len(CRIT), "checks": checks}
with open(os.path.join(HERE, "competitive_validation.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("%d/%d" % (out["checks_passed"], out["checks_total"]))
for c in checks:
    if not c["passed"]:
        print("FAIL", c)

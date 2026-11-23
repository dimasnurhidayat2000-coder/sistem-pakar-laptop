import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from inference_engine import load_knowledge_base, diagnosa

kb = load_knowledge_base()
rule_by_then = {r["then"]: r for r in kb["rules"]}

def resolve_gejala(kode, _seen=None):
    if _seen is None:
        _seen = set()
    if kode.startswith("G"):
        return {kode}
    if kode in _seen:
        return set()
    _seen.add(kode)
    rule = rule_by_then.get(kode)
    if rule is None:
        return set()
    hasil = set()
    for cond in rule["if"]:
        hasil |= resolve_gejala(cond, _seen)
    return hasil

rule_tests = []
for rule in kb["rules"]:
    gejala_dibutuhkan = set()
    for cond in rule["if"]:
        gejala_dibutuhkan |= resolve_gejala(cond)
    rule_tests.append({"nama": f"Rule {rule['id']}", "input": sorted(gejala_dibutuhkan), "expect_fact": rule["then"]})

extra_tests = [
    {"nama": "Gejala tidak membentuk pola apa pun", "input": ["G02"], "expect_kerusakan_kosong": True},
    {"nama": "Gejala memicu >1 diagnosis (speaker)", "input": ["G15", "G16"], "expect_min_hasil": 1},
    {"nama": "Tidak ada gejala dipilih", "input": [], "expect_kerusakan_kosong": True},
    {"nama": "Kombinasi lengkap power/kelistrikan", "input": ["G01", "G02", "G05", "G20", "G24"], "expect_min_hasil": 2},
]

all_tests = rule_tests + extra_tests
results = []
for t in all_tests:
    hasil = diagnosa(t["input"], kb)
    kode_hasil = sorted(k["kode"] for k in hasil["hasil_kerusakan"])
    wm = hasil["working_memory"]
    if "expect_fact" in t:
        passed = t["expect_fact"] in wm
    elif t.get("expect_kerusakan_kosong"):
        passed = len(kode_hasil) == 0
    else:
        passed = len(kode_hasil) >= t.get("expect_min_hasil", 0)
    results.append({"nama": t["nama"], "status": "PASS" if passed else "FAIL", "hasil": kode_hasil})

total = len(results)
lulus = sum(1 for r in results if r["status"] == "PASS")
print(f"Total: {total}, Lulus: {lulus}, Gagal: {total-lulus}")
for r in results:
    if r["status"] == "FAIL":
        print("FAIL:", r)
print("SEMUA LULUS" if lulus == total else "ADA YANG GAGAL")

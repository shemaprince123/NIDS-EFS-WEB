"""
NIDS-EFS v4 annual cost calculator.

Uses the cost constants and measured metrics stored in data/benchmark.json
(written by build_web_data.py from nids_efs_core.py), so its numbers are the
same as the CLI and the web page. It only adds a breakdown and lets you try
other traffic volumes or retraining frequencies.

Examples:
    python tco_calculator.py
    python tco_calculator.py --dataset CICIoT2023 --daily-flows 50000000
    python tco_calculator.py --retrains 52
"""
import argparse
import json
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "data" / "benchmark.json").read_text())
CM = DATA["cost_model"]


def breakdown(model, m, daily_flows, retrains):
    hardware = CM["SERVER_COST_USD"] / CM["SERVER_LIFE_YEARS"]
    salary = CM["SALARY_ML_SPECIAL"] if model in CM["DEEP_MODELS"] else CM["SALARY_GENERALIST"]
    staff = CM["STAFF_SHARE"] * salary
    infer_s = daily_flows * 365 / m["throughput_rps"] if m["throughput_rps"] > 0 else 0.0
    kwh = (m["training_time_s"] * retrains + infer_s) * CM["SERVER_WATTS"] / 3.6e6
    energy = kwh * CM["TARIFF_USD_PER_KWH"]
    return hardware, staff, energy, hardware + staff + energy


def main():
    p = argparse.ArgumentParser(description="NIDS-EFS v4 annual cost estimate")
    p.add_argument("--dataset", default="ALL", choices=list(DATA["profiles"]))
    p.add_argument("--daily-flows", type=float, default=CM["DEFAULT_DAILY_FLOWS"])
    p.add_argument("--retrains", type=int, default=CM["RETRAINS_PER_YEAR"],
                   help="Retraining runs per year")
    a = p.parse_args()
    rows = DATA["profiles"][a.dataset]
    print(f"\nAnnual cost estimate (USD), profile {a.dataset}, "
          f"{a.daily_flows:,.0f} flows/day, {a.retrains} retrains/year")
    print(f"Server ${CM['SERVER_COST_USD']:,} over {CM['SERVER_LIFE_YEARS']} years | "
          f"{CM['SERVER_WATTS']} W | ${CM['TARIFF_USD_PER_KWH']}/kWh | "
          f"staff {CM['STAFF_SHARE']:.0%} of salary\n")
    print(f"{'Model':<18}{'Hardware':>10}{'Staffing':>10}{'Energy':>10}{'Total':>10}")
    out = sorted(((mdl, *breakdown(mdl, m, a.daily_flows, a.retrains))
                  for mdl, m in rows.items()), key=lambda r: r[4])
    for mdl, hw, st, en, tot in out:
        print(f"{mdl:<18}{hw:>10,.0f}{st:>10,.0f}{en:>10,.2f}{tot:>10,.0f}")
    print("\nThe estimate is reported beside the AHP score and is not part of it.")


if __name__ == "__main__":
    main()

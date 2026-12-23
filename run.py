"""Run everything: python run.py"""
import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "pipeline"))
import generate
import recall_list


def main():
    generate.main()
    con = duckdb.connect()
    for f in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(f.read_text(encoding="utf-8").replace("$RAW", (ROOT / "data" / "raw").as_posix()))
    truth, bad = json.loads((ROOT / "data" / "truth.json").read_text()), 0
    one = lambda sql: con.sql(sql).fetchall()[0][0]

    def check(name, ok):
        nonlocal bad
        bad += not ok
        print(("ok    " if ok else "FAIL  ") + name)

    check(f"every car is there once ({truth['cars']:,})", one("select count(*) from cars") == one("select count(distinct vin) from cars") == truth["cars"])
    check("repeated log lines are gone", one("select count(*) from fact_line") == truth["log"])
    check("the log and the car list agree on how many cars were built", abs(one("select sum(cars) from fact_line where station = 'Assembly'") - truth["cars"]) < 1)
    gain = truth["gain"]
    check("the busiest station is the one that gives the most cars when it never stops", one("select arg_max(station, busy) from stations") == max(gain, key=gain.get))
    check(f"we find the bad batches, and no others ({', '.join(truth['bad_lots'])})", one("select list(lot_id order by lot_id) from lots where bad") == truth["bad_lots"])
    check(f"the recall list holds every car with a bad seal that left ({truth['shipped_bad']:,})", one("select count(*) from recall") == truth["shipped_bad"])
    out = ROOT / "data" / "report"
    out.mkdir()
    con.execute("create table whatif as select * from (values " + ", ".join(f"('{k}', {v})" for k, v in gain.items()) + ") t(station, gain)")
    con.execute("create table by_month as select month, month_name, shift, count(*) as cars, count(*) filter (failed_test) as failed, count(*) filter (failed_test and not bad_lot) as failed_other, count(*) filter (not bad_lot) as cars_other from cars group by all")
    con.execute("create table towns as select dealer_town as town, model, count(*) as cars, count(*) filter (already_back) as back from recall group by all")
    con.execute("create table hours as select hour(stamp) as hour, station, state, count(*) * 5.0 / 60 as hours from fact_line group by all")
    con.execute("create table line as select s.*, gain, gain * (select count(*) from cars) as more_cars, coalesce(cars_waiting, 0) as cars_waiting from stations s join whatif using (station) left join waiting using (station)")
    for t in ("line", "station_time", "lots", "suspects", "by_month", "towns", "hours"):
        con.execute(f"copy (from {t} order by all) to '{(out / (t + '.parquet')).as_posix()}' (format parquet)")
    n = recall_list.write(con, ROOT / "analysis" / "recall_list.xlsx")
    print(f"recall_list.xlsx: {n:,} cars")
    lines = ["# Results", "", "Written by `run.py` from `analysis/queries.sql`.", ""]
    for part in (ROOT / "analysis" / "queries.sql").read_text(encoding="utf-8").split(";\n"):
        if part.strip():
            head, sql = part.strip().split("\n", 1)
            title, *cols = [x.strip() for x in head.removeprefix("--").split("|")]
            lines += [f"## {title}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols), *("| " + " | ".join("-" if v is None else str(v) for v in r) + " |" for r in con.sql(sql).fetchall()), ""]
    (ROOT / "analysis" / "results.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())

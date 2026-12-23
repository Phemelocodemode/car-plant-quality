"""Write what the plant's systems would send: one file from each system, with the usual mess.

line_log.csv   the state of each station every five minutes, with some lines sent twice
cars.csv       one line for each car: when it was finished, and the batch of door seals in it
lots.csv       door seal batches: supplier and first day of use. Supplier names are spelt in different ways
water_test.csv the test at the end of the line. Pass or fail
opening_stock.csv  cars waiting between stations on the first morning
claims.csv     cars that came back from customers, with the complaint in the dealer's words
"""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

import world

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
LAST = pd.Timestamp("2026-11-30")


def main():
    shutil.rmtree(ROOT / "data", ignore_errors=True)
    RAW.mkdir(parents=True)
    state, made, c, lots = world.cars()
    rng = np.random.default_rng(world.SEED + 2)
    n = len(state)
    at = (world.DAYS[np.arange(n) // world.PER_DAY] + pd.to_timedelta(360 + (np.arange(n) % world.PER_DAY) * world.STEP, unit="min")).strftime("%Y-%m-%d %H:%M")
    words = np.array(["RUN", "STOPPED", "WAITING", "BLOCKED"])
    log = pd.concat([pd.DataFrame(dict(time=at, station=s, state=words[state[:, i]], cars=made[:, i])) for i, s in enumerate(world.STATIONS)], ignore_index=True)
    log = pd.concat([log, log.sample(frac=.01, random_state=1)]).sample(frac=1, random_state=2)
    save = lambda d, f: d.to_csv(RAW / f, index=False, lineterminator="\n")
    save(log, "line_log.csv")
    save(pd.DataFrame(dict(vin=c.vin, finished=c["at"].dt.strftime("%Y-%m-%d %H:%M"), model=c.model, seal_lot=c.lot, dealer_town=c.town)), "cars.csv")
    spell = {"Kestrel Seals": ["Kestrel Seals", "KESTREL SEALS", "Kestrel Seals (Pty) Ltd"], "Baobab Rubber": ["Baobab Rubber", "baobab rubber ", "Baobab Rubber (Pty) Ltd"]}
    save(pd.DataFrame(dict(lot=lots.lot, supplier=[spell[s][rng.integers(3)] for s in lots.supplier], first_used=lots.first_used.dt.date)), "lots.csv")
    save(pd.DataFrame(dict(vin=c.vin, result=np.where(c.caught, "FAIL", "PASS"))), "water_test.csv")
    k = c[c.claimed].copy()
    k["date"] = k.day + pd.to_timedelta(k.claim_days, unit="D")
    k = k[k.date <= LAST]
    leak = ["Water inside front door", "Wet carpet after rain", "Door leaks in car wash", "water on floor mat, driver side"]
    other = ["Radio resets", "Rattle in dashboard", "Aircon noisy", "Scratch on bumper", "Battery flat"]
    o = c.sample(900, random_state=4)
    claims = pd.concat([pd.DataFrame(dict(vin=k.vin, date=k.date, complaint=rng.choice(leak, len(k)))),
                        pd.DataFrame(dict(vin=o.vin, date=o.day + pd.to_timedelta(rng.integers(10, 150, len(o)), unit="D"), complaint=rng.choice(other, len(o))))])
    claims = claims[claims.date <= LAST].sort_values(["date", "vin"])
    claims["date"] = claims.date.dt.date
    save(claims, "claims.csv")
    save(pd.DataFrame(dict(before=["Paint", "Assembly"], cars=[35, 20])), "opening_stock.csv")
    base = made[:, 2].sum()
    shipped = c.bad & ~c.caught
    truth = dict(cars=len(c), log=3 * n, bad_lots=sorted(lots.lot[lots.bad]), shipped_bad=int(shipped.sum()), leaking_out=int((shipped & c.leaks).sum()),
                 gain={s: float(world.line(i)[1][:, 2].sum() / base - 1) for i, s in enumerate(world.STATIONS)})
    (ROOT / "data" / "truth.json").write_text(json.dumps(truth, indent=1))
    print(f"generate: {len(c):,} cars, {len(log):,} log lines, {len(claims):,} claims")


if __name__ == "__main__":
    main()

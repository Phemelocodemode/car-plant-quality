"""A made-up South African car plant, January to November 2026. No real plant, car or supplier is in here.

Built into it, for the pipeline to find:
  1. The body shop stops most often, but the paint shop is the slowest station. Only what holds up paint costs cars.
  2. From August more doors leak on the evening shift. The shift isn't the cause: it gets most of four bad batches of door seals.
  3. The water test at the end misses 4 in 10 leaks, so some of those cars are already with customers.
"""
import numpy as np
import pandas as pd

SEED = 10_110
DAYS = pd.bdate_range("2026-01-12", "2026-11-27")
STEP = 5                                                    # minutes
PER_DAY = 192                                               # two shifts, 06:00 to 22:00
STATIONS = ["Body", "Paint", "Assembly"]
SPEED = np.array([3.0, 2.2, 2.8])                           # cars in five minutes, when it runs
STOP = [(.0125, 60), (.0055, 85), (.0050, 50)]              # chance of a stop in five minutes, and its usual length in minutes
ROOM = [70, 45]                                             # cars that fit between two stations
LOT = 900                                                   # door seal sets in one batch
SUPPLIERS = ["Kestrel Seals", "Baobab Rubber"]
LEAK, BAD_LEAK, SEEN = .011, .17, .60
BAD_FROM = "2026-08-03"


def line(fix=None):
    """Run the line. fix: a station that never stops. The luck of the others stays the same."""
    rng = np.random.default_rng(SEED)
    n = len(DAYS) * PER_DAY
    luck, size = rng.random((n, 3)), rng.lognormal(0, .7, (n, 3))
    down, wait = np.zeros(3, int), [35.0, 20.0]
    state, made = np.zeros((n, 3), np.int8), np.zeros((n, 3))    # 0 runs, 1 stopped, 2 waits for cars, 3 no room for the next car
    for i in range(n):
        for s in range(3):
            if down[s] == 0 and luck[i, s] < STOP[s][0] and s != fix:
                down[s] = max(1, round(STOP[s][1] * size[i, s] / STEP))
        for s in (2, 1, 0):                                 # from the end, so that room opens up first
            if down[s] > 0:
                state[i, s] = 1
                down[s] -= 1
                continue
            can = SPEED[s]
            if s > 0 and wait[s - 1] < can:
                state[i, s] = 2
                continue
            if s < 2 and wait[s] + can > ROOM[s]:
                state[i, s] = 3
                continue
            made[i, s] = can
            if s > 0:
                wait[s - 1] -= can
            if s < 2:
                wait[s] += can
    return state, made


def cars():
    state, made = line()
    rng = np.random.default_rng(SEED + 1)
    total = np.floor(np.cumsum(made[:, 2])).astype(int)
    count = np.diff(np.r_[0, total])
    step = np.repeat(np.arange(len(count)), count)
    c = pd.DataFrame(dict(step=step, day=DAYS[step // PER_DAY], evening=(step % PER_DAY) >= PER_DAY // 2))
    c["at"] = c.day + pd.to_timedelta(360 + (c.step % PER_DAY) * STEP + rng.integers(0, 5, len(c)), unit="min")
    c = c.sort_values("at", kind="stable").reset_index(drop=True)
    lots, lot_of = [], np.empty(len(c), object)
    start = int(np.searchsorted(c.day.to_numpy(), np.datetime64(BAD_FROM)))
    for e in (False, True):                                 # each shift has its own rack, and empties one batch before the next
        idx = np.flatnonzero(c.evening.to_numpy() == e)
        for k, i in enumerate(range(0, len(idx), LOT)):
            rack = idx[i:i + LOT]
            name = f"S{2600 + len(lots):04d}"
            sup = SUPPLIERS[int(rng.random() < (.60 if e else .35))]
            lots.append([name, sup, c.day[rack[0]], False, e, rack[0]])
            lot_of[rack] = name
    lots = pd.DataFrame(lots, columns=["lot", "supplier", "first_used", "bad", "evening", "first"])
    late = lots[lots["first"] >= start]
    bad = list(late[late.evening].index[[0, 2, 4]]) + list(late[~late.evening].index[[2]])
    lots.loc[bad, ["bad", "supplier"]] = [True, "Baobab Rubber"]
    c["lot"] = lot_of
    c["bad"] = c.lot.map(lots.set_index("lot").bad)
    c["leaks"] = rng.random(len(c)) < np.where(c.bad, BAD_LEAK, LEAK)
    c["caught"] = c.leaks & (rng.random(len(c)) < SEEN)
    c["vin"] = [f"AHM26{i:07d}" for i in range(1, len(c) + 1)]
    c["claimed"] = c.leaks & ~c.caught & (rng.random(len(c)) < .55)
    c["claim_days"] = rng.gamma(3, 16, len(c)).astype(int) + 7
    c["model"] = rng.choice(["Hatch", "Sedan", "Bakkie"], len(c), p=[.35, .2, .45])
    c["town"] = rng.choice(["Pretoria", "Johannesburg", "Cape Town", "Durban", "Gqeberha", "Bloemfontein", "Polokwane", "Mbombela"], len(c), p=[.2, .24, .16, .14, .07, .07, .06, .06])
    return state, made, c, lots


if __name__ == "__main__":
    state, made, c, lots = cars()
    print(len(c), "cars", {s: [round(float((state[:, i] == k).mean()), 3) for k in range(4)] for i, s in enumerate(STATIONS)})
    base = made[:, 2].sum()
    print({s: round(float(line(i)[1][:, 2].sum() / base - 1), 4) for i, s in enumerate(STATIONS)})
    a = c[c.day >= BAD_FROM]
    print(a.groupby("evening").agg(n=("vin", "size"), caught=("caught", "mean"), bad=("bad", "mean")), a.groupby(["bad", "evening"]).caught.agg(["mean", "size"]))
    print(lots[lots.bad], (c.bad).sum(), (c.bad & c.leaks & ~c.caught).sum(), c.claimed.sum(), len(a))

# Results

Written by `run.py` from `analysis/queries.sql`.

## Which station holds the line back?

| Station | Stops | Hours stopped | Busy (running or stopped) | Held up by a neighbour | Cars waiting in front of it | More cars if it never stopped |
|---|---|---|---|---|---|---|
| Body | 473 | 601 | 79% | 21% | - | +2.6% |
| Paint | 216 | 420 | 97% | 3% | 56 | +12.3% |
| Assembly | 186 | 196 | 73% | 27% | 6 | +0.6% |

## Who is to blame for the leaks since August? Share of cars that fail the water test

| Suspect | Who | Cars | Fail | Fail without the four bad batches |
|---|---|---|---|---|
| Supplier | Baobab Rubber | 13,027 | 3.2% | 0.7% |
| Supplier | Kestrel Seals | 17,709 | 0.7% | 0.7% |
| Shift | Evening | 15,258 | 2.3% | 0.7% |
| Shift | Morning | 15,478 | 1.2% | 0.7% |
| Batch | Four batches | 3,600 | 9.9% | - |
| Batch | All other batches | 27,136 | 0.7% | 0.7% |

## The four batches

| Batch | Supplier | Mostly used by | First used | Cars | Fail | Usual |
|---|---|---|---|---|---|---|
| S2677 | Baobab Rubber | Evening shift | 2026-08-06 | 900 | 9.8% | 0.7% |
| S2679 | Baobab Rubber | Evening shift | 2026-08-20 | 900 | 10.6% | 0.7% |
| S2632 | Baobab Rubber | Morning shift | 2026-08-21 | 900 | 9.2% | 0.7% |
| S2681 | Baobab Rubber | Evening shift | 2026-09-04 | 900 | 9.9% | 0.7% |

## Which cars have to come back?

| Cars built with those seals | Caught at the plant | Left the plant | Owners who already complained | Share of all cars since August |
|---|---|---|---|---|
| 3,600 | 355 | 3,245 | 118 | 11% |

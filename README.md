# Car plant quality: the real bottleneck, the leaking doors, and which cars have to come back

A SQL star schema, a Power BI report and an Excel recall list for a made-up South African car plant: 83,227 cars, January to
November 2026. Built with Python, **DuckDB SQL**, **Power BI** and **Excel**.

**The data is synthetic.** `pipeline/world.py` invents the plant, every car and both suppliers. Built with AI assistance (Claude
Code).

![Power BI: three stations on a line, with cars piling up in front of the paint shop](docs/report-page-1.png)

## The main findings

**1. The station that breaks down most isn't the one to fix.** The body shop was down for 601 hours, the paint shop for 420. But
56 cars usually wait in front of the paint shop, and only 6 in front of assembly. If paint never broke down, the plant would
build 12.3% more cars. If the body shop never broke down: 2.6%.

**2. The evening shift didn't cause the leaks.** Since August their cars fail the water test almost twice as often (2.3% against
1.2%), and one supplier looks more than four times worse than the other. Both differences come from **four bad batches of door seals**, three
of which went to the evening shift. Without those batches, both shifts and both suppliers are at 0.7%.

**3. The plant has to call in 3,245 cars, not 30,000.** These have a seal from a bad batch, passed the test and left the plant.
118 owners have already complained about water. The dealers get [a list in Excel](analysis/recall_list.xlsx) with a status for each
car.

All results: [analysis/results.md](analysis/results.md). The questions in SQL: [analysis/queries.sql](analysis/queries.sql)

## How it works

| Part | What it does |
|---|---|
| `pipeline/generate.py` | Writes the files that the plant's systems would send, with repeated log lines, supplier names spelt in different ways, and complaints in the dealer's words |
| `sql/1_clean.sql` | A star schema: cars and station time as facts, with days and seal batches around them |
| `sql/2_line.sql` | How each station spends its time, and how many cars wait in front of it |
| `sql/3_leaks.sql` | Finds batches that fail far too often, then compares shifts and suppliers with and without them |
| `pipeline/recall_list.py` | The Excel list, with formulas, a drop-down status and colours |
| `run.py` | Runs everything and compares the answers with what the generator knows |

The generator can run the same plant again with a station that never breaks down. That's how the "12.3% more cars" is measured, and
it's also a check: the station that the SQL calls the bottleneck has to be the one that gives the most cars.

## The Power BI report

[`powerbi/CarPlant.pbip`](powerbi/) has three pages. The factory, doors and car park are drawn by DAX measures, with no custom
visuals. A button on page 2 takes the four bad batches out, and the difference between the shifts disappears.

![Power BI: six car doors filled with water, by shift, supplier and batch](docs/report-page-2.png)
![Power BI: a car park with the cars that have to come back](docs/report-page-3.png)

## Limits

- I wrote the data generator, so the four batches stand out more clearly than they would in real life.
- The plant runs in steps of five minutes, and a real line has far more than three stations.
- No station can be made to never break down. The extra cars are the most you could win, not a forecast.

## Run it

Tested with Python 3.13 on Windows and Linux. It takes about ten seconds.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

To open the report, set the `DataFolder` parameter in Power BI to the full path of your `data\report` folder.

-- How each station spends its time.
create or replace table station_time as
select station, state, count(*) * 5 / 60 as hours, count(*)::double / sum(count(*)) over (partition by station) as share from fact_line group by 1, 2;

-- The bottleneck is the station that others wait for. Body gets blocked by what comes after it, Assembly waits for what comes before it.
-- Its own share of lost time says little: what counts is the time when it runs or is stopped, not held up by a neighbour.
create or replace table stations as
with stops as (select station, count(*) as stops from (select station, state, lag(state) over (partition by station order by stamp) as before from fact_line) where state = 'STOPPED' and before is distinct from 'STOPPED' group by 1)
select station, sum(share) filter (state in ('RUN', 'STOPPED')) as busy, coalesce(sum(share) filter (state in ('WAITING', 'BLOCKED')), 0) as held_up, sum(hours) filter (state = 'STOPPED') as stopped_hours, max(stops) as stops,
    sum(share) filter (state = 'RUN') as running
from station_time join stops using (station) group by 1;

-- Cars that wait in front of a station: what the station before it made, less what it took.
create or replace table waiting as
with made as (select stamp, station, sum(cars) over (partition by station order by stamp) as made from fact_line)
select b.station, avg(o.cars + a.made - b.made) as cars_waiting
from made a join made b using (stamp) join read_csv('$RAW/opening_stock.csv') o on o.before = b.station
where (a.station, b.station) in (('Body', 'Paint'), ('Paint', 'Assembly')) group by 1;

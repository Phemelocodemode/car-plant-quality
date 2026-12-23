-- The star schema: two fact tables (cars, station minutes) around days, batches and stations.
create or replace table dim_lot as
select lot as lot_id, case when lower(supplier) like 'baobab%' then 'Baobab Rubber' else 'Kestrel Seals' end as supplier, first_used from read_csv('$RAW/lots.csv');

create or replace table fact_car as
with leak as (select vin, min(date) as came_back from read_csv('$RAW/claims.csv') where regexp_matches(lower(complaint), 'water|wet|leak') group by 1)
select c.vin, c.finished::timestamp as finished_at, c.finished::date as day, if(hour(c.finished::timestamp) >= 14, 'Evening', 'Morning') as shift, c.model, c.seal_lot as lot_id, c.dealer_town,
    t.result = 'FAIL' as failed_test, leak.came_back
from read_csv('$RAW/cars.csv') c join read_csv('$RAW/water_test.csv') t using (vin) left join leak using (vin);

create or replace table fact_line as
select distinct time::timestamp as stamp, time::date as day, if(hour(time::timestamp) >= 14, 'Evening', 'Morning') as shift, station, state, cars::double as cars from read_csv('$RAW/line_log.csv');

create or replace table dim_day as
select day, month(day) as month, strftime(day, '%b') as month_name, day >= date '2026-08-03' as after_leaks_began from (select distinct day from fact_line);

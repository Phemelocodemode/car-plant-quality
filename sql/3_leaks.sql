-- Leaks by batch, from August. Which batches fail far more often than the rest?
create or replace table lots as
with l as (select lot_id, supplier, count(*) as cars, count(*) filter (failed_test) as failed, count(*) filter (shift = 'Evening') > count(*) / 2 as evening, min(day) as first_day from fact_car join dim_lot using (lot_id) join dim_day using (day) where after_leaks_began group by all),
m as (select median(failed / cars) filter (cars >= 200) as usual from l)
select l.*, failed / cars as fail_rate, usual, (failed - cars * usual) / sqrt(cars * usual * (1 - usual)) as how_odd, how_odd > 6 as bad from l, m;

create or replace table cars as
select f.*, supplier, coalesce(l.bad, false) and d.after_leaks_began as bad_lot, d.month, d.month_name, d.after_leaks_began
from fact_car f join dim_lot using (lot_id) join dim_day d using (day) left join (select lot_id, bad from lots) l using (lot_id);

-- The same leaks looked at from three sides. Take the bad batches out, and the shift and the supplier stop mattering.
create or replace table suspects as
with x as (select 'Shift' as suspect, shift as who, * from cars where after_leaks_began union all select 'Supplier', supplier, * from cars where after_leaks_began union all select 'Batch', if(bad_lot, 'Four batches', 'All other batches'), * from cars where after_leaks_began)
select suspect, who, count(*) as cars, avg(failed_test::int) as fail_rate, avg(failed_test::int) filter (not bad_lot) as without_bad from x group by all;

-- Cars with a seal from a bad batch that passed the test and left the plant.
create or replace table recall as
select vin, model, dealer_town, finished_at, lot_id, came_back, came_back is not null as already_back from cars where bad_lot and not failed_test;

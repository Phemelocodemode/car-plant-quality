-- Which station holds the line back? | Station | Stops | Hours stopped | Busy (running or stopped) | Held up by a neighbour | Cars waiting in front of it | More cars if it never stopped
select station, stops, format('{:.0f}', stopped_hours), format('{:.0f}%', 100 * busy), format('{:.0f}%', 100 * held_up), coalesce(format('{:.0f}', cars_waiting), '-'), format('+{:.1f}%', 100 * gain) from stations join whatif using (station) left join waiting using (station) order by stopped_hours desc;

-- Who is to blame for the leaks since August? Share of cars that fail the water test | Suspect | Who | Cars | Fail | Fail without the four bad batches
select suspect, who, format('{:,}', cars), format('{:.1f}%', 100 * fail_rate), coalesce(format('{:.1f}%', 100 * without_bad), '-') from suspects order by suspect desc, fail_rate desc;

-- The four batches | Batch | Supplier | Mostly used by | First used | Cars | Fail | Usual
select lot_id, supplier, if(evening, 'Evening shift', 'Morning shift'), first_day, cars, format('{:.1f}%', 100 * fail_rate), format('{:.1f}%', 100 * usual) from lots where bad order by first_day;

-- Which cars have to come back? | Cars built with those seals | Caught at the plant | Left the plant | Owners who already complained | Share of all cars since August
select format('{:,}', count(*) filter (bad_lot)), count(*) filter (bad_lot and failed_test), format('{:,}', count(*) filter (bad_lot and not failed_test)), count(*) filter (bad_lot and not failed_test and came_back is not null), format('{:.0f}%', 100.0 * count(*) filter (bad_lot and not failed_test) / count(*)) from cars where after_leaks_began;

# Providence historical license table as an exclusion test

On 27 December 2026 the aggregate query for **Active Business Licenses in Providence** returned **1 rows**. The city marks this dataset as no longer updated. A current-market calculation must exclude this file. The small result is a warning to check the source before using the figures.

[Agency listing](https://data.providenceri.gov/d/ui7z-kv69) · [Agency field definitions](https://data.providenceri.gov/api/views/ui7z-kv69.json) · [Replay the live aggregate](https://data.providenceri.gov/resource/ui7z-kv69.json?%24select=count%28%2A%29+as+rows%2Ccount%28bus_lic_id%29+as+n0%2Ccount%28distinct+bus_lic_id%29+as+d0%2Ccount%28pm_id%29+as+n1%2Ccount%28distinct+pm_id%29+as+d1)

The publisher reported an update at 2021-12-18T13:00:15+00:00. This query ran at 2026-12-27T06:51:45+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `bus_lic_id` | 1 | 1 | 0 | 0 |
| `pm_id` | 1 | 1 | 0 | 0 |

## Interpretation

The field `bus_lic_id` has 1 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

The field `pm_id` has 1 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(bus_lic_id) as n0,
       count(distinct bus_lic_id) as d0,
       count(pm_id) as n1,
       count(distinct pm_id) as d1
```

The source dataset identifier is `ui7z-kv69`. The data publisher has not endorsed this independent analysis.

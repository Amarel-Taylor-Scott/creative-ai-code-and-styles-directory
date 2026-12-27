# New York City issued licenses and business identifiers

On 27 December 2026 the aggregate query for **Issued Licenses** returned **75,837 rows**. Grouping by business identifier changes the unit of the count. Keep the license and business dimensions separately. Distinct identifiers in an issued-license table cannot by themselves establish how many shops are open.

[Agency listing](https://data.cityofnewyork.us/d/w7w3-xahh) · [Agency field definitions](https://data.cityofnewyork.us/api/views/w7w3-xahh.json) · [Replay the live aggregate](https://data.cityofnewyork.us/resource/w7w3-xahh.json?%24select=count%28%2A%29+as+rows%2Ccount%28business_unique_id%29+as+n0%2Ccount%28distinct+business_unique_id%29+as+d0%2Ccount%28license_nbr%29+as+n1%2Ccount%28distinct+license_nbr%29+as+d1)

The publisher reported an update at 2026-12-25T20:30:47+00:00. This query ran at 2026-12-27T06:51:40+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `business_unique_id` | 75,837 | 66,903 | 0 | 8,934 |
| `license_nbr` | 75,837 | 75,836 | 0 | 1 |

## Interpretation

The field `business_unique_id` has 66,903 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 8,934.

The field `license_nbr` has 75,836 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 1.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(business_unique_id) as n0,
       count(distinct business_unique_id) as d0,
       count(license_nbr) as n1,
       count(distinct license_nbr) as d1
```

The source dataset identifier is `w7w3-xahh`. The data publisher has not endorsed this independent analysis.

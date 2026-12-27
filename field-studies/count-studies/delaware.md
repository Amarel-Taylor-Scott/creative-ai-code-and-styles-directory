# Delaware active license counts by identifier

On 27 December 2026 the aggregate query for **Delaware Business Licenses** returned **75,735 rows**. This is the open licensing table. It is separate from the corporation lookup tool. A repeat may represent a different category or another type of record. Test the definition before collapsing the data.

[Agency listing](https://data.delaware.gov/d/5zy2-grhr) · [Agency field definitions](https://data.delaware.gov/api/views/5zy2-grhr.json) · [Replay the live aggregate](https://data.delaware.gov/resource/5zy2-grhr.json?%24select=count%28%2A%29+as+rows%2Ccount%28license_number%29+as+n0%2Ccount%28distinct+license_number%29+as+d0%2Ccount%28category%29+as+n1%2Ccount%28distinct+category%29+as+d1)

The publisher reported an update at 2026-12-26T12:31:32+00:00. This query ran at 2026-12-27T06:52:50+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `license_number` | 75,735 | 74,125 | 0 | 1,610 |
| `category` | 75,735 | 85 | 0 | 75,650 |

## Interpretation

The field `license_number` has 74,125 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 1,610.

The field `category` has 85 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 75,650.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(license_number) as n0,
       count(distinct license_number) as d0,
       count(category) as n1,
       count(distinct category) as d1
```

The source dataset identifier is `5zy2-grhr`. The data publisher has not endorsed this independent analysis.

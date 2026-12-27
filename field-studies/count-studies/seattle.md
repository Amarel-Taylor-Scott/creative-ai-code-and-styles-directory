# Seattle business certificates and missing UBI values

On 27 December 2026 the aggregate query for **Active Business License Tax Certificate** returned **85,867 rows**. An exact join that requires a populated UBI would omit all rows with a missing UBI. Extra non-null rows show that more than one source row can map to one value. Preserve the city account numbers and summarize related rows before joining.

[Agency listing](https://data.seattle.gov/d/wnbq-64tb) · [Agency field definitions](https://data.seattle.gov/api/views/wnbq-64tb.json) · [Replay the live aggregate](https://data.seattle.gov/resource/wnbq-64tb.json?%24select=count%28%2A%29+as+rows%2Ccount%28city_account_number%29+as+n0%2Ccount%28distinct+city_account_number%29+as+d0%2Ccount%28ubi%29+as+n1%2Ccount%28distinct+ubi%29+as+d1)

The publisher reported an update at 2026-12-26T17:32:31+00:00. This query ran at 2026-12-27T06:51:43+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `city_account_number` | 85,867 | 85,867 | 0 | 0 |
| `ubi` | 78,851 | 77,865 | 7,016 | 986 |

## Interpretation

The field `city_account_number` has 85,867 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

The field `ubi` has 77,865 distinct non-null values and 7,016 null entries. The number of populated rows beyond the first appearance of each value is 986.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(city_account_number) as n0,
       count(distinct city_account_number) as d0,
       count(ubi) as n1,
       count(distinct ubi) as d1
```

The source dataset identifier is `wnbq-64tb`. The data publisher has not endorsed this independent analysis.

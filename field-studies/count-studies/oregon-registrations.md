# Oregon new business registration file and associated roles

On 27 December 2026 the aggregate query for **New Businesses Registered Last Month** returned **31,724 rows**. The source covers the preceding month. Count registry numbers to summarize the set of represented registrations. Keep associated roles separately. Never combine two retrievals of this rolling file without recording their coverage dates.

[Agency listing](https://data.oregon.gov/d/esjy-u4fc) · [Agency field definitions](https://data.oregon.gov/api/views/esjy-u4fc.json) · [Replay the live aggregate](https://data.oregon.gov/resource/esjy-u4fc.json?%24select=count%28%2A%29+as+rows%2Ccount%28registry_number%29+as+n0%2Ccount%28distinct+registry_number%29+as+d0%2Ccount%28associated_name_type%29+as+n1%2Ccount%28distinct+associated_name_type%29+as+d1)

The publisher reported an update at 2026-12-17T17:12:04+00:00. This query ran at 2026-12-27T06:51:53+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `registry_number` | 31,724 | 6,839 | 0 | 24,885 |
| `associated_name_type` | 31,724 | 14 | 0 | 31,710 |

## Interpretation

The field `registry_number` has 6,839 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 24,885.

The field `associated_name_type` has 14 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 31,710.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(registry_number) as n0,
       count(distinct registry_number) as d0,
       count(associated_name_type) as n1,
       count(distinct associated_name_type) as d1
```

The source dataset identifier is `esjy-u4fc`. The data publisher has not endorsed this independent analysis.

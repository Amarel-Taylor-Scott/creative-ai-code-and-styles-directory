# Oregon contractor license number check

On 27 December 2026 the aggregate query for **CCB Active Licenses** returned **56,583 rows**. The record total exceeds the number of distinct license numbers. Preserve source rows when grouping by number and review the type definitions before calculating a contractor total. A repeated field is not proof of a bad record.

[Agency listing](https://data.oregon.gov/d/g77e-6bhs) · [Agency field definitions](https://data.oregon.gov/api/views/g77e-6bhs.json) · [Replay the live aggregate](https://data.oregon.gov/resource/g77e-6bhs.json?%24select=count%28%2A%29+as+rows%2Ccount%28license_number%29+as+n0%2Ccount%28distinct+license_number%29+as+d0%2Ccount%28license_type%29+as+n1%2Ccount%28distinct+license_type%29+as+d1)

The publisher reported an update at 2026-12-26T18:11:27+00:00. This query ran at 2026-12-27T06:51:55+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `license_number` | 56,583 | 45,725 | 0 | 10,858 |
| `license_type` | 56,583 | 18 | 0 | 56,565 |

## Interpretation

The field `license_number` has 45,725 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 10,858.

The field `license_type` has 18 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 56,565.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(license_number) as n0,
       count(distinct license_number) as d0,
       count(license_type) as n1,
       count(distinct license_type) as d1
```

The source dataset identifier is `g77e-6bhs`. The data publisher has not endorsed this independent analysis.

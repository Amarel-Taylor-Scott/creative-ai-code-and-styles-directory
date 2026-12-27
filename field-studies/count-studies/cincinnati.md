# Cincinnati business-number coverage

On 27 December 2026 the aggregate query for **Business Licenses** returned **35,423 rows**. Keep records without a business number in an exception group. Never treat the missing entries as one shared business or discard them without reporting how many were lost. A record number identifies a row. More than one row may refer to the same business.

[Agency listing](https://data.cincinnati-oh.gov/d/7dk3-gngs) · [Agency field definitions](https://data.cincinnati-oh.gov/api/views/7dk3-gngs.json) · [Replay the live aggregate](https://data.cincinnati-oh.gov/resource/7dk3-gngs.json?%24select=count%28%2A%29+as+rows%2Ccount%28business_number%29+as+n0%2Ccount%28distinct+business_number%29+as+d0%2Ccount%28recnum%29+as+n1%2Ccount%28distinct+recnum%29+as+d1)

The publisher reported an update at 2026-12-27T04:09:51+00:00. This query ran at 2026-12-27T06:51:51+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `business_number` | 28,257 | 5,980 | 7,166 | 22,277 |
| `recnum` | 35,423 | 35,423 | 0 | 0 |

## Interpretation

The field `business_number` has 5,980 distinct non-null values and 7,166 null entries. The number of populated rows beyond the first appearance of each value is 22,277.

The field `recnum` has 35,423 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(business_number) as n0,
       count(distinct business_number) as d0,
       count(recnum) as n1,
       count(distinct recnum) as d1
```

The source dataset identifier is `7dk3-gngs`. The data publisher has not endorsed this independent analysis.

# Calgary business licence row identifiers

On 27 December 2026 the aggregate query for **Calgary Business Licenses** returned **23,391 rows**. The published global ID identifies each record in this snapshot. The business ID has repeated values. Use separate views for individual records and the set of business IDs represented.

[Agency listing](https://data.calgary.ca/d/vdjc-pybd) · [Agency field definitions](https://data.calgary.ca/api/views/vdjc-pybd.json) · [Replay the live aggregate](https://data.calgary.ca/resource/vdjc-pybd.json?%24select=count%28%2A%29+as+rows%2Ccount%28getbusid%29+as+n0%2Ccount%28distinct+getbusid%29+as+d0%2Ccount%28globalid%29+as+n1%2Ccount%28distinct+globalid%29+as+d1)

The publisher reported an update at 2026-12-27T04:42:15+00:00. This query ran at 2026-12-27T06:51:49+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `getbusid` | 23,391 | 23,375 | 0 | 16 |
| `globalid` | 23,391 | 23,391 | 0 | 0 |

## Interpretation

The field `getbusid` has 23,375 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 16.

The field `globalid` has 23,391 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(getbusid) as n0,
       count(distinct getbusid) as d0,
       count(globalid) as n1,
       count(distinct globalid) as d1
```

The source dataset identifier is `vdjc-pybd`. The data publisher has not endorsed this independent analysis.

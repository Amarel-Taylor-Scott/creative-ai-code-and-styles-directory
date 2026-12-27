# Connecticut Business Master identifier check

On 27 December 2026 the aggregate query for **Connecticut Business Registry - Business Master** returned **1,314,966 rows**. In this snapshot, the system-generated ID is populated and distinct for every source row. The business account number repeats. Test that relation again after a refresh. An extra occurrence does not identify how many account groups repeat.

[Agency listing](https://data.ct.gov/d/n7gp-d28j) · [Agency field definitions](https://data.ct.gov/api/views/n7gp-d28j.json) · [Replay the live aggregate](https://data.ct.gov/resource/n7gp-d28j.json?%24select=count%28%2A%29+as+rows%2Ccount%28id%29+as+n0%2Ccount%28distinct+id%29+as+d0%2Ccount%28accountnumber%29+as+n1%2Ccount%28distinct+accountnumber%29+as+d1)

The publisher reported an update at 2026-12-26T09:50:08+00:00. This query ran at 2026-12-27T06:52:13+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `id` | 1,314,966 | 1,314,966 | 0 | 0 |
| `accountnumber` | 1,314,966 | 1,314,948 | 0 | 18 |

## Interpretation

The field `id` has 1,314,966 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

The field `accountnumber` has 1,314,948 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 18.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(id) as n0,
       count(distinct id) as d0,
       count(accountnumber) as n1,
       count(distinct accountnumber) as d1
```

The source dataset identifier is `n7gp-d28j`. The data publisher has not endorsed this independent analysis.

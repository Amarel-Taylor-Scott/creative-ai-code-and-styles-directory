# Connecticut name-change history and business links

On 27 December 2026 the aggregate query for **Connecticut Business Registry - Name Change History** returned **97,333 rows**. The business link field can repeat because the table records events. Keep the business link and event date separately. Roll events up by link before adding a summary to one row per company. Keep null links separate. No business addresses or names were needed.

[Agency listing](https://data.ct.gov/d/enwv-52we) · [Agency field definitions](https://data.ct.gov/api/views/enwv-52we.json) · [Replay the live aggregate](https://data.ct.gov/resource/enwv-52we.json?%24select=count%28%2A%29+as+rows%2Ccount%28unique_key%29+as+n0%2Ccount%28distinct+unique_key%29+as+d0%2Ccount%28name_change_date%29+as+n1%2Ccount%28distinct+name_change_date%29+as+d1)

The publisher reported an update at 2026-12-26T09:31:25+00:00. This query ran at 2026-12-27T06:51:39+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `unique_key` | 97,302 | 80,432 | 31 | 16,870 |
| `name_change_date` | 97,324 | 17,909 | 9 | 79,415 |

## Interpretation

The field `unique_key` has 80,432 distinct non-null values and 31 null entries. The number of populated rows beyond the first appearance of each value is 16,870.

The field `name_change_date` has 17,909 distinct non-null values and 9 null entries. The number of populated rows beyond the first appearance of each value is 79,415.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(unique_key) as n0,
       count(distinct unique_key) as d0,
       count(name_change_date) as n1,
       count(distinct name_change_date) as d1
```

The source dataset identifier is `enwv-52we`. The data publisher has not endorsed this independent analysis.

# Chicago license records, numbers and accounts

On 27 December 2026 the aggregate query for **Business Licenses - Current Active** returned **53,064 rows**. Count record IDs to reconcile the export. Count the public license number to measure credentials. Use the account field for an account-level rollup. Renewals can produce more than one record. None of these fields, on its own, establishes the number of storefronts.

[Agency listing](https://data.cityofchicago.org/d/uupf-x98q) · [Agency field definitions](https://data.cityofchicago.org/api/views/uupf-x98q.json) · [Replay the live aggregate](https://data.cityofchicago.org/resource/uupf-x98q.json?%24select=count%28%2A%29+as+rows%2Ccount%28license_id%29+as+n0%2Ccount%28distinct+license_id%29+as+d0%2Ccount%28license_number%29+as+n1%2Ccount%28distinct+license_number%29+as+d1%2Ccount%28account_number%29+as+n2%2Ccount%28distinct+account_number%29+as+d2)

The publisher reported an update at 2026-12-25T10:59:28+00:00. This query ran at 2026-12-27T06:51:37+00:00. Both timestamps use UTC. The live file can change.

## Counts from the same response

| Source field | Populated | Distinct | Missing | Extra populated rows |
|---|---:|---:|---:|---:|
| `license_id` | 53,064 | 53,064 | 0 | 0 |
| `license_number` | 53,064 | 52,074 | 0 | 990 |
| `account_number` | 53,064 | 36,204 | 0 | 16,860 |

## Interpretation

The field `license_id` has 53,064 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 0.

The field `license_number` has 52,074 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 990.

The field `account_number` has 36,204 distinct non-null values and 0 null entries. The number of populated rows beyond the first appearance of each value is 16,860.

Empty strings or special placeholder codes can still count as populated values. The query does not measure exact matches to any external registry. A missing count is total rows minus populated rows. Extra populated rows equal populated rows minus distinct values.

## Query definition

The alias pairs n0 and d0 refer to the first field, n1 and d1 to the second, and so on. The first member of each pair counts populated rows. The second counts distinct values.

```sql
SELECT count(*) as rows,
       count(license_id) as n0,
       count(distinct license_id) as d0,
       count(license_number) as n1,
       count(distinct license_number) as d1,
       count(account_number) as n2,
       count(distinct account_number) as d2
```

The source dataset identifier is `uupf-x98q`. The data publisher has not endorsed this independent analysis.

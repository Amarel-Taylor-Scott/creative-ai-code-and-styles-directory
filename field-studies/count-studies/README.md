# Choosing the right unit for business records

Independent aggregate checks on 27 December 2026. These are dated measurements. Verify any license at the regulator before relying on its status. Each page contains the exact query, public source, formulas and counts. No case-level values were retrieved for the tests.

| Review | Rows | Fields tested |
|---|---:|---:|
| [Chicago license records, numbers and accounts](chicago.md) | 53,064 | ‘license_id’, ‘license_number’, ‘account_number’ |
| [Cincinnati business-number coverage](cincinnati.md) | 35,423 | ‘business_number’, ‘recnum’ |
| [Connecticut Business Master identifier check](ct-master.md) | 1,314,966 | ‘id’, ‘accountnumber’ |
| [Connecticut name-change history and business links](ct-name-changes.md) | 97,333 | ‘unique_key’, ‘name_change_date’ |
| [Delaware active license counts by identifier](delaware.md) | 75,735 | ‘license_number’, ‘category’ |
| [Oregon new business registration file and associated roles](oregon-registrations.md) | 31,724 | ‘registry_number’, ‘associated_name_type’ |
| [Oregon contractor license number check](oregon-contractors.md) | 56,583 | ‘license_number’, ‘license_type’ |
| [Seattle business certificates and missing UBI values](seattle.md) | 85,867 | ‘city_account_number’, ‘ubi’ |
| [New York City issued licenses and business identifiers](nyc.md) | 75,837 | ‘business_unique_id’, ‘license_nbr’ |
| [Calgary business licence row identifiers](calgary.md) | 23,391 | ‘getbusid’, ‘globalid’ |
| [Providence historical license table as an exclusion test](providence.md) | 1 | ‘bus_lic_id’, ‘pm_id’ |

## Replaying a check

Open the aggregate link on a study page or run the following command with Python 3.10 or newer from this directory. The replay tool reads the linked aggregate query for a single source, validates its fields and prints current counts. A later result may differ.

```sh
python3 replay.py chicago
```

A distinct count can flag that an identifier repeats. It cannot tell whether the repetitions are errors, multiple transactions or valid role records. No values representing individual businesses are included.

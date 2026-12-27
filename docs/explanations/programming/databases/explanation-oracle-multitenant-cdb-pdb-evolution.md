---
title: 'Oracle Multitenant since 12cR2: CDB/PDB changes through 26ai'
diataxis: Explanation
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/franckpachot/what-has-changed-since-oracle-database-12c-release-2-multitenant-3223
date: '2026-12-26'
keywords:
- knowledge-base
- databases
- programming
- explanations
---
# Oracle Multitenant since 12cR2: CDB/PDB changes through 26ai

Franck Pachot's article tracks changes in Oracle Database Multitenant from 12cR2 through 23ai and 26ai. Its central distinction is between architectural requirements and licensed features.

## Version changes that matter

- Oracle 19c allows three user-created PDBs per CDB without the paid Multitenant option, compared with one in 12cR2. This is a limit change, not a general removal of option licensing requirements.
- Non-CDB databases are desupported in 21c; 23ai and 26ai require CDB architecture. Upgrades from non-CDB move to the PDB model.
- Monitoring identity can change when a PDB is plugged in: `CON_UID` changes, while DBID and GUID remain stable. `AS CLONE` creates a new identity. Monitoring history therefore needs a stable identity plus container metadata rather than relying on `CON_UID` alone.
- Root and PDB dictionary visibility differ, and `CONTAINER_DATA` plus common-user privileges determine what is visible. Connection service also affects which PDB or root database an operation reaches.

## Later features

PDB-local AWR snapshots, APEX lifecycle differences between root and PDB, and Transaction Guard with `DBMS_ROLLING` in 26ai are also covered. The article is AI-assisted but says the author reviewed it; its examples should still be validated against the exact Oracle release and licensing terms.

## References

- [Franck Pachot: What has changed since Oracle Database 12c Release 2 Multitenant](https://dev.to/franckpachot/what-has-changed-since-oracle-database-12c-release-2-multitenant-3223)
- [Oracle Database 19c documentation](https://docs.oracle.com/en/database/oracle/database/19/index.html)
- [Oracle Database 26ai documentation](https://docs.oracle.com/en/database/oracle/database/26/index.html)

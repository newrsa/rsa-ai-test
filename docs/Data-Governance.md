# Data Governance

## Required metadata

Every ingested revision should retain:

- load batch ID;
- Drive file ID and source revision;
- source workbook, sheet, and row where available;
- content checksum;
- ontology and pipeline version;
- governance status;
- load and verification timestamps.

## Safe update behaviour

- Use stable business codes and `MERGE` for canonical entities.
- Never append blindly based only on entity names.
- Quarantine invalid or unrecognized records.
- Do not overwrite historical evidence when a fact changes; version the assertion or its effective period.
- Do not publish draft information as validated.
- Retain sufficient batch metadata for rollback and audit.

## Public repository boundary

This repository must not contain credentials, service-account files, private user information, local database paths, application logs, or unreviewed workbook exports. Example environment files contain placeholders only.

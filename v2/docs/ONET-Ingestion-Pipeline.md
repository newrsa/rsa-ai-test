# O*NET ingestion pipeline — pilot

## Purpose

Bring official O*NET occupation and competency data into RSA Knowledge Graph v2
without overwriting RSA's existing career concepts or implying that US occupational
data defines Indian education, regulation, eligibility, salary or labour-market facts.

## First increment

The pinned pilot release is **30.3** and includes:

- occupation code, title and description;
- essential skills;
- knowledge requirements;
- abilities;
- importance and level ratings where supplied.

In release 30.3, this produces 1,016 occupation candidates, 95 competency concepts
and 84,930 occupation-to-competency requirement entities. A total of 122 occupations
have no rows in the three selected competency datasets; this is reported as source
coverage, not silently treated as an RSA data error.

Tasks, work activities, interests, work styles, technology skills and education data
are deliberately deferred until this mapping and reconciliation policy are approved.

## Flow

```text
Official O*NET CSV endpoints
        |
        v
immutable raw/release folder + SHA-256 source manifest
        |
        v
schema checks, normalization, orphan checks
        |
        v
versioned RSA candidate CSVs + transformation manifest
        |
        v
reviewed Neo4j 5.x idempotent loader
        |
        v
candidate subgraph validation and later RSA/O*NET reconciliation
```

## Run

From the repository root:

```powershell
python scripts/onet_pipeline.py download
python scripts/onet_pipeline.py transform
```

The first command needs internet access. Raw files are written below
`staging/raw/onet/30.3`; validated candidates are written below
`staging/validated/onet/30.3`. Do not edit either folder manually.

Copy the validated release directory into Neo4j's import directory as
`rsa_v2/onet/30.3`, select `rsa-kg-v2`, then execute:

1. the RSA v2 core schema;
2. `v2/cypher/20_create_onet_schema.cypher`;
3. `v2/cypher/21_load_onet_candidates.cypher`;
4. `v2/cypher/22_validate_onet_candidates.cypher`.

Running the loader twice must not increase the number of entities or relationships.

## Identity and reconciliation

- O*NET-SOC codes are stored in `ExternalIdentifier(namespace='ONET_SOC')`.
- O*NET content-model element IDs are stored in `ExternalIdentifier(namespace='ONET_ELEMENT')`.
- O*NET-derived occupations remain `CANDIDATE`.
- A later reconciliation process may assert a reviewed mapping between an RSA
  occupation and an O*NET occupation. Matching titles alone is never sufficient.
- O*NET ratings are modeled as `OccupationalRequirement` entities because they are
  release-specific facts, not timeless properties of a skill or occupation.

## Attribution

This pipeline uses information from the O*NET 30.3 Database by the U.S. Department
of Labor, Employment and Training Administration (USDOL/ETA), under CC BY 4.0.
O*NET® is a trademark of USDOL/ETA. RSA transformations have not been approved,
endorsed or tested by USDOL/ETA. The release, original URLs, retrieval time and file
hashes are preserved in `source-manifest.json`.

## Production hardening after the pilot

1. Add upstream release discovery rather than silently following `current`.
2. Require approval before changing the pinned release.
3. Compare row-level additions, changes and removals between releases.
4. Add resumable downloads and retry/backoff.
5. Store immutable raw artifacts in object storage.
6. Create `SourceSystem`, `SourceDocument`, `SourceRevision` and assertion evidence
   during load rather than retaining provenance only in manifests.
7. Add reconciliation queues for RSA occupation experts.
8. Schedule the pipeline only after an observed O*NET release cadence is agreed.

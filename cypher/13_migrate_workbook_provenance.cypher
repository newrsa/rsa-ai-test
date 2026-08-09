// Non-destructive migration of existing workbook provenance.
// Existing SourceRecord nodes and SUPPORTED_BY_SOURCE relationships remain intact.

MERGE (system:SourceSystem {source_system_code:'SRC-SYS-RSA-WORKBOOK-ARCHIVE'})
ON CREATE SET system.id=randomUUID(), system.created_at=datetime(),
              system.created_by='rsa-evidence-migration'
SET system.name='RSA Workbook Archive',
    system.source_type='WORKBOOK',
    system.authority_level='INTERNAL_CURATED',
    system.refresh_frequency='SUPERSEDED_BY_LIVE_SOURCES',
    system.active=true,
    system.updated_at=datetime(),
    system.updated_by='rsa-evidence-migration';

MATCH (system:SourceSystem {source_system_code:'SRC-SYS-RSA-WORKBOOK-ARCHIVE'})
MATCH (record:SourceRecord)
WHERE trim(coalesce(record.source_workbook,'')) <> ''
WITH system, record.source_workbook AS workbook,
     coalesce(record.source_sheet,'Unspecified') AS sheet,
     collect(record) AS records
MERGE (document:SourceDocument {
  source_document_code:'RSA-WORKBOOK::' + workbook + '::' + sheet
})
ON CREATE SET document.id=randomUUID(), document.created_at=datetime(),
              document.created_by='rsa-evidence-migration'
SET document.title=workbook + ' / ' + sheet,
    document.document_type='WORKBOOK_SHEET',
    document.publisher='Right Step Ahead',
    document.source_workbook=workbook,
    document.source_sheet=sheet,
    document.updated_at=datetime(),
    document.updated_by='rsa-evidence-migration'
MERGE (document)-[:PUBLISHED_BY]->(system)
FOREACH (record IN records | MERGE (record)-[:EXTRACTED_FROM]->(document));

MATCH (record:SourceRecord)
WHERE trim(coalesce(record.source_record_code,'')) <> ''
WITH record,
     record.source_record_code + '::' +
       substring(coalesce(record.content_hash,'NO-HASH'),0,16) AS revision_code
MERGE (revision:SourceRevision {source_revision_code:revision_code})
ON CREATE SET revision.id=randomUUID(), revision.created_at=datetime(),
              revision.created_by='rsa-evidence-migration'
SET revision.content_hash=record.content_hash,
    revision.external_record_id=record.source_record_code,
    revision.record_locator='row:' + toString(coalesce(record.source_row,0)),
    revision.parser_version='legacy-workbook-normalizer',
    revision.parse_status='MIGRATED',
    revision.governance_status='PUBLISHED_BASELINE',
    revision.updated_at=datetime(),
    revision.updated_by='rsa-evidence-migration'
MERGE (record)-[:HAS_REVISION]->(revision)
SET record.current_revision_code=revision_code,
    record.source_type='WORKBOOK',
    record.updated_at=datetime();

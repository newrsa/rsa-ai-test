// Approved write templates for a trusted collector service.
// Execute one statement at a time with validated parameters.
// These are not browser-facing queries.

// SOURCE-WRITE-01: Register/update a source provider.
// $source_system_code, $name, $source_type, $base_url, $authority_level,
// $jurisdiction, $terms_url, $refresh_frequency
MERGE (system:SourceSystem {source_system_code:$source_system_code})
ON CREATE SET system.id=randomUUID(), system.created_at=datetime(),
              system.created_by='rsa-source-collector'
SET system.name=$name, system.source_type=$source_type,
    system.base_url=$base_url, system.authority_level=$authority_level,
    system.jurisdiction=$jurisdiction, system.terms_url=$terms_url,
    system.refresh_frequency=$refresh_frequency, system.active=true,
    system.updated_at=datetime(), system.updated_by='rsa-source-collector';

// SOURCE-WRITE-02: Register/update an API endpoint, page, dataset, or document.
// $source_system_code, $source_document_code, $canonical_url, $title,
// $document_type, $publisher, $licence
MATCH (system:SourceSystem {source_system_code:$source_system_code})
MERGE (document:SourceDocument {source_document_code:$source_document_code})
ON CREATE SET document.id=randomUUID(), document.created_at=datetime(),
              document.created_by='rsa-source-collector'
SET document.canonical_url=$canonical_url, document.title=$title,
    document.document_type=$document_type, document.publisher=$publisher,
    document.licence=$licence, document.updated_at=datetime(),
    document.updated_by='rsa-source-collector'
MERGE (document)-[:PUBLISHED_BY]->(system);

// SOURCE-WRITE-03: Add a new immutable observation of a logical source record.
// Collector must calculate deterministic codes and content hash before this call.
// $source_document_code, $source_record_code, $source_revision_code,
// $source_type, $external_record_id, $record_locator, $content_hash,
// $raw_payload_uri, $parser_version, $retrieved_at, $language
MATCH (document:SourceDocument {source_document_code:$source_document_code})
MERGE (record:SourceRecord {source_record_code:$source_record_code})
ON CREATE SET record.id=randomUUID(), record.created_at=datetime(),
              record.created_by='rsa-source-collector'
SET record.source_type=$source_type,
    record.external_record_id=$external_record_id,
    record.record_locator=$record_locator,
    record.current_revision_code=$source_revision_code,
    record.updated_at=datetime(), record.updated_by='rsa-source-collector'
MERGE (record)-[:EXTRACTED_FROM]->(document)
MERGE (revision:SourceRevision {source_revision_code:$source_revision_code})
ON CREATE SET revision.id=randomUUID(), revision.created_at=datetime(),
              revision.created_by='rsa-source-collector',
              revision.retrieved_at=datetime($retrieved_at)
SET revision.content_hash=$content_hash,
    revision.raw_payload_uri=$raw_payload_uri,
    revision.parser_version=$parser_version,
    revision.parse_status='PARSED',
    revision.governance_status='REVIEW_REQUIRED',
    revision.language=$language,
    revision.updated_at=datetime(), revision.updated_by='rsa-source-collector'
MERGE (record)-[:HAS_REVISION]->(revision);

// SOURCE-WRITE-04: Publish a source-backed Stream LEADS_TO CareerOutcome claim.
// $assertion_code, $stream_code, $career_code, $source_record_code,
// $confidence, $effective_from, $effective_to
MATCH (stream:Stream {stream_code:$stream_code})
MATCH (career:CareerOutcome {career_outcome_code:$career_code})
MATCH (record:SourceRecord {source_record_code:$source_record_code})
MERGE (assertion:KnowledgeAssertion {assertion_code:$assertion_code})
ON CREATE SET assertion.id=randomUUID(), assertion.created_at=datetime(),
              assertion.created_by='rsa-source-reviewer'
SET assertion.predicate='LEADS_TO', assertion.subject_label='Stream',
    assertion.subject_code=$stream_code,
    assertion.object_label='CareerOutcome', assertion.object_code=$career_code,
    assertion.assertion_type='RELATIONSHIP_FACT',
    assertion.confidence=$confidence, assertion.governance_status='PUBLISHED',
    assertion.effective_from=CASE WHEN $effective_from IS NULL THEN null
                                  ELSE date($effective_from) END,
    assertion.effective_to=CASE WHEN $effective_to IS NULL THEN null
                                ELSE date($effective_to) END,
    assertion.updated_at=datetime(), assertion.updated_by='rsa-source-reviewer'
MERGE (stream)-[:HAS_ASSERTION]->(assertion)
MERGE (assertion)-[:OBJECT_IS]->(career)
MERGE (assertion)-[:SUPPORTED_BY]->(record)
MERGE (stream)-[path:LEADS_TO]->(career)
SET path.assertion_code=$assertion_code,
    path.updated_at=datetime(), path.updated_by='rsa-source-reviewer';

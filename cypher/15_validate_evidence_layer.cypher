// Evidence-layer validation — read-only.

CALL {
  MATCH (system:SourceSystem)
  RETURN count(system) AS source_systems
}
CALL {
  MATCH (document:SourceDocument)
  RETURN count(document) AS source_documents
}
CALL {
  MATCH (record:SourceRecord)
  RETURN count(record) AS source_records
}
CALL {
  MATCH (revision:SourceRevision)
  RETURN count(revision) AS source_revisions
}
CALL {
  MATCH (assertion:KnowledgeAssertion)
  RETURN count(assertion) AS assertions
}
CALL {
  MATCH (document:SourceDocument)
  WHERE NOT EXISTS { MATCH (document)-[:PUBLISHED_BY]->(:SourceSystem) }
  RETURN count(document) AS documents_without_system
}
CALL {
  MATCH (record:SourceRecord)
  WHERE NOT EXISTS { MATCH (record)-[:EXTRACTED_FROM]->(:SourceDocument) }
  RETURN count(record) AS records_without_document
}
CALL {
  MATCH (record:SourceRecord)
  WHERE NOT EXISTS { MATCH (record)-[:HAS_REVISION]->(:SourceRevision) }
  RETURN count(record) AS records_without_revision
}
CALL {
  MATCH (assertion:KnowledgeAssertion)
  WHERE NOT EXISTS { MATCH (assertion)-[:SUPPORTED_BY]->(:SourceRecord) }
  RETURN count(assertion) AS assertions_without_evidence
}
RETURN source_systems, source_documents, source_records, source_revisions,
       assertions, documents_without_system, records_without_document,
       records_without_revision, assertions_without_evidence,
       CASE WHEN documents_without_system=0 AND records_without_document=0
                  AND records_without_revision=0 AND assertions_without_evidence=0
            THEN 'PASS' ELSE 'REVIEW' END AS status;

// Coverage by predicate and governance status.
MATCH (assertion:KnowledgeAssertion)
RETURN assertion.predicate AS predicate,
       assertion.governance_status AS governance_status,
       count(*) AS assertion_count,
       count { (assertion)-[:SUPPORTED_BY]->(:SourceRecord) } AS sourced_count
ORDER BY predicate, governance_status;

// Changed or duplicated logical revisions requiring review.
MATCH (record:SourceRecord)-[:HAS_REVISION]->(revision:SourceRevision)
WITH record, count(revision) AS revision_count,
     collect(revision.source_revision_code) AS revisions
WHERE revision_count > 1
RETURN record.source_record_code AS source_record_code,
       revision_count, revisions
ORDER BY revision_count DESC, source_record_code;

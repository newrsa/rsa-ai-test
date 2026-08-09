// Create precise evidence objects for existing source-backed LEADS_TO facts.
// Relationships without a resolvable SourceRecord are intentionally not asserted.

MATCH (stream:Stream)-[path:LEADS_TO]->(career:CareerOutcome)
WHERE trim(coalesce(path.source_record_code,'')) <> ''
MATCH (record:SourceRecord {source_record_code:path.source_record_code})
WITH stream, path, career, record,
     'ASSERT::LEADS_TO::' + stream.stream_code + '::' +
       career.career_outcome_code AS assertion_code
MERGE (assertion:KnowledgeAssertion {assertion_code:assertion_code})
ON CREATE SET assertion.id=randomUUID(), assertion.created_at=datetime(),
              assertion.created_by='rsa-evidence-migration'
SET assertion.predicate='LEADS_TO',
    assertion.subject_label='Stream',
    assertion.subject_code=stream.stream_code,
    assertion.object_label='CareerOutcome',
    assertion.object_code=career.career_outcome_code,
    assertion.assertion_type='RELATIONSHIP_FACT',
    assertion.governance_status=coalesce(career.governance_status,'REVIEW_REQUIRED'),
    assertion.confidence=CASE
      WHEN career.governance_status IN ['Validated','Published','Validated baseline']
      THEN 1.0 ELSE 0.7 END,
    assertion.updated_at=datetime(),
    assertion.updated_by='rsa-evidence-migration'
MERGE (stream)-[:HAS_ASSERTION]->(assertion)
MERGE (assertion)-[:OBJECT_IS]->(career)
MERGE (assertion)-[:SUPPORTED_BY]->(record)
SET path.assertion_code=assertion_code;

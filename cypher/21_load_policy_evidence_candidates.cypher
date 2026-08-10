// Candidate policy loader — Neo4j 5.x, idempotent.
// Copy policy_documents.csv, policy_clauses.csv and policy_assertions.csv to Neo4j import.
// Candidate records are deliberately not PUBLISHED.

LOAD CSV WITH HEADERS FROM 'file:///rsa/policy_documents.csv' AS row
MERGE (system:SourceSystem {source_system_code:row.source_system_code})
ON CREATE SET system.id=randomUUID(), system.created_at=datetime()
SET system.name=row.source_system_name,
    system.source_type='OFFICIAL_REGULATOR',
    system.authority_level=row.authority_level,
    system.jurisdiction=row.jurisdiction,
    system.base_url='https://www.ugc.gov.in',
    system.active=true,
    system.updated_at=datetime()
MERGE (document:SourceDocument:PolicyDocument {source_document_code:row.document_code})
ON CREATE SET document.id=randomUUID(), document.created_at=datetime()
SET document.title=row.title,
    document.document_type=row.document_type,
    document.legal_force=row.legal_force,
    document.document_status=row.document_status,
    document.published_on=date(row.published_on),
    document.effective_from=date(row.effective_from),
    document.canonical_url=row.canonical_url,
    document.language=row.language,
    document.review_status=row.review_status,
    document.updated_at=datetime()
MERGE (document)-[:PUBLISHED_BY]->(system);

LOAD CSV WITH HEADERS FROM 'file:///rsa/policy_clauses.csv' AS row
MATCH (document:SourceDocument:PolicyDocument {source_document_code:row.document_code})
MERGE (clause:PolicyClause {clause_code:row.clause_code})
ON CREATE SET clause.id=randomUUID(), clause.created_at=datetime()
SET clause.clause_number=row.clause_number,
    clause.page_number=row.page_number,
    clause.normalized_clause=row.normalized_clause,
    clause.review_status=row.review_status,
    clause.updated_at=datetime()
MERGE (document)-[:HAS_CLAUSE]->(clause)
MERGE (record:SourceRecord {source_record_code:'SRCREC-' + row.clause_code})
ON CREATE SET record.id=randomUUID(), record.created_at=datetime()
SET record.source_type='OFFICIAL_POLICY_CLAUSE',
    record.external_record_id=row.clause_code,
    record.record_locator='clause=' + row.clause_number + ';page=' + row.page_number,
    record.current_revision_code='SRCREV-' + row.clause_code + '-CANDIDATE',
    record.updated_at=datetime()
MERGE (record)-[:EXTRACTED_FROM]->(document)
MERGE (record)-[:REPRESENTS_CLAUSE]->(clause)
MERGE (revision:SourceRevision {source_revision_code:'SRCREV-' + row.clause_code + '-CANDIDATE'})
ON CREATE SET revision.id=randomUUID(), revision.created_at=datetime()
SET revision.content_hash='PENDING_ORIGINAL_DOCUMENT_HASH',
    revision.parser_version='manual-source-review-v1',
    revision.parse_status='CANDIDATE',
    revision.governance_status='REVIEW_REQUIRED',
    revision.language='English',
    revision.updated_at=datetime()
MERGE (record)-[:HAS_REVISION]->(revision);

LOAD CSV WITH HEADERS FROM 'file:///rsa/policy_assertions.csv' AS row
MATCH (clause:PolicyClause {clause_code:row.clause_code})
MATCH (record:SourceRecord {source_record_code:'SRCREC-' + row.clause_code})
MERGE (scope:PolicyScope {scope_code:row.scope_code})
ON CREATE SET scope.id=randomUUID(), scope.created_at=datetime()
SET scope.name=row.scope_name,
    scope.education_level=row.education_level,
    scope.programme_type=row.programme_type,
    scope.updated_at=datetime()
MERGE (rule:PolicyRule {rule_code:row.rule_code})
ON CREATE SET rule.id=randomUUID(), rule.created_at=datetime()
SET rule.rule_type=row.rule_type,
    rule.award_type=CASE row.award_type WHEN '' THEN null ELSE row.award_type END,
    rule.base_credits=CASE row.base_credits WHEN '' THEN null ELSE toInteger(row.base_credits) END,
    rule.additional_skill_credits=CASE row.additional_skill_credits WHEN '' THEN null ELSE toInteger(row.additional_skill_credits) END,
    rule.max_years=CASE row.max_years WHEN '' THEN null ELSE toInteger(row.max_years) END,
    rule.max_percentage=CASE row.max_percentage WHEN '' THEN null ELSE toInteger(row.max_percentage) END,
    rule.min_hours=CASE row.min_hours WHEN '' THEN null ELSE toInteger(row.min_hours) END,
    rule.max_hours=CASE row.max_hours WHEN '' THEN null ELSE toInteger(row.max_hours) END,
    rule.after_semester=CASE row.after_semester WHEN '' THEN null ELSE toInteger(row.after_semester) END,
    rule.effective_from=date(row.effective_from),
    rule.updated_at=datetime()
FOREACH (_ IN CASE WHEN row.rule_type='EXIT_AWARD' THEN [1] ELSE [] END | SET rule:ExitAwardRule)
FOREACH (_ IN CASE WHEN row.rule_type='RPL' THEN [1] ELSE [] END | SET rule:RPLRule)
FOREACH (_ IN CASE WHEN row.rule_type='INTERNSHIP' THEN [1] ELSE [] END | SET rule:InternshipRequirement)
FOREACH (_ IN CASE WHEN row.rule_type='ACCESSIBILITY' THEN [1] ELSE [] END | SET rule:AccessibilityRequirement)
MERGE (assertion:KnowledgeAssertion:PolicyAssertion {assertion_code:row.assertion_code})
ON CREATE SET assertion.id=randomUUID(), assertion.created_at=datetime()
SET assertion.predicate=row.predicate,
    assertion.assertion_type='POLICY_FACT',
    assertion.normalized_statement=row.normalized_statement,
    assertion.legal_force=row.legal_force,
    assertion.effective_from=date(row.effective_from),
    assertion.review_status=row.review_status,
    assertion.governance_status='REVIEW_REQUIRED',
    assertion.institutional_adoption_required=toBoolean(row.institutional_adoption_required),
    assertion.updated_at=datetime()
MERGE (clause)-[:SUPPORTS_ASSERTION]->(assertion)
MERGE (assertion)-[:SUPPORTED_BY]->(record)
MERGE (assertion)-[:ASSERTS_RULE]->(rule)
MERGE (assertion)-[:APPLIES_TO]->(scope);

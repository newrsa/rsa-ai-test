// Source-neutral evidence schema — Neo4j 5.x, idempotent.
// Run after 01_create_schema.cypher and before evidence migrations.

CREATE CONSTRAINT source_system_code_unique IF NOT EXISTS
FOR (n:SourceSystem) REQUIRE n.source_system_code IS UNIQUE;

CREATE CONSTRAINT source_document_code_unique IF NOT EXISTS
FOR (n:SourceDocument) REQUIRE n.source_document_code IS UNIQUE;

CREATE CONSTRAINT source_revision_code_unique IF NOT EXISTS
FOR (n:SourceRevision) REQUIRE n.source_revision_code IS UNIQUE;

CREATE CONSTRAINT knowledge_assertion_code_unique IF NOT EXISTS
FOR (n:KnowledgeAssertion) REQUIRE n.assertion_code IS UNIQUE;

CREATE RANGE INDEX source_system_type IF NOT EXISTS
FOR (n:SourceSystem) ON (n.source_type);

CREATE RANGE INDEX source_document_canonical_url IF NOT EXISTS
FOR (n:SourceDocument) ON (n.canonical_url);

CREATE RANGE INDEX source_revision_content_hash IF NOT EXISTS
FOR (n:SourceRevision) ON (n.content_hash);

CREATE RANGE INDEX source_revision_retrieved_at IF NOT EXISTS
FOR (n:SourceRevision) ON (n.retrieved_at);

CREATE RANGE INDEX assertion_governance_status IF NOT EXISTS
FOR (n:KnowledgeAssertion) ON (n.governance_status);

CREATE RANGE INDEX assertion_predicate IF NOT EXISTS
FOR (n:KnowledgeAssertion) ON (n.predicate);

// RSA education-policy evidence layer — Neo4j 5.x, idempotent.
// Extends 12_create_evidence_schema.cypher.

CREATE CONSTRAINT policy_clause_code_unique IF NOT EXISTS FOR (n:PolicyClause) REQUIRE n.clause_code IS UNIQUE;
CREATE CONSTRAINT policy_rule_code_unique IF NOT EXISTS FOR (n:PolicyRule) REQUIRE n.rule_code IS UNIQUE;
CREATE CONSTRAINT exit_award_rule_code_unique IF NOT EXISTS FOR (n:ExitAwardRule) REQUIRE n.rule_code IS UNIQUE;
CREATE CONSTRAINT policy_scope_code_unique IF NOT EXISTS FOR (n:PolicyScope) REQUIRE n.scope_code IS UNIQUE;
CREATE RANGE INDEX policy_document_status IF NOT EXISTS FOR (n:PolicyDocument) ON (n.document_status);
CREATE RANGE INDEX policy_document_effective_from IF NOT EXISTS FOR (n:PolicyDocument) ON (n.effective_from);
CREATE RANGE INDEX policy_clause_review_status IF NOT EXISTS FOR (n:PolicyClause) ON (n.review_status);
CREATE RANGE INDEX policy_rule_type IF NOT EXISTS FOR (n:PolicyRule) ON (n.rule_type);
CREATE RANGE INDEX policy_rule_effective_from IF NOT EXISTS FOR (n:PolicyRule) ON (n.effective_from);
CREATE RANGE INDEX policy_assertion_review_status IF NOT EXISTS FOR (n:PolicyAssertion) ON (n.review_status);

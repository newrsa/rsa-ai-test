// Policy-evidence validation — read-only. Run after candidate loading.

CALL { MATCH (d:PolicyDocument) RETURN count(d) AS documents }
CALL { MATCH (c:PolicyClause) RETURN count(c) AS clauses }
CALL { MATCH (a:PolicyAssertion) RETURN count(a) AS assertions }
CALL { MATCH (r:PolicyRule) RETURN count(r) AS rules }
CALL { MATCH (a:PolicyAssertion) WHERE NOT EXISTS { MATCH (:PolicyClause)-[:SUPPORTS_ASSERTION]->(a) } RETURN count(a) AS assertions_without_clause }
CALL { MATCH (a:PolicyAssertion) WHERE NOT EXISTS { MATCH (a)-[:SUPPORTED_BY]->(:SourceRecord) } RETURN count(a) AS assertions_without_source }
CALL { MATCH (a:PolicyAssertion) WHERE NOT EXISTS { MATCH (a)-[:ASSERTS_RULE]->(:PolicyRule) } RETURN count(a) AS assertions_without_rule }
CALL { MATCH (a:PolicyAssertion) WHERE NOT EXISTS { MATCH (a)-[:APPLIES_TO]->(:PolicyScope) } RETURN count(a) AS assertions_without_scope }
CALL { MATCH (a:PolicyAssertion {governance_status:'PUBLISHED'})-[:SUPPORTED_BY]->(:SourceRecord)-[:HAS_REVISION]->(v:SourceRevision) WHERE v.content_hash='PENDING_ORIGINAL_DOCUMENT_HASH' RETURN count(a) AS published_with_pending_hash }
RETURN documents,clauses,assertions,rules,assertions_without_clause,assertions_without_source,
       assertions_without_rule,assertions_without_scope,published_with_pending_hash,
       CASE WHEN assertions_without_clause=0 AND assertions_without_source=0
                  AND assertions_without_rule=0 AND assertions_without_scope=0
                  AND published_with_pending_hash=0
            THEN 'PASS' ELSE 'FAIL' END AS structural_status;

// Nothing in the supplied candidate package may be published automatically.
MATCH (a:PolicyAssertion)
RETURN a.governance_status AS governance_status,count(*) AS assertions
ORDER BY governance_status;

// Detect potentially conflicting active rules in the same scope.
MATCH (a1:PolicyAssertion)-[:APPLIES_TO]->(s:PolicyScope)<-[:APPLIES_TO]-(a2:PolicyAssertion)
MATCH (a1)-[:ASSERTS_RULE]->(r1:PolicyRule)
MATCH (a2)-[:ASSERTS_RULE]->(r2:PolicyRule)
WHERE a1.assertion_code < a2.assertion_code
  AND a1.predicate=a2.predicate
  AND r1.rule_code<>r2.rule_code
  AND coalesce(a1.effective_to,date('9999-12-31')) >= a2.effective_from
  AND coalesce(a2.effective_to,date('9999-12-31')) >= a1.effective_from
RETURN s.scope_code,a1.assertion_code,a2.assertion_code,a1.predicate AS possible_conflict
ORDER BY s.scope_code,possible_conflict;

// Publication blockers requiring human action.
MATCH (a:PolicyAssertion)-[:SUPPORTED_BY]->(record:SourceRecord)-[:HAS_REVISION]->(revision:SourceRevision)
WHERE a.review_status<>'HUMAN_APPROVED'
   OR revision.content_hash='PENDING_ORIGINAL_DOCUMENT_HASH'
   OR NOT EXISTS { MATCH (:PolicyClause)-[:SUPPORTS_ASSERTION]->(a) }
RETURN a.assertion_code,a.review_status,revision.content_hash,'BLOCK_PUBLICATION' AS decision
ORDER BY a.assertion_code;


// Read-only policy queries for GraphRAG and review.

// POLICY-01: Current national undergraduate exit-award framework.
MATCH (a:PolicyAssertion)-[:ASSERTS_RULE]->(r:PolicyRule:ExitAwardRule)
MATCH (a)-[:APPLIES_TO]->(scope:PolicyScope)
MATCH (clause:PolicyClause)-[:SUPPORTS_ASSERTION]->(a)
MATCH (a)-[:SUPPORTED_BY]->(:SourceRecord)-[:EXTRACTED_FROM]->(document:PolicyDocument)
WHERE a.governance_status='PUBLISHED'
  AND a.effective_from <= date()
  AND (a.effective_to IS NULL OR a.effective_to >= date())
RETURN r.award_type AS award,r.base_credits AS base_credits,
       r.additional_skill_credits AS additional_skill_credits,
       scope.name AS applies_to,a.institutional_adoption_required AS verify_programme,
       document.title AS source,clause.clause_number AS clause,
       document.canonical_url AS source_url,document.effective_from AS effective_from
ORDER BY base_credits;

// POLICY-02: Evidence for an aspirant policy question, parameter-free demo.
MATCH (a:PolicyAssertion)-[:ASSERTS_RULE]->(rule:PolicyRule)
MATCH (a)-[:APPLIES_TO]->(scope:PolicyScope)
MATCH (clause:PolicyClause)-[:SUPPORTS_ASSERTION]->(a)
MATCH (a)-[:SUPPORTED_BY]->(:SourceRecord)-[:EXTRACTED_FROM]->(document:PolicyDocument)
WHERE a.governance_status='PUBLISHED'
  AND a.predicate IN ['DEFINES_EXIT_AWARD','PERMITS_REENTRY','RESERVES_AWARD_REQUIREMENTS_TO_HEI']
RETURN a.predicate,a.normalized_statement,rule{.*} AS rule,scope.name AS scope,
       document.title AS source,clause.clause_number AS clause,document.canonical_url AS source_url
ORDER BY a.predicate;

// POLICY-03: Programme confirmation boundary.
// $programme_offering_code is required.
MATCH (p:ProgrammeOffering {programme_offering_code:$programme_offering_code})
OPTIONAL MATCH (p)-[:ADOPTS_POLICY]->(a:PolicyAssertion)-[:ASSERTS_RULE]->(rule:PolicyRule)
OPTIONAL MATCH (a)-[:SUPPORTED_BY]->(:SourceRecord)-[:EXTRACTED_FROM]->(document:PolicyDocument)
RETURN p.name AS programme,p.governance_status AS programme_status,
       collect(DISTINCT {predicate:a.predicate,statement:a.normalized_statement,
                         rule:rule{.*},source:document.title,url:document.canonical_url}) AS confirmed_policy_evidence;

// RSA backend query catalogue — Neo4j 5.x, read-only and parameterized.
// Execute one query at a time from a server-side Neo4j driver.
// Never accept Cypher text from the browser.

// -----------------------------------------------------------------------------
// API-01: Database health and graph inventory
// Parameters: none
// -----------------------------------------------------------------------------
CALL {
  MATCH (u:Universe) RETURN count(u) AS universes
}
CALL {
  MATCH (d:Domain) RETURN count(d) AS domains
}
CALL {
  MATCH (s:Stream) RETURN count(s) AS streams
}
CALL {
  MATCH (c:CareerOutcome) RETURN count(c) AS careers
}
CALL {
  MATCH (sr:SourceRecord) RETURN count(sr) AS source_records
}
CALL {
  MATCH (:Stream)-[r:LEADS_TO]->(:CareerOutcome) RETURN count(r) AS career_paths
}
RETURN 'ok' AS status, universes, domains, streams, careers, source_records,
       career_paths, datetime() AS checked_at;

// -----------------------------------------------------------------------------
// API-02: Universe catalogue for profile forms and navigation
// Parameters: none
// -----------------------------------------------------------------------------
MATCH (u:Universe)
OPTIONAL MATCH (d:Domain)-[:BELONGS_TO_UNIVERSE]->(u)
OPTIONAL MATCH (s:Stream)-[:BELONGS_TO_UNIVERSE]->(u)
OPTIONAL MATCH (c:CareerOutcome)-[:BELONGS_TO_UNIVERSE]->(u)
RETURN u.universe_code AS code, u.name AS name,
       u.governance_status AS governance_status,
       u.instance_data_status AS data_status,
       count(DISTINCT d) AS domain_count,
       count(DISTINCT s) AS stream_count,
       count(DISTINCT c) AS career_count
ORDER BY name;

// -----------------------------------------------------------------------------
// API-03: Full-text candidate retrieval for NLP/GraphRAG
// Parameters:
//   $search_text     String, escaped Lucene search text; example "engineering"
//   $candidate_limit Integer, 1..50
// -----------------------------------------------------------------------------
CALL db.index.fulltext.queryNodes(
  'rsa_discovery',
  $search_text,
  {limit: $candidate_limit}
) YIELD node, score
OPTIONAL MATCH (node)-[:BELONGS_TO_UNIVERSE]->(u:Universe)
RETURN labels(node) AS labels,
       coalesce(node.stream_code, node.career_outcome_code, node.degree_code,
                node.institution_code, node.skill_code, node.entrance_exam_code) AS code,
       node.name AS name, node.description AS description,
       u.universe_code AS universe_code, u.name AS universe,
       node.governance_status AS governance_status, score
ORDER BY score DESC, name
LIMIT $candidate_limit;

// -----------------------------------------------------------------------------
// API-04: Aspirant-profile career recommendations
// Parameters:
//   $universe_codes    List<String>; [] means all universes
//   $interest_keywords List<String>; normalized words/phrases, at least one
//   $education_stage   String or null; used as a soft evidence match
//   $result_limit      Integer, 1..25
// Notes:
//   This ranks source-backed graph paths; it is not a psychological assessment.
// -----------------------------------------------------------------------------
MATCH (u:Universe)<-[:BELONGS_TO_UNIVERSE]-(s:Stream)-[:LEADS_TO]->(c:CareerOutcome)
OPTIONAL MATCH (s)-[:CONTAINED_IN]->(d:Domain)
WITH u, s, c, d,
     [keyword IN $interest_keywords
      WHERE toLower(coalesce(s.name, '')) CONTAINS toLower(keyword)
         OR toLower(coalesce(s.description, '')) CONTAINS toLower(keyword)
         OR toLower(coalesce(d.name, '')) CONTAINS toLower(keyword)
         OR toLower(coalesce(d.description, '')) CONTAINS toLower(keyword)
         OR toLower(coalesce(c.name, '')) CONTAINS toLower(keyword)
         OR toLower(coalesce(c.description, '')) CONTAINS toLower(keyword)] AS matched_keywords
WHERE (size($universe_codes) = 0 OR u.universe_code IN $universe_codes)
  AND size(matched_keywords) > 0
WITH u, s, c, d, matched_keywords,
     size(matched_keywords) * 10
       + CASE WHEN u.universe_code IN $universe_codes THEN 3 ELSE 0 END
       + CASE WHEN $education_stage IS NOT NULL AND
                    (toLower(coalesce(s.minimum_entry_stage, '')) CONTAINS toLower($education_stage)
                     OR toLower(coalesce(s.education_requirement, '')) CONTAINS toLower($education_stage)
                     OR toLower(coalesce(s.recommended_pathway, '')) CONTAINS toLower($education_stage))
              THEN 2 ELSE 0 END AS relevance_score
RETURN c.career_outcome_code AS career_code, c.name AS career,
       s.stream_code AS stream_code, s.name AS pathway,
       d.domain_code AS domain_code, d.name AS domain,
       u.universe_code AS universe_code, u.name AS universe,
       matched_keywords, relevance_score,
       s.minimum_entry_stage AS minimum_entry_stage,
       s.education_requirement AS education_requirement,
       s.recommended_pathway AS recommended_pathway,
       c.governance_status AS governance_status
ORDER BY relevance_score DESC, career
LIMIT $result_limit;

// -----------------------------------------------------------------------------
// API-05: Career detail and source-backed explanation
// Parameters: $career_code String
// -----------------------------------------------------------------------------
MATCH (c:CareerOutcome {career_outcome_code: $career_code})
OPTIONAL MATCH (s:Stream)-[:LEADS_TO]->(c)
OPTIONAL MATCH (s)-[:CONTAINED_IN]->(d:Domain)
OPTIONAL MATCH (c)-[:BELONGS_TO_UNIVERSE]->(u:Universe)
OPTIONAL MATCH (c)-[:SUPPORTED_BY_SOURCE]->(career_source:SourceRecord)
OPTIONAL MATCH (s)-[:SUPPORTED_BY_SOURCE]->(stream_source:SourceRecord)
WITH c, s, d, u,
     collect(DISTINCT career_source)[0..5] + collect(DISTINCT stream_source)[0..5] AS source_nodes
RETURN c.career_outcome_code AS career_code, c.name AS career,
       c.description AS description, c.governance_status AS governance_status,
       s.stream_code AS stream_code, s.name AS pathway,
       s.minimum_entry_stage AS minimum_entry_stage,
       s.education_requirement AS education_requirement,
       s.recommended_pathway AS recommended_pathway,
       d.domain_code AS domain_code, d.name AS domain,
       u.universe_code AS universe_code, u.name AS universe,
       [source IN source_nodes WHERE source IS NOT NULL |
         source{.source_record_code, .source_workbook, .source_sheet,
                .source_row, .source_url, .content_hash}][0..5] AS sources;

// -----------------------------------------------------------------------------
// API-06: Compare selected careers
// Parameters: $career_codes List<String>, 2..5 codes
// -----------------------------------------------------------------------------
UNWIND $career_codes AS career_code
MATCH (c:CareerOutcome {career_outcome_code: career_code})
OPTIONAL MATCH (s:Stream)-[:LEADS_TO]->(c)
OPTIONAL MATCH (s)-[:CONTAINED_IN]->(d:Domain)
OPTIONAL MATCH (c)-[:BELONGS_TO_UNIVERSE]->(u:Universe)
RETURN c.career_outcome_code AS career_code, c.name AS career,
       c.description AS description, c.governance_status AS governance_status,
       collect(DISTINCT s.name) AS pathways,
       collect(DISTINCT d.name) AS domains,
       collect(DISTINCT u.name) AS universes,
       collect(DISTINCT s.minimum_entry_stage) AS entry_stages,
       collect(DISTINCT s.recommended_pathway) AS recommended_pathways
ORDER BY career;

// -----------------------------------------------------------------------------
// API-07: Traceability result for a displayed career/pathway
// Parameters: $career_code String
// -----------------------------------------------------------------------------
MATCH (c:CareerOutcome {career_outcome_code: $career_code})
OPTIONAL MATCH (s:Stream)-[:LEADS_TO]->(c)
OPTIONAL MATCH (c)-[:SUPPORTED_BY_SOURCE]->(cs:SourceRecord)
OPTIONAL MATCH (s)-[:SUPPORTED_BY_SOURCE]->(ss:SourceRecord)
WITH c, s, collect(DISTINCT cs) + collect(DISTINCT ss) AS evidence
RETURN c.career_outcome_code AS career_code, c.name AS career,
       s.stream_code AS stream_code, s.name AS pathway,
       [record IN evidence WHERE record IS NOT NULL |
         record{.source_record_code, .source_workbook, .source_sheet,
                .source_row, .source_url, .content_hash}][0..10] AS evidence,
       size([record IN evidence WHERE record IS NOT NULL]) AS evidence_count;

// -----------------------------------------------------------------------------
// API-08: Backend integrity indicators
// Parameters: none
// -----------------------------------------------------------------------------
CALL {
  MATCH (c:CareerOutcome)
  WHERE NOT EXISTS { MATCH (:Stream)-[:LEADS_TO]->(c) }
  RETURN count(c) AS careers_without_pathway
}
CALL {
  MATCH (s:Stream)
  WHERE NOT EXISTS { MATCH (s)-[:CONTAINED_IN]->(:Domain) }
  RETURN count(s) AS streams_without_domain
}
CALL {
  MATCH (n)
  WHERE (n:Domain OR n:Stream OR n:CareerOutcome)
    AND NOT EXISTS { MATCH (n)-[:SUPPORTED_BY_SOURCE]->(:SourceRecord) }
  RETURN count(n) AS entities_without_source
}
RETURN careers_without_pathway, streams_without_domain, entities_without_source,
       CASE WHEN careers_without_pathway = 0 AND streams_without_domain = 0
                  AND entities_without_source = 0
            THEN 'PASS' ELSE 'REVIEW' END AS status;

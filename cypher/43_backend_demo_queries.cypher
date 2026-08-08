// Executable backend demonstrations — no external parameters required.

// DEMO A: live database inventory
CALL {
  MATCH (u:Universe) RETURN count(u) AS universes
}
CALL {
  MATCH (s:Stream) RETURN count(s) AS streams
}
CALL {
  MATCH (c:CareerOutcome) RETURN count(c) AS careers
}
CALL {
  MATCH (:Stream)-[r:LEADS_TO]->(:CareerOutcome) RETURN count(r) AS career_paths
}
RETURN universes, streams, careers, career_paths, datetime() AS checked_at;

// DEMO B: engineering-related pathways
WITH ['engineering', 'engineer'] AS interest_keywords
MATCH (u:Universe)<-[:BELONGS_TO_UNIVERSE]-(s:Stream)-[:LEADS_TO]->(c:CareerOutcome)
OPTIONAL MATCH (s)-[:CONTAINED_IN]->(d:Domain)
WITH u, s, c, d,
     [keyword IN interest_keywords
      WHERE toLower(coalesce(s.name, '')) CONTAINS keyword
         OR toLower(coalesce(d.name, '')) CONTAINS keyword
         OR toLower(coalesce(c.name, '')) CONTAINS keyword] AS matched_keywords
WHERE size(matched_keywords) > 0
RETURN c.career_outcome_code AS career_code, c.name AS career,
       s.name AS pathway, d.name AS domain, u.name AS universe,
       matched_keywords, size(matched_keywords) * 10 AS relevance_score
ORDER BY relevance_score DESC, career LIMIT 20;

// DEMO C: aspirant interested in law and technology
WITH ['UNI-LAW', 'UNI-INTERDISCIPLINARY'] AS preferred_universes,
     ['law', 'technology', 'cyber'] AS interest_keywords
MATCH (u:Universe)<-[:BELONGS_TO_UNIVERSE]-(s:Stream)-[:LEADS_TO]->(c:CareerOutcome)
OPTIONAL MATCH (s)-[:CONTAINED_IN]->(d:Domain)
WITH u, s, c, d, preferred_universes,
     [keyword IN interest_keywords
      WHERE toLower(coalesce(s.name, '')) CONTAINS keyword
         OR toLower(coalesce(s.description, '')) CONTAINS keyword
         OR toLower(coalesce(d.name, '')) CONTAINS keyword
         OR toLower(coalesce(d.description, '')) CONTAINS keyword
         OR toLower(coalesce(c.name, '')) CONTAINS keyword
         OR toLower(coalesce(c.description, '')) CONTAINS keyword] AS matches
WHERE u.universe_code IN preferred_universes AND size(matches) > 0
RETURN c.career_outcome_code AS career_code, c.name AS career,
       s.name AS pathway, d.name AS domain, u.name AS universe,
       matches, size(matches) * 10 + 3 AS relevance_score
ORDER BY relevance_score DESC, career LIMIT 20;

// DEMO D: evidence for one populated career selected dynamically
MATCH (c:CareerOutcome)<-[:LEADS_TO]-(s:Stream)
WHERE c.governance_status IN ['Validated', 'Published', 'Validated baseline']
WITH c, s ORDER BY c.name LIMIT 1
OPTIONAL MATCH (c)-[:SUPPORTED_BY_SOURCE]->(cs:SourceRecord)
OPTIONAL MATCH (s)-[:SUPPORTED_BY_SOURCE]->(ss:SourceRecord)
WITH c, s, collect(DISTINCT cs) + collect(DISTINCT ss) AS evidence
RETURN c.career_outcome_code AS career_code, c.name AS career, s.name AS pathway,
       [record IN evidence WHERE record IS NOT NULL |
         record{.source_record_code, .source_workbook, .source_sheet,
                .source_row, .source_url, .content_hash}][0..5] AS evidence;

CALL () {
  MATCH (i:Interest {semantic_layer_version:'2.0-candidate'})
  RETURN count(i) AS concepts
}
CALL () {
  MATCH (s:Stream {semantic_enrichment_version:'2.0'})
  RETURN count(s) AS enriched_streams, count(DISTINCT s.universe_code) AS property_universes
}
CALL () {
  MATCH (s:Stream {semantic_enrichment_version:'2.0'})-[:BELONGS_TO_UNIVERSE]->(u:Universe)
  RETURN count(DISTINCT u) AS graph_universes
}
CALL () {
  MATCH (:Stream)-[r:ALIGNS_WITH_INTEREST {semantic_layer_version:'2.0-candidate'}]->(:Interest)
  RETURN count(r) AS candidate_links
}
CALL () {
  MATCH (s:Stream {semantic_enrichment_version:'2.0'})
  OPTIONAL MATCH (s)-[r:ALIGNS_WITH_INTEREST {semantic_layer_version:'2.0-candidate'}]->(:Interest)
  WITH s, count(r) AS link_count
  RETURN max(link_count) AS maximum_links_per_stream
}
CALL () {
  MATCH (s:Stream {semantic_enrichment_version:'2.0'})
  WHERE trim(coalesce(s.semantic_text,'')) = '' OR size(coalesce(s.semantic_source_record_codes,[])) = 0
  RETURN count(s) AS incomplete_enrichment
}
CALL () {
  MATCH (:Stream)-[r:ALIGNS_WITH_INTEREST {semantic_layer_version:'2.0-candidate'}]->(:Interest)
  WHERE r.governance_status <> 'Candidate'
     OR r.inference_method <> 'CONTROLLED_RULE_FROM_SOURCE_TEXT'
     OR r.alignment_strength < 0.65 OR r.alignment_strength > 0.95
  RETURN count(r) AS invalid_candidate_links
}
RETURN concepts, enriched_streams, property_universes, graph_universes,
       candidate_links, maximum_links_per_stream, incomplete_enrichment,
       invalid_candidate_links,
       CASE WHEN concepts = 25 AND enriched_streams = 686 AND graph_universes = 6
                  AND candidate_links = 1666 AND maximum_links_per_stream <= 3
                  AND incomplete_enrichment = 0 AND invalid_candidate_links = 0
            THEN 'PASS' ELSE 'REVIEW' END AS status;

// Expected: 12 concepts, 41 enriched streams, and no orphan candidate links.
CALL () { MATCH (i:Interest {semantic_layer_version:'1.0-candidate'}) RETURN count(i) AS concepts }
CALL () { MATCH (s:Stream {semantic_enrichment_version:'1.0'}) RETURN count(s) AS enriched_streams }
CALL () { MATCH (:Stream)-[r:ALIGNS_WITH_INTEREST {semantic_layer_version:'1.0-candidate'}]->(:Interest) RETURN count(r) AS candidate_links }
CALL () {
  MATCH (s:Stream {semantic_enrichment_version:'1.0'})
  WHERE trim(coalesce(s.semantic_text,'')) = '' OR size(coalesce(s.semantic_source_record_codes,[])) = 0
  RETURN count(s) AS incomplete_enrichment
}
CALL () {
  MATCH (:Stream)-[r:ALIGNS_WITH_INTEREST {semantic_layer_version:'1.0-candidate'}]->(:Interest)
  WHERE r.governance_status <> 'Candidate' OR r.inference_method <> 'CONTROLLED_RULE_FROM_SOURCE_TEXT'
  RETURN count(r) AS ungoverned_links
}
RETURN concepts, enriched_streams, candidate_links, incomplete_enrichment, ungoverned_links,
       CASE WHEN concepts = 12 AND enriched_streams = 41 AND candidate_links > 0
                  AND incomplete_enrichment = 0 AND ungoverned_links = 0
            THEN 'PASS' ELSE 'REVIEW' END AS status;


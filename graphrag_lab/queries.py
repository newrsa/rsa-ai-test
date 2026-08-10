INVENTORY = """
CALL () { MATCH (u:Universe) RETURN count(u) AS universes }
CALL () { MATCH (d:Domain) RETURN count(d) AS domains }
CALL () { MATCH (s:Stream) RETURN count(s) AS streams }
CALL () { MATCH (c:CareerOutcome) RETURN count(c) AS careers }
CALL () { MATCH (sr:SourceRecord) RETURN count(sr) AS source_records }
RETURN universes, domains, streams, careers, source_records
"""

UNIVERSE_OVERVIEW = """
MATCH (u:Universe)
OPTIONAL MATCH (d:Domain)-[:BELONGS_TO_UNIVERSE]->(u)
OPTIONAL MATCH (s:Stream)-[:BELONGS_TO_UNIVERSE]->(u)
OPTIONAL MATCH (c:CareerOutcome)-[:BELONGS_TO_UNIVERSE]->(u)
RETURN u.universe_code AS code, u.name AS universe,
       u.governance_status AS governance_status,
       u.instance_data_status AS data_status,
       count(DISTINCT d) AS domains, count(DISTINCT s) AS streams,
       count(DISTINCT c) AS careers
ORDER BY universe
"""

CANDIDATES = """
CALL db.index.fulltext.queryNodes('rsa_discovery', $search_text, {limit: $limit})
YIELD node, score
OPTIONAL MATCH (node)-[:BELONGS_TO_UNIVERSE]->(u:Universe)
OPTIONAL MATCH (node:Stream)-[:CONTAINED_IN]->(d:Domain)
OPTIONAL MATCH (node:Stream)-[:LEADS_TO]->(sc:CareerOutcome)
OPTIONAL MATCH (ss:Stream)-[:LEADS_TO]->(node:CareerOutcome)
OPTIONAL MATCH (ss)-[:CONTAINED_IN]->(sd:Domain)
WITH node, score, u, d, sc, ss, sd
OPTIONAL MATCH (node)-[:SUPPORTED_BY_SOURCE]->(direct_source:SourceRecord)
OPTIONAL MATCH (ss)-[:SUPPORTED_BY_SOURCE]->(path_source:SourceRecord)
WITH node, score, u, d, sc, ss, sd,
     collect(DISTINCT direct_source) + collect(DISTINCT path_source) AS source_nodes
RETURN labels(node) AS labels,
       coalesce(node.stream_code, node.career_outcome_code, node.degree_code,
                node.institution_code, node.skill_code, node.entrance_exam_code) AS code,
       node.name AS name, node.description AS description,
       u.universe_code AS universe_code, u.name AS universe,
       coalesce(d.name, sd.name) AS domain,
       coalesce(sc.name, CASE WHEN node:CareerOutcome THEN node.name END) AS career,
       coalesce(ss.name, CASE WHEN node:Stream THEN node.name END) AS pathway,
       coalesce(ss.minimum_entry_stage, node.minimum_entry_stage) AS minimum_entry_stage,
       coalesce(ss.education_requirement, node.education_requirement) AS education_requirement,
       coalesce(ss.recommended_pathway, node.recommended_pathway) AS recommended_pathway,
       node.governance_status AS governance_status, score,
       CASE $education_stage
         WHEN '8th' THEN coalesce(ss.exploration_8th, node.exploration_8th)
         WHEN '9th' THEN coalesce(ss.exploration_9th, node.exploration_9th)
         WHEN '10th' THEN coalesce(ss.exploration_10th, node.exploration_10th)
         ELSE null
       END AS stage_guidance,
       coalesce(ss.key_subjects_text, node.key_subjects_text) AS key_subjects,
       coalesce(ss.supporting_activities_text, node.supporting_activities_text) AS supporting_activities,
       coalesce(ss.work_contexts_text, node.work_contexts_text) AS work_contexts,
       coalesce(ss.semantic_source_record_codes, node.semantic_source_record_codes) AS source_record_codes,
       [source IN source_nodes WHERE source IS NOT NULL |
         source{.source_record_code, .source_workbook, .source_sheet,
                .source_row, .source_url, .content_hash}][0..5] AS sources
ORDER BY score DESC, name
LIMIT $limit
"""

SEMANTIC_CANDIDATES = """
CALL db.index.fulltext.queryNodes('rsa_semantic_concepts', $search_text, {limit: 5})
YIELD node AS interest, score AS concept_score
MATCH (stream:Stream)-[alignment:ALIGNS_WITH_INTEREST]->(interest:Interest)
WHERE alignment.semantic_layer_version = '2.0-candidate'
WITH stream,
     collect({interest: interest, concept_score: concept_score, alignment: alignment}) AS hits,
     sum(concept_score * alignment.alignment_strength) AS combined_score
OPTIONAL MATCH (stream)-[:LEADS_TO]->(career:CareerOutcome)
OPTIONAL MATCH (stream)-[:CONTAINED_IN]->(domain:Domain)
OPTIONAL MATCH (stream)-[:BELONGS_TO_UNIVERSE]->(universe:Universe)
RETURN stream.stream_code AS code, stream.name AS name,
       ['Stream'] AS labels, stream.description AS description,
       universe.universe_code AS universe_code, universe.name AS universe,
       domain.name AS domain, career.name AS career, stream.name AS pathway,
       hits[0].interest.interest_code AS matched_concept_code,
       hits[0].interest.name AS matched_concept,
       [hit IN hits | hit.interest.name] AS matched_concepts,
       [hit IN hits | hit.interest.aliases] AS concept_aliases,
       reduce(signals = [], hit IN hits | signals + hit.alignment.matched_signals) AS matched_source_signals,
       reduce(strength = 0.0, hit IN hits |
         CASE WHEN hit.alignment.alignment_strength > strength
              THEN hit.alignment.alignment_strength ELSE strength END) AS alignment_strength,
       'Candidate' AS alignment_status,
       combined_score AS score,
       CASE $education_stage
         WHEN '8th' THEN stream.exploration_8th
         WHEN '9th' THEN stream.exploration_9th
         WHEN '10th' THEN stream.exploration_10th
         ELSE null
       END AS stage_guidance,
       stream.key_subjects_text AS key_subjects,
       stream.supporting_activities_text AS supporting_activities,
       stream.work_contexts_text AS work_contexts,
       stream.semantic_source_record_codes AS source_record_codes,
       [] AS sources
ORDER BY size(hits) DESC, score DESC, name
LIMIT $limit
"""

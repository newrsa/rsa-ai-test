// All-universe source-backed semantic enrichment — Neo4j 5.x, idempotent.
// Replaces only previously generated candidate semantic alignments.

CREATE CONSTRAINT semantic_interest_code_unique IF NOT EXISTS
FOR (n:Interest) REQUIRE n.interest_code IS UNIQUE;

CREATE FULLTEXT INDEX rsa_semantic_concepts IF NOT EXISTS
FOR (n:Interest) ON EACH [n.name, n.description, n.aliases_text];

LOAD CSV WITH HEADERS FROM 'file:///rsa/all_universe_interest_concepts.csv' AS row
MERGE (interest:Interest {interest_code: row.interest_code})
ON CREATE SET interest.id = randomUUID(), interest.created_at = datetime()
SET interest.name = row.name,
    interest.aliases = split(row.aliases, ';'),
    interest.aliases_text = replace(row.aliases, ';', ' '),
    interest.description = row.description,
    interest.governance_status = row.governance_status,
    interest.semantic_layer_version = '2.0-candidate',
    interest.updated_at = datetime();

LOAD CSV WITH HEADERS FROM 'file:///rsa/all_universe_semantic_enrichment.csv' AS row
MATCH (stream:Stream {stream_code: row.stream_code})
SET stream.semantic_text = row.semantic_text,
    stream.key_subjects_text = row.key_subjects_text,
    stream.skills_text = row.skills_text,
    stream.supporting_activities_text = row.supporting_activities_text,
    stream.work_contexts_text = row.work_contexts_text,
    stream.education_pathway_text = row.education_pathway_text,
    stream.career_outcomes_text = row.career_outcomes_text,
    stream.exploration_8th = row.exploration_8th,
    stream.exploration_9th = row.exploration_9th,
    stream.exploration_10th = row.exploration_10th,
    stream.semantic_source_record_codes = split(row.source_record_codes, ';'),
    stream.semantic_enrichment_status = 'SOURCE_BACKED',
    stream.semantic_enrichment_version = '2.0',
    stream.updated_at = datetime();

// Generated candidate relationships are reproducible from the versioned CSV.
MATCH ()-[old:ALIGNS_WITH_INTEREST]->()
WHERE old.semantic_layer_version IN ['1.0-candidate', '2.0-candidate']
DELETE old;

LOAD CSV WITH HEADERS FROM 'file:///rsa/all_universe_interest_links.csv' AS row
MATCH (stream:Stream {stream_code: row.stream_code})
MATCH (interest:Interest {interest_code: row.interest_code})
MERGE (stream)-[alignment:ALIGNS_WITH_INTEREST]->(interest)
SET alignment.alignment_strength = toFloat(row.confidence),
    alignment.matched_signals = split(row.matched_signals, ';'),
    alignment.inference_method = row.inference_method,
    alignment.governance_status = row.governance_status,
    alignment.semantic_layer_version = '2.0-candidate',
    alignment.updated_at = datetime();


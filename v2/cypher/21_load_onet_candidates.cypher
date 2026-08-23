// O*NET candidate loader for Neo4j 5.x.
// Copy staging/validated/onet/<release> to <neo4j-import>/rsa_v2/onet/<release>.
// Set the release once here for an easy demo/run.
:param release => '30.3';

LOAD CSV WITH HEADERS FROM 'file:///rsa_v2/onet/' + $release + '/occupations.csv' AS row
CALL (row) {
  MERGE (o:Entity:Occupation {canonical_code: row.canonical_code})
  ON CREATE SET o.entity_id = row.entity_id, o.created_at = datetime()
  SET o.name = row.name, o.description = row.description,
      o.governance_status = row.governance_status, o.updated_at = datetime()
  MERGE (x:ExternalIdentifier {namespace: 'ONET_SOC', external_code: row.onet_soc_code})
  ON CREATE SET x.entity_id = randomUUID(), x.canonical_code = 'EXT-ONET-SOC-' + row.onet_soc_code
  MERGE (o)-[:HAS_EXTERNAL_IDENTIFIER]->(x)
} IN TRANSACTIONS OF 1000 ROWS;

LOAD CSV WITH HEADERS FROM 'file:///rsa_v2/onet/' + $release + '/competencies.csv' AS row
CALL (row) {
  MERGE (c:Entity:Competency {canonical_code: row.canonical_code})
  ON CREATE SET c.entity_id = row.entity_id, c.created_at = datetime()
  SET c.name = row.name, c.competency_type = row.competency_type,
      c.governance_status = row.governance_status, c.updated_at = datetime()
  MERGE (x:ExternalIdentifier {namespace: 'ONET_ELEMENT', external_code: row.onet_element_id})
  ON CREATE SET x.entity_id = randomUUID(), x.canonical_code = 'EXT-ONET-ELEMENT-' + row.onet_element_id
  MERGE (c)-[:HAS_EXTERNAL_IDENTIFIER]->(x)
} IN TRANSACTIONS OF 1000 ROWS;

LOAD CSV WITH HEADERS FROM 'file:///rsa_v2/onet/' + $release + '/occupational_requirements.csv' AS row
CALL (row) {
  MATCH (o:Occupation {canonical_code: row.occupation_code})
  MATCH (c:Competency {canonical_code: row.competency_code})
  MERGE (r:Entity:OccupationalRequirement {canonical_code: row.canonical_code})
  ON CREATE SET r.entity_id = row.entity_id, r.created_at = datetime()
  SET r.source_dataset = row.source_dataset, r.source_release = row.source_release,
      r.scale_ids = row.scale_ids, r.importance = CASE row.importance WHEN '' THEN null ELSE toFloat(row.importance) END,
      r.level = CASE row.level WHEN '' THEN null ELSE toFloat(row.level) END,
      r.data_value = CASE row.data_value WHEN '' THEN null ELSE toFloat(row.data_value) END,
      r.governance_status = row.governance_status, r.updated_at = datetime()
  MERGE (o)-[:HAS_OCCUPATIONAL_REQUIREMENT]->(r)
  MERGE (r)-[:REQUIREMENT_FOR]->(c)
} IN TRANSACTIONS OF 1000 ROWS;

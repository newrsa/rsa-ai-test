// Failure queries must return zero. Coverage queries are informational.
MATCH (o:Occupation)
WHERE EXISTS { MATCH (o)-[:HAS_EXTERNAL_IDENTIFIER]->(:ExternalIdentifier {namespace: 'ONET_SOC'}) }
RETURN 'O*NET competency coverage' AS metric,
       count(o) AS total_occupations,
       count(CASE WHEN EXISTS { MATCH (o)-[:HAS_OCCUPATIONAL_REQUIREMENT]->(:OccupationalRequirement) } THEN 1 END) AS occupations_with_requirements,
       count(CASE WHEN NOT EXISTS { MATCH (o)-[:HAS_OCCUPATIONAL_REQUIREMENT]->(:OccupationalRequirement) } THEN 1 END) AS occupations_without_requirements;

MATCH (r:OccupationalRequirement)
WHERE NOT EXISTS { MATCH (:Occupation)-[:HAS_OCCUPATIONAL_REQUIREMENT]->(r)-[:REQUIREMENT_FOR]->(:Competency) }
RETURN 'orphan requirements' AS test, count(r) AS failure_count;

MATCH (r:OccupationalRequirement)
WHERE r.source_release IS NULL OR trim(r.source_release) = ''
RETURN 'requirements without source release' AS test, count(r) AS failure_count;

MATCH (n:Entity)
WITH n.canonical_code AS code, count(*) AS occurrences
WHERE occurrences > 1
RETURN 'duplicate canonical codes' AS test, count(*) AS failure_count;

MATCH (o:Occupation)-[:HAS_OCCUPATIONAL_REQUIREMENT]->(r)-[:REQUIREMENT_FOR]->(c:Competency)
RETURN o.name AS occupation, c.competency_type AS type, c.name AS competency,
       r.importance AS importance, r.level AS level
ORDER BY importance DESC
LIMIT 20;

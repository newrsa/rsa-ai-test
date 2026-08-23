// O*NET-specific schema additions for Neo4j 5.x / 2026.x.
// Execute only against the separate rsa-kg-v2 database.

CREATE CONSTRAINT onet_occupation_code_unique IF NOT EXISTS
FOR (n:Occupation) REQUIRE n.canonical_code IS UNIQUE;

CREATE CONSTRAINT onet_competency_code_unique IF NOT EXISTS
FOR (n:Competency) REQUIRE n.canonical_code IS UNIQUE;

CREATE CONSTRAINT onet_requirement_code_unique IF NOT EXISTS
FOR (n:OccupationalRequirement) REQUIRE n.canonical_code IS UNIQUE;

CREATE CONSTRAINT onet_external_identifier_unique IF NOT EXISTS
FOR (n:ExternalIdentifier) REQUIRE (n.namespace, n.external_code) IS UNIQUE;

CREATE RANGE INDEX onet_requirement_source_release IF NOT EXISTS
FOR (n:OccupationalRequirement) ON (n.source_release);

CREATE RANGE INDEX onet_competency_type IF NOT EXISTS
FOR (n:Competency) ON (n.competency_type);

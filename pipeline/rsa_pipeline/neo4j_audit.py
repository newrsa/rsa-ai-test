from __future__ import annotations

from .manifest import RemoteFile


def register_file(settings, batch_id: str, item: RemoteFile, universe: str, local_path: str) -> None:
    if not settings.neo4j_password:
        raise RuntimeError("RSA_NEO4J_PASSWORD is required for a live load")
    from neo4j import GraphDatabase

    driver = GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_username, settings.neo4j_password))
    query = """
    MERGE (b:LoadBatch {load_batch_id: $batch_id})
    ON CREATE SET b.started_at=datetime(), b.pipeline_version='0.1.0', b.status='RUNNING'
    MERGE (f:IngestedFile {drive_file_id: $file_id, source_revision: $modified_time})
    SET f.name=$name, f.checksum=$checksum, f.size=$size, f.universe=$universe,
        f.staged_path=$local_path, f.validated_at=datetime(), f.status='VALIDATED'
    MERGE (b)-[:CONTAINS_FILE]->(f)
    """
    with driver.session(database=settings.neo4j_database) as session:
        session.run(query, batch_id=batch_id, file_id=item.file_id, modified_time=item.modified_time,
                    name=item.name, checksum=item.checksum, size=item.size, universe=universe,
                    local_path=local_path).consume()
    driver.close()

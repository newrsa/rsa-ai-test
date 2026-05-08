CREATE DATABASE rag_db1 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE rag_db1;
GRANT SELECT, INSERT, UPDATE, DELETE
ON rag_db1.*
TO 'rag'@'%';

CREATE TABLE document_embeddings (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(500),
    chunk_index INT,
    chunk_text LONGTEXT,
    embedding JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

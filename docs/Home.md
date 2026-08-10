# RSA Career Knowledge Graph Wiki

This wiki explains how the RSA career ontology is represented, loaded, governed, tested, and prepared for GraphRAG.

## Navigation

- [Architecture](Architecture.md)
- [Neo4j setup and loading](Neo4j-Setup-and-Loading.md)
- [Validation and regression](Validation-and-Regression.md)
- [Data governance](Data-Governance.md)
- [GraphRAG roadmap](GraphRAG-Roadmap.md)
- [Backend query and aspirant contract](Backend-Query-and-Aspirant-Contract.md)
- [Aspirant answer presentation contract](Aspirant-Answer-Presentation-Contract.md)
- [Source and evidence architecture](Source-Evidence-Architecture.md)
- [Education policy evidence layer](Policy-Evidence-Layer.md)
- [Requirements and test baseline](00_requirements_and_test_baseline.md)
- [Schema design](03_schema_design.md)
- [Cypher guide](06_cypher_guide.md)
- [Question bank](reference/Question_Bank_All_Ontologies_NEP2020.md)
- [Structural integrity test set](reference/RSA_SCC_Structural_Integrity_Test_Set.md)
- [GAS rulebook](reference/RSA_GAS_Rulebook_v1.2.md)

## Governing principle

The project follows a test-driven graph sequence: requirements and question-bank coverage are established first, the ontology is assessed against them, the property graph is designed, source data is aligned, Cypher is executed, and integrity/query regression is run before publication.

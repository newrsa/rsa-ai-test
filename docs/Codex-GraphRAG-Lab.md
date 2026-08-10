# Codex GraphRAG Lab

This lab lets the project team test evidence-grounded natural-language answers before building a production model API. Neo4j performs retrieval; Codex reads a generated evidence packet and composes the explanation.

It is a retrieval-and-evaluation prototype, not a trained language model and not unrestricted text-to-Cypher.

## Flow

```text
natural-language question
  -> deterministic intent and persona planner
  -> reviewed read-only Cypher
  -> bounded graph paths and SourceRecord evidence
  -> Markdown evidence packet
  -> Codex grounded explanation
```

## First-time setup

Install the small database-driver dependency:

```powershell
python -m pip install -r requirements-graphrag.txt
```

Use an individual Neo4j account with the built-in `reader` role. Set these environment variables in PowerShell; do not place the real password in Git:

```powershell
$env:NEO4J_URI='neo4j+ssc://127.0.0.1:7687'
$env:NEO4J_DATABASE='neo4j'
$env:NEO4J_USERNAME='your_read_only_username'
$env:NEO4J_PASSWORD='your_password'
```

The local machine running Neo4j and Tailscale must be online.

Trusted developers connecting from another Tailscale device must use the direct private endpoint:

```powershell
$env:NEO4J_URI='bolt+ssc://<TAILSCALE_IP>:7687'
```

The `bolt+ssc` scheme is intentional: Tailscale Serve forwards the encrypted Bolt connection to Neo4j's localhost listener without exposing port 7687 on Wi-Fi.

## Generate an evidence packet

From the repository root:

```powershell
python -m graphrag_lab.cli "What engineering careers can I explore after 12th?" --persona aspirant --output work/engineering.md
```

Leader example:

```powershell
python -m graphrag_lab.cli "What is covered in each universe and how mature is the data?" --persona leader --output work/universe-coverage.md
```

Open the generated file in Codex and ask: `Answer the question using this evidence packet.` Codex should explain only returned facts, show evidence gaps, and avoid treating career exploration as an admission decision.

Alternatively, while this repository is open in Codex, ask: `Run the GraphRAG lab for <your question> as an aspirant and explain only its evidence packet.` This keeps retrieval and explanation as two visible, testable steps.

## What the first version handles

- leader universe coverage and governance summaries;
- career and pathway discovery;
- comparison intent detection;
- source and traceability questions;
- bounded lexical entity retrieval from the Neo4j full-text index;
- separate aspirant and leader explanation instructions.

The first version does not yet provide semantic embeddings, reranking, conversation memory, personalized eligibility decisions, or an independently hosted language model.

## Evaluation

Run the deterministic tests:

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

For question-bank testing, capture: question, expected intent, expected entities, retrieved graph codes, whether source records were present, answer completeness, unsupported claims, and reviewer notes. Fail a case when the answer asserts a fact absent from its evidence packet.

## Production migration

The same modules can later sit behind an API. Replace the deterministic term extractor with a structured model call, add embeddings and reranking, and preserve the reviewed query allowlist, read-only database role, evidence packet, limits, and insufficiency behavior.

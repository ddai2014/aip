# Internal Policy Assistant: Retrieval Architecture Lab

A Python, standard-library-first internal policy assistant for AIP-C01 study. It returns cited policy passages and applies role filtering before retrieval. The project includes four retrieval choices so you can compare the design decisions in Task 1.1 and Task 1.5.

## Run locally

```bash
python -m unittest discover -s tests -v
python app.py
```

Open `http://127.0.0.1:8000`. Choose an Employee role and a retrieval mode from the GUI. Local RAG and non-GenAI search run with no packages or AWS account.

## Retrieval implementations

| Mode | Class | What it does | Required configuration |
| --- | --- | --- | --- |
| Local RAG | `LocalRagRetriever` | Searches the local policy JSON, role-filters policy documents, and produces an extractive cited answer. This is the offline grounding baseline. | None |
| Managed RAG | `BedrockKnowledgeBaseRetriever` | Calls Amazon Bedrock Knowledge Bases `Retrieve` with a trusted-role metadata filter. Bedrock manages ingestion, chunking, embedding, and retrieval. | `boto3`, AWS credentials, `POLICY_ASSISTANT_KB_ID`, and indexed `audience` metadata |
| Custom RAG | `BedrockOpenSearchRetriever` | Generates a Bedrock embedding, then executes a SigV4-signed OpenSearch k-NN query with an `audience` filter. | `boto3`, AWS credentials, `POLICY_ASSISTANT_OPENSEARCH_ENDPOINT`; optionally set index/model/Region variables |
| Non-GenAI search | `NonGenAiSearchRetriever` | Uses keyword policy search and returns ranked, cited snippets without an FM, embeddings, or a vector store. | None |

The Bedrock-backed choices are disabled in the GUI until configured. `boto3` is intentionally optional so the local study project has no mandatory external libraries:

```bash
python -m pip install boto3
export POLICY_ASSISTANT_KB_ID=YOUR_KNOWLEDGE_BASE_ID
# or
export POLICY_ASSISTANT_OPENSEARCH_ENDPOINT=https://YOUR_DOMAIN_OR_COLLECTION_ENDPOINT
export POLICY_ASSISTANT_OPENSEARCH_INDEX=policy-chunks
export AWS_REGION=ca-central-1
```

For the Knowledge Bases option, index each retrievable policy chunk with a **single filterable `audience` value**. If a policy supports more than one role, create an authorized chunk/record for each audience or use an equivalent metadata design that preserves the pre-retrieval filter. For the custom OpenSearch option, the index must contain `embedding`, `audience`, `policy`, `section`, `text`, `owner`, `updated`, and `source_uri` fields. The OpenSearch request is signed through optional `boto3`/`botocore`; do not make a production OpenSearch endpoint anonymous.

## Comparison table

| Option | Data freshness | Control | Latency | Cost | Operational effort | Security |
| --- | --- | --- | --- | --- | --- | --- |
| Local RAG (extractive) | Manual file update/reload; ideal only for a small study corpus. | High code-level control, but no managed production ingestion or semantic retrieval. | Very low for small local corpora; no network/model call. | Minimal local cost. | Low for the demo; not a scalable production pattern. | Role filtering is enforced in the local store; no enterprise identity, encryption, or audit integration by default. |
| Managed RAG: Bedrock Knowledge Bases | Managed sync and ingestion from supported sources; validate sync failures and version metadata. | Moderate. Configure supported chunking, embeddings, metadata filters, and retrieval, but less control over internals. | Usually good for standard RAG; includes managed retrieval and optional generation latency. | Usage-based retrieval/ingestion/storage plus optional FM inference; lower engineering cost. | Low to medium. Focus on source governance, IAM, metadata, evaluation, and sync monitoring. | IAM, KMS, metadata filters, CloudTrail/CloudWatch, and Guardrails can be applied. Validate filters on every request; the FM must never make authorization decisions. |
| Custom RAG: Bedrock + OpenSearch | Event-driven or scheduled ingestion can update selected chunks immediately; the team owns freshness and deletion logic. | Highest. Own parsing, validation, chunks, embeddings, hybrid search, reranking, citations, and index tuning. | Tunable; embedding, vector query, optional reranking, and FM generation add stages. Can be optimized for p95 latency. | Embedding and FM usage plus OpenSearch capacity/storage/networking; higher engineering/operations cost. | Medium to high. Operate pipelines, index mappings/capacity, monitoring, backup, failures, and relevance tuning. | Use VPC/network controls, IAM/SigV4, KMS, fine-grained index access, and server-side trusted role filters. More flexibility also creates more misconfiguration risk. |
| Non-GenAI search | Direct index/file refresh; easiest to make current if backed by a normal search index. | High control of ranking and filters, but no semantic retrieval or synthesis. | Usually lowest production request latency because it has no embedding or FM invocation. | Lowest request cost; no model/token/embedding cost. | Low to medium, depending on the search service and ingestion pipeline. | Simplest attack surface: no prompt injection or FM data exposure. Still enforce identity, document-level authorization, audit logging, encryption, and safe snippets. |

## Recommended use in the capstone

1. Keep **Local RAG** as the deterministic grounding and authorization test baseline.
2. Use **non-GenAI search** as the low-cost fallback and as a business comparison point—some questions only need secure document search.
3. Build a **Bedrock Knowledge Bases** POC when managed ingestion and retrieval meet the policy metadata, citation, and role-filtering requirements.
4. Use **Bedrock + OpenSearch** when the POC demonstrates a need for custom connectors, hybrid/reranked retrieval, strict control of citation context, or advanced index/latency tuning.

## Security rules common to every mode

- Derive the role from a validated identity token in production. `X-Demo-Role` is a local demo aid only.
- Apply role/classification/effective-date filters **before** retrieval; do not let a prompt or tool argument choose authorization scope.
- Return policy ID, section, owner, version/update date, and source URI as citations.
- Do not treat a generated answer as evidence. If no authorized passage is found, return a no-answer/escalation response.
- Redact PII before logs, protect trace access, and test authorization and grounding regressions with the golden dataset.

## Project structure

```text
policy_assistant/
  application.py        Request orchestration and retriever selection
  policy_store.py       Local policy corpus and role-filtered lexical search
  local_rag.py          Local cited RAG baseline
  managed_rag.py        Amazon Bedrock Knowledge Bases implementation
  custom_rag.py         Amazon Bedrock embeddings + OpenSearch implementation
  non_genai_search.py   Keyword-only search implementation
  retrieval.py          Shared retrieval contract and result type
  web.py                HTTP adapter
public/                 Browser GUI
data/policies.json      Local demo corpus
tests/                  Grounding, authorization, and mode-selection tests
```

## AIP-C01 alignment and AWS references

- Task 1.1: compare managed, custom, and non-GenAI architecture options and their trade-offs.
- Task 1.2: configure Bedrock models and swap implementations without changing the application contract.
- Tasks 1.3–1.5: manage source validation, metadata, embeddings, vector storage, filtering, chunking, and retrieval.
- Task 1.6: use the cited retrieval result as the only allowed evidence for an optional prompt/model response.

- [Amazon Bedrock Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)
- [Retrieve data from a knowledge base](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-retrieve.html)
- [Knowledge-base metadata filtering](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-metadata.html)
- [Amazon OpenSearch Service vector search](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/vector-search.html)
- [Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)

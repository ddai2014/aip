# Week 1 - Grounded Retrieval and Citations

**Study time:** 5 days, about 3 hours per day.  
**AIP-C01 focus:** Domain 1 - Foundation Model Integration, Data Management, and Compliance.  

## Daily schedule

| Day | Study work | Project functions added |
| --- | --- | --- |
| 1 | Read Domain 1 in the [AIP-C01 exam guide](https://docs.aws.amazon.com/pdfs/aws-certification/latest/ai-professional-01/ai-professional-01.pdf). Study GenAI solution design, FM selection, data processing, vector stores, retrieval, and prompt governance. Review the Week 0 HTTP contract, GUI, and policy JSON. | Keep `Application`, `PolicyHttpHandler`, `WebServer`, the `public/` GUI, and `data/policies.json`. |
| 2 | Study RAG components: documents, chunks, metadata, query terms, top-k results, relevance ranking, citations, and no-answer behavior. Read the [Amazon Bedrock Knowledge Bases overview](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html). | Add `PolicyStore`, the `Match` data class, `PolicyStore.from_file()`, and `PolicyStore.search()`. |
| 3 | Study grounded answers, source attribution, retrieval precision, and the difference between RAG and fine-tuning. Use [knowledge base retrieval inspection](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-retrieve.html) to understand how to inspect returned passages. | Add `RetrievalApplication`, `chat()`, `catalog()`, extractive answer construction, citation objects, and no-answer escalation. |
| 4 | Study chunking, embeddings, vector stores, hybrid search, reranking, metadata design, and corpus refresh. Read [knowledge base metadata filtering](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-metadata.html). | Keep local lexical search as the capstone implementation; map it to S3 ingestion, chunking, embeddings, Knowledge Bases or OpenSearch, and metadata filtering for production. |
| 5 | Study prompt/context separation and citation ownership. Review the GUI response and the retrieval test. | Add `tests/test_rag.py`; keep the cited-answer and policy-catalog GUI interface active. |

## Functions introduced this week

- `policy_assistant/policy_store.py`: `Match` and `PolicyStore`
- `policy_assistant/application.py`: `RetrievalApplication`
- `app.py`: Week 1 composition root
- `tests/test_rag.py`: grounded citation test

## Requirements

- Python 3.11 or later
- No package manager, lockfile, virtual environment, or third-party package for local mode

## Start the project

```bash
pip install dotenv
pip install boto3
python -m unittest discover -s tests -v
python app.py
```

Open `http://127.0.0.1:8000` to work with the application with the GUI.

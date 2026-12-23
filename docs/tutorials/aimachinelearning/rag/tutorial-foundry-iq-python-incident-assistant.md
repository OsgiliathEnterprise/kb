---
title: Build a Python Incident Assistant with Foundry IQ and Azure AI Search
diataxis: Tutorial
domain: ai-machine-learning
topic: rag
source: DZone AI/ML
source_url: https://dzone.com/articles/build-ai-assistant-foundry-iq
date: 2026-12-22
keywords:
- knowledge-base
- rag
- ai-machine-learning
- tutorials
---
# Build a Python Incident Assistant with Foundry IQ and Azure AI Search

This tutorial builds a small incident assistant that retrieves service documentation, runbooks, and past incidents through **Foundry IQ (Azure AI Search)**. The agent can suggest checks and cite evidence, but a human still decides whether to roll back a release.

Connecting documents does not retrain the model: content is retrieved at question time, and updating the searchable content changes what the assistant can retrieve. The same knowledge base can be shared by multiple agents, and applications can also query it directly through REST or a supported SDK without routing through a Foundry agent.

![Foundry IQ incident-assistant retrieval flow](foundry-iq-incident-assistant.svg)

## Learning goals

By the end of the exercise, you will have:

- Three small Azure AI Search indexes: service docs, runbooks, and incidents.
- Knowledge sources that expose selected fields from each index.
- One knowledge base combining those sources.
- A Python client that asks a Foundry agent to call `knowledge_base_retrieve` through MCP.

## 1. Prepare Azure resources and identities

You need Python 3.11+, Azure CLI, a current Foundry project whose endpoint contains `/api/projects/`, an agent-model deployment that supports remote MCP tools, and an Azure AI Search service in a region supporting agentic retrieval and semantic ranking.

Use separate identities for setup and runtime:

| Identity | Suggested role |
|---|---|
| Developer account | Search Service Contributor for index/knowledge-object setup; Search Index Data Contributor for document upload |
| Foundry project managed identity | Search Index Data Reader for runtime retrieval |

A developer's permissions do not automatically grant the hosted agent permission to read Search. Assign roles to the managed identity and allow propagation time.

## 2. Create the Python project

```bash
mkdir foundry-iq-demo
cd foundry-iq-demo
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
```

The article pins these packages:

```text
azure-ai-projects==2.6.1
azure-search-documents==12.1.0b2
azure-identity==1.25.3
requests==2.34.2
python-dotenv==1.2.3
openai==3.14.1
```

Install them with `.venv/bin/python -m pip install -r requirements.txt`, then authenticate:

```bash
az login
az account set --subscription "YOUR-SUBSCRIPTION-ID"
```

Create `.env` with placeholders, not secrets:

```dotenv
FOUNDRY_PROJECT_ENDPOINT=https://YOUR-RESOURCE.services.ai.azure.com/api/projects/YOUR-PROJECT
FOUNDRY_PROJECT_RESOURCE_ID=/subscriptions/YOUR-SUBSCRIPTION/resourceGroups/YOUR-GROUP/providers/Microsoft.CognitiveServices/accounts/YOUR-RESOURCE/projects/YOUR-PROJECT
FOUNDRY_MODEL_DEPLOYMENT=YOUR-MCP-CAPABLE-MODEL-DEPLOYMENT
SEARCH_ENDPOINT=https://YOUR-SEARCH.search.windows.net
```

**Version caution:** the article uses preview SDK packages and sets `SEARCH_API = "2026-08-01-preview"`. Microsoft's current documentation distinguishes generally available REST API `2026-10-01` from preview REST API `2026-11-01-preview`; preview SDK examples retain their documented `2026-08-01-preview` contract. Do not mix the article's preview package pins with a newer REST preview without checking the package changelog.

## 3. Index and validate the documents

Create each index with `id`, `title`, and `content` fields plus a semantic configuration. After uploading a batch, inspect **each document result**; a successful batch response can still contain individual failures. The article's implementation checks `r.succeeded` and `r.error_message`, then waits until the expected document count is visible.

Create a knowledge source for each index with `SearchIndexKnowledgeSource` and `SearchIndexKnowledgeSourceParameters`. Set `source_data_fields` to the fields that should be returned as evidence, such as `id`, `title`, and `content`.

## 4. Create the knowledge base

Combine the sources in one `KnowledgeBase` and select extractive output:

```python
knowledge_base = KnowledgeBase(
    name=knowledge_base_name,
    knowledge_sources=[KnowledgeSourceReference(name=name) for name in source_names],
    output_mode=KnowledgeRetrievalOutputMode.EXTRACTIVE_DATA,
    retrieval_reasoning_effort=KnowledgeRetrievalMinimalReasoningEffort(),
)
```

`EXTRACTIVE_DATA` returns retrieved material for the agent to compose an answer. `KnowledgeRetrievalMinimalReasoningEffort()` performs direct retrieval without a separate query-planning model. The article also documents `low`, `medium`, and `auto` retrieval modes; those require a supported retrieval model and appropriate access, unlike minimal direct retrieval.

## 5. Call the knowledge base from the agent

The Python client sends the incident question to the Foundry agent. The agent calls the knowledge base's `knowledge_base_retrieve` tool through MCP; the knowledge base searches the configured sources and returns passages with provenance. Track created indexes, sources, and the knowledge base in a cleanup list so the example can remove them when the session ends.

## Security and migration checks

Microsoft's migration guide separates GA from preview capabilities by REST API version. Agentic retrieval can enforce permissions at query time and synchronize ACLs for supported sources. A private agent-to-Foundry connection does **not** automatically isolate Search, embedding, query-planning, remote knowledge-source, or storage connections; managed identity and RBAC are not network isolation.

## References

- [Original DZone tutorial, Part 1](https://dzone.com/articles/build-ai-assistant-foundry-iq)
- [Microsoft Foundry IQ overview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq)
- [Microsoft guidance for search-index knowledge sources](https://learn.microsoft.com/en-us/azure/search/agentic-knowledge-source-how-to-search-index)
- [Microsoft: migrate agentic retrieval code](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-migrate)
- [Microsoft: network security for agentic retrieval](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-network-security)
- [Microsoft: query a knowledge base directly](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-retrieve)

---
title: 'Layout-Aware Chunking for Enterprise RAG: Tables as Evidence, Summaries as
  Search'
diataxis: Tutorial
domain: ai-machine-learning
topic: rag
source: DZone AI/ML
source_url: https://dzone.com/articles/rag-pdf-table-retrieval
date: 2026-12-08
keywords:
- knowledge-base
- rag
- ai-machine-learning
- tutorials
---
# Layout-Aware Chunking for Enterprise RAG: Tables as Evidence, Summaries as Search

A pricing table can contain every number needed for an answer and still fail a retrieval pipeline. The failure is usually **relational**: which price belongs to which item, whether a value is a unit price or a line total, which currency applies. When an answer must contain auditable costs (RFPs, vendor contracts, financial reports), finding a nearby paragraph is insufficient — you need the relevant **rows, their headers, and a reference back to the source**.

This tutorial builds a pipeline that preserves detected document structure, retrieves evidence via table *summaries*, and validates the answer against the *original extracted rows* with exact arithmetic.

## Step 0: Reproduce the Failure Mode

A table like:

| Item | Quantity | Unit price (USD) | Line total (USD) |
|---|---|---|---|
| Desk | 10 | 120.00 | 1,200.00 |
| Chair | 20 | 45.00 | 900.00 |

can be flattened by column-oriented text extraction into `Desk Chair / 10 20 / 120.00 45.00 / 1,200.00 900.00`. A later chunk might contain only `1,200.00 900.00` — headers and row associations are gone, so the values are ambiguous. A structured representation (`<table>` HTML via `element.metadata.text_as_html`) retains them, making `10 × 120.00 + 20 × 45.00 = USD 2,100.00` explicit and checkable.

Key insight about standard splitters: LangChain's `RecursiveCharacterTextSplitter` tries progressively smaller separators (paragraph → line → space) — it is not a naive fixed-character cutter — but **textual separators cannot encode PDF column geometry or reconstruct lost cell relationships**. Likewise `PyPDFLoader(mode="page")` gives page provenance, not table reconstruction. Keep recursive splitting for prose; give tables a separate path.

## Step 1: Partition Before Chunking Text

Install (record resolved versions for reproduction; PDF processing may also need Poppler/Tesseract per your OS):

```bash
python -m pip install "unstructured[pdf]" langchain-core langchain-openai langchain-chroma tiktoken pydantic beautifulsoup4
```

Critical detail: automatic chunking can split a large `Table` element into `TableChunk` elements, so a loop handling only `Table` silently misses data after chunking. **Capture tables before any chunking**, and flush each prose run at a table boundary so text from opposite sides of a table is never joined:

```python
elements = partition_pdf(
    filename=str(PDF),
    strategy="hi_res",
    infer_table_structure=True,
    # No automatic chunking here.
)

for position, element in enumerate(elements):
    if isinstance(element, Table):
        nearby_text = "\n".join(e.text for e in run[-2:])[-1200:]
        flush_text()                      # prose chunks via chunk_by_title
        table_id = f"{doc_id}:table:{position}"   # doc_id = sha256 of file bytes
        records[table_id] = {
            "table_id": table_id, "doc_id": doc_id, "source": PDF.name,
            "page": element.metadata.page_number or -1,
            "html": element.metadata.text_as_html or "",
            "text": element.text, "nearby_text": nearby_text,
        }
    else:
        run.append(element)
```

Prose goes through `chunk_by_title(run, max_characters=4000, new_after_n_chars=3800, combine_text_under_n_chars=0, multipage_sections=False)` into LangChain `Document`s with `{type, source, doc_id, page}` metadata.

Reproducibility caveat: the table ID combines a content hash with element position, so a parser upgrade can change positions — version the parser, its configuration, and the index together in production.

## Step 2: Index Summaries, Keep Originals as Evidence

Separate **search descriptions** from **original evidence**:

- An LLM (`ChatOpenAI(model="gpt-4o-mini", temperature=0)`) summarizes each table from `nearby_text + html` — purpose, item names, headers, currency, in the terms users actually search for.
- Only the **summaries** are embedded (`text-embedding-3-small`) into Chroma.
- The original `text_as_html` is stored out-of-band (JSON store keyed by `table_id`) and recovered after retrieval as the evidence the model must reason over.

Because a summary may omit the exact identifier a user searches for, treat summary search as a hypothesis to evaluate against raw table text and hybrid retrieval. Changing the indexing language never requires replacing the underlying table records.

## Step 3: Compute Against a Validated Schema

Parse the recovered HTML rows with `BeautifulSoup` into a Pydantic model and do the arithmetic with `Decimal`, not float:

```json
{
  "page": 1,
  "table_id": "<document SHA-256>:table:<element position>",
  "currency": "USD",
  "line_count": 2,
  "total_estimated_cost": "2100.00"
}
```

`Decimal` + schema validation catches malformed amounts and inconsistent line totals. It **cannot** detect a missing row or an OCR error that leaves rows internally consistent — sample extracted tables against source pages before trusting values.

## Step 4: Evaluate the Idea on Real Documents

The author benchmarked summary-search-with-source-recovery vs. plain-text chunking on **25 PDFs from 16 battery manufacturers, 150 questions** (8 PDFs/48 questions for development; held-out test: 17 PDFs from 12 manufacturers, 102 questions, 68 numeric). Same answering model, same evidence budget, keyword search for both arms:

| Held-out result | plain-text chunks | summary search + source recovery |
|---|---|---|
| Correct under strict check | 45/68 | **52/68** |
| Correct among questions that received a number | 47/64 | **51/62** |
| Questions that received a number | 64/68 | 62/68 |
| Precision among returned answers | 73.43% | **82.25%** |

Summary search produced 7 more strictly correct answers while returning two fewer numbers — the strict score difference came from how answers *labeled* values (unit, rating label, electrical boundary), not from the arithmetic itself.

## Design Takeaways

1. Identify tables **before** text chunking; give them a retrieval path separate from prose.
2. Summaries are a search aid; original extracted rows are the evidence. Never let the LLM reason from the summary alone.
3. Every result carries `page` + `table_id` back to the source — auditable answers are a retrieval requirement, not a reporting nicety.
4. This is RAG with a model-assisted evidence-selection step; an agent can call it as a tool, but there is no autonomous loop.

## References

- **DZone — Layout-Aware Chunking for Enterprise RAG (source article with full listings)**: [https://dzone.com/articles/rag-pdf-table-retrieval](https://dzone.com/articles/rag-pdf-table-retrieval)
- **Unstructured partitioning docs**: [https://docs.unstructured.io/open-source/core-functionality/partitioning](https://docs.unstructured.io/open-source/core-functionality/partitioning)
- **Unstructured chunking docs (Table → TableChunk pitfall)**: [https://docs.unstructured.io/api-reference/partition/chunking](https://docs.unstructured.io/api-reference/partition/chunking)
- **LangChain RecursiveCharacterTextSplitter docs**: [https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter)
- Related notes: [[howto-hybrid-search-bm25-rrf]], [[explanation-cited-but-unused-attribution-gaps-rag]]

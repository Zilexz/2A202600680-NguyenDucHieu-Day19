import json
import re
import sys
import time
from pathlib import Path

import matplotlib
import networkx as nx

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_SUMMARY = Path("user_dataset_summary.json")
DATA_DIR = Path("user_dataset/dataset")
GRAPH_IMAGE = Path("Day19_GraphRAG_Dataset_Graph.png")
EVALUATION_JSON = Path("Day19_GraphRAG_Dataset_Evaluation.json")
BENCHMARK_REPORT = Path("Day19_GraphRAG_Dataset_BenchmarkReport.md")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are",
    "will", "have", "has", "was", "were", "been", "their", "about",
    "company", "companies", "vehicle", "vehicles", "electric", "ev",
    "us", "us", "cars", "market", "report", "reports", "results",
    "quarter", "year", "data", "news", "news", "more", "information",
}


def configure_output() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def normalize(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9 ]+", " ", text.lower()).strip()


def estimate_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))


def extract_keywords(text: str, min_len: int = 4):
    tokens = [tok for tok in normalize(text).split() if len(tok) >= min_len and tok not in STOPWORDS]
    return set(tokens)


def parse_dataset_summary():
    if DATA_SUMMARY.exists():
        return json.loads(DATA_SUMMARY.read_text(encoding="utf-8"))

    docs = []
    for txt_path in sorted(DATA_DIR.glob("*.txt")):
        text = txt_path.read_text(encoding="utf-8")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        doc = {"filename": txt_path.name, "query": "", "title": "", "link": "", "snippet": "", "full_content": ""}
        section = None
        content_lines = []
        for line in lines:
            if line.startswith("Query:"):
                doc["query"] = line[len("Query:"):].strip()
                section = None
            elif line.startswith("Title:"):
                doc["title"] = line[len("Title:"):].strip()
                section = None
            elif line.startswith("Link:"):
                doc["link"] = line[len("Link:"):].strip()
                section = None
            elif line.startswith("Snippet:"):
                doc["snippet"] = line[len("Snippet:"):].strip()
                section = None
            elif line.startswith("Full Content:"):
                section = "content"
            elif section == "content":
                content_lines.append(line)
        doc["full_content"] = "\n".join(content_lines).strip()
        docs.append(doc)
    DATA_SUMMARY.write_text(json.dumps(docs, ensure_ascii=False, indent=2), encoding="utf-8")
    return docs


def build_graph(docs):
    g = nx.Graph()
    for i, doc in enumerate(docs, start=1):
        doc_id = f"DOC{i}"
        g.add_node(doc_id, type="doc", title=doc["title"], link=doc["link"], snippet=doc["snippet"], query=doc["query"])

        query_text = doc["query"] or "unknown topic"
        query_id = f"QUERY::{normalize(query_text)}"
        if not g.has_node(query_id):
            g.add_node(query_id, type="query", label=query_text)
        g.add_edge(doc_id, query_id, relation="HAS_QUERY")

        keywords = set()
        keywords |= extract_keywords(doc["query"])
        keywords |= extract_keywords(doc["title"])
        keywords |= extract_keywords(doc["snippet"])
        if len(doc["full_content"]) > 0:
            keywords |= set(sorted(extract_keywords(doc["full_content"]))[:20])

        for keyword in sorted(keywords):
            kw_id = f"KW::{keyword}"
            if not g.has_node(kw_id):
                g.add_node(kw_id, type="keyword", label=keyword)
            g.add_edge(doc_id, kw_id, relation="HAS_KEYWORD")
    return g


def plot_graph(g):
    plt.figure(figsize=(16, 12))
    pos = nx.spring_layout(g, seed=42, k=0.7)
    labels = {n: data.get("label", n) for n, data in g.nodes(data=True) if data.get("type") in {"query", "keyword"}}
    nx.draw_networkx_nodes(g, pos, node_size=200, node_color="#87ceeb")
    nx.draw_networkx_edges(g, pos, alpha=0.25)
    nx.draw_networkx_labels(g, pos, labels=labels, font_size=7)
    plt.title("GraphRAG Dataset Graph")
    plt.axis("off")
    plt.savefig(GRAPH_IMAGE, bbox_inches="tight")
    plt.close()


def _score_match(text: str, question: str) -> int:
    q_tokens = set(normalize(question).split())
    text_tokens = set(normalize(text).split())
    return len(q_tokens & text_tokens)


def find_candidate_node(question: str, g: nx.Graph):
    best = (0, None)
    q_keywords = extract_keywords(question, min_len=3)
    for node, data in g.nodes(data=True):
        if data.get("type") == "doc":
            title = data.get("title", "")
            query = data.get("query", "")
            snippet = data.get("snippet", "")
            score = 0
            for token in q_keywords:
                if token in normalize(title):
                    score += 4
                if token in normalize(query):
                    score += 3
                if token in normalize(snippet):
                    score += 2
        else:
            label = data.get("label", node)
            score = 6 if normalize(label) in q_keywords else _score_match(label, question)
        if score > best[0]:
            best = (score, node)
    return best[1] if best[0] > 0 else None


def graph_answer(question: str, g: nx.Graph):
    node = find_candidate_node(question, g)
    if node is None:
        return "Không tìm được thực thể phù hợp trong đồ thị dữ liệu." 

    data = g.nodes[node]
    if data.get("type") == "doc":
        title = data.get("title")
        link = data.get("link")
        snippet = data.get("snippet")
        query = data.get("query")
        return f"Tài liệu: {title}\nLink: {link}\nQuery: {query}\nSnippet: {snippet}"

    connected_docs = [nbr for nbr in g.neighbors(node) if g.nodes[nbr].get("type") == "doc"]
    if not connected_docs:
        return f"Không tìm được tài liệu liên quan đến '{data.get('label', node)}'."

    answers = []
    for doc_id in connected_docs[:5]:
        doc = g.nodes[doc_id]
        answers.append(f"- {doc.get('title')} ({doc.get('link')})")
    label = data.get("label", node)
    return f"Các tài liệu liên quan đến '{label}':\n" + "\n".join(answers)


def flat_rag_answer(question: str, docs):
    question_tokens = set(normalize(question).split())
    scores = []
    for doc in docs:
        text = " ".join([doc.get("title", ""), doc.get("query", ""), doc.get("snippet", ""), doc.get("full_content", "")])
        score = len(question_tokens & set(normalize(text).split()))
        scores.append((score, doc))
    top = sorted(scores, key=lambda x: x[0], reverse=True)[:5]
    top = [doc for score, doc in top if score > 0]
    if not top:
        return "Không tìm được thông tin phù hợp trong Flat RAG."
    return "Flat RAG trả lời dựa trên các tài liệu:\n" + "\n".join([f"- {doc.get('title')} ({doc.get('link')})" for doc in top])


BENCHMARK_QUESTIONS = [
    "US electric vehicle sector sentiment analysis",
    "Financial performance of US electric vehicle companies",
    "Investor sentiment towards electric vehicle sector in the US",
    "EV sales growth and market share",
    "Electric vehicle policy and regulations in the US",
    "Tesla sales performance in the electric vehicle market",
    "Lucid Motors financial results and market outlook",
    "Rivian quarterly financial performance",
    "Polestar electric vehicle financial results",
    "VinFast financial results electric vehicle market",
    "Zeekr electric vehicle IPO and financial results",
    "US dealer sentiment electric vehicle market",
    "Global EV Outlook 2024 market trends",
    "Electric vehicle adoption across US cities",
    "EV charging infrastructure and market growth",
    "Battery electric vehicle competition in the US",
    "China EV companies entering offshore markets",
    "Mercedes-Benz electric vehicle annual results",
    "NVIDIA automotive financial results electric vehicles",
    "US-China tensions electric vehicle sector",
]


def evaluate(g, docs):
    results = []
    for question in BENCHMARK_QUESTIONS:
        flat_start = time.perf_counter()
        flat_resp = flat_rag_answer(question, docs)
        flat_elapsed_ms = (time.perf_counter() - flat_start) * 1000

        graph_start = time.perf_counter()
        graph_resp = graph_answer(question, g)
        graph_elapsed_ms = (time.perf_counter() - graph_start) * 1000

        results.append({
            "question": question,
            "flat_rag": flat_resp,
            "graph_rag": graph_resp,
            "flat_time_ms": round(flat_elapsed_ms, 3),
            "graph_time_ms": round(graph_elapsed_ms, 3),
            "flat_estimated_tokens": estimate_tokens(question + "\n" + flat_resp),
            "graph_estimated_tokens": estimate_tokens(question + "\n" + graph_resp),
        })
    return results


def save_benchmark_report(results, output_path: Path):
    flat_time = sum(item["flat_time_ms"] for item in results)
    graph_time = sum(item["graph_time_ms"] for item in results)
    flat_tokens = sum(item["flat_estimated_tokens"] for item in results)
    graph_tokens = sum(item["graph_estimated_tokens"] for item in results)

    lines = [
        "# Day 19 Dataset GraphRAG Benchmark Report",
        "",
        "## Summary",
        f"- Benchmark questions: {len(results)}",
        f"- Flat RAG total retrieval time: {flat_time:.3f} ms",
        f"- GraphRAG total retrieval time: {graph_time:.3f} ms",
        f"- Flat RAG estimated tokens: {flat_tokens}",
        f"- GraphRAG estimated tokens: {graph_tokens}",
        "",
        "Token usage is estimated from prompt/answer text length because this offline implementation does not call an external LLM API.",
        "",
        "## Benchmark Table",
        "| # | Question | Flat ms | Graph ms | GraphRAG Top Evidence |",
        "|---|---|---:|---:|---|",
    ]
    for index, item in enumerate(results, start=1):
        first_line = item["graph_rag"].splitlines()[0].replace("|", "\\|")
        lines.append(
            f"| {index} | {item['question']} | {item['flat_time_ms']:.3f} | "
            f"{item['graph_time_ms']:.3f} | {first_line} |"
        )

    lines.extend([
        "",
        "## Notes",
        "- The dataset graph links documents to query nodes and keyword nodes extracted from title, snippet, query, and content.",
        "- Flat RAG ranks documents by token overlap across the raw text fields.",
        "- GraphRAG retrieves through graph nodes, which makes related document clusters easier to inspect.",
    ])
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    configure_output()
    docs = parse_dataset_summary()
    print(f"Loaded {len(docs)} documents from dataset summary.")
    graph = build_graph(docs)
    print(f"Built graph with {graph.number_of_nodes()} nodes and {graph.number_of_edges()} edges.")
    plot_graph(graph)
    print(f"Saved graph image to {GRAPH_IMAGE}")
    results = evaluate(graph, docs)
    EVALUATION_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved evaluation to {EVALUATION_JSON}")
    save_benchmark_report(results, BENCHMARK_REPORT)
    print(f"Saved benchmark report to {BENCHMARK_REPORT}")
    for item in results:
        print("\nQuestion:", item["question"])
        print(item["flat_rag"])
        print(item["graph_rag"])


if __name__ == "__main__":
    main()

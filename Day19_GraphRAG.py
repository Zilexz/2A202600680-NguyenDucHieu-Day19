import json
import re
import sys
import time
from pathlib import Path

import matplotlib
import networkx as nx

matplotlib.use("Agg")
import matplotlib.pyplot as plt


BENCHMARK_REPORT = Path("Day19_GraphRAG_BenchmarkReport.md")


CORPUS = [
    "OpenAI được thành lập bởi Sam Altman và Elon Musk vào năm 2015.",
    "Google được thành lập bởi Larry Page và Sergey Brin vào năm 1998.",
    "Microsoft được thành lập bởi Bill Gates và Paul Allen vào năm 1975.",
    "Apple được thành lập bởi Steve Jobs, Steve Wozniak và Ronald Wayne vào năm 1976.",
    "Tesla được thành lập bởi Elon Musk và JB Straubel vào năm 2003.",
    "Amazon được thành lập bởi Jeff Bezos vào năm 1994.",
    "Facebook được thành lập bởi Mark Zuckerberg, Eduardo Saverin, Andrew McCollum, Dustin Moskovitz và Chris Hughes vào năm 2004.",
    "OpenAI có trụ sở tại San Francisco.",
    "Google có trụ sở tại Mountain View.",
    "Microsoft có trụ sở tại Redmond.",
    "Apple có trụ sở tại Cupertino.",
    "Tesla có trụ sở tại Palo Alto.",
    "Amazon có trụ sở tại Seattle.",
    "Facebook có trụ sở tại Menlo Park.",
    "OpenAI phát triển mô hình GPT và DALL-E.",
    "Google phát triển dịch vụ tìm kiếm Search và hệ điều hành Android.",
    "Microsoft phát triển hệ điều hành Windows và bộ Office.",
    "Apple phát triển iPhone và MacBook.",
    "Tesla sản xuất xe điện và pin năng lượng.",
    "Amazon cung cấp dịch vụ AWS và thương mại điện tử.",
]


def configure_output() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def normalize(text: str) -> str:
    return re.sub(r"[^\w\s]", "", text.lower()).strip()


def clean_value(text: str) -> str:
    return text.strip().rstrip(".").strip()


def estimate_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))


def extract_triples_from_sentence(sentence: str):
    sentence = sentence.strip()
    triples = []

    # Pattern: X được thành lập bởi A và B vào năm YEAR.
    m = re.match(r"(.+) được thành lập bởi (.+?) vào năm (\d{4})\.?", sentence)
    if m:
        company = clean_value(m.group(1))
        founders = clean_value(m.group(2))
        year = m.group(3)
        people = [clean_value(name) for name in re.split(r",\s*|\s+và\s+|\s*&\s*", founders) if name.strip()]
        for person in people:
            triples.append((company, "FOUNDED_BY", person))
        triples.append((company, "FOUNDED_IN", year))
        return triples

    # Pattern: X được thành lập bởi A.
    m = re.match(r"(.+) được thành lập bởi (.+)\.?", sentence)
    if m:
        company = clean_value(m.group(1))
        person = clean_value(m.group(2))
        triples.append((company, "FOUNDED_BY", person))
        return triples

    # Pattern: X có trụ sở tại LOCATION.
    m = re.match(r"(.+) có trụ sở tại (.+)\.?", sentence)
    if m:
        company = clean_value(m.group(1))
        location = clean_value(m.group(2))
        triples.append((company, "HEADQUARTERS", location))
        return triples

    # Pattern: X phát triển ...
    m = re.match(r"(.+) phát triển (.+)\.?", sentence)
    if m:
        company = clean_value(m.group(1))
        product = clean_value(m.group(2))
        triples.append((company, "DEVELOPS", product))
        return triples

    # Pattern: X sản xuất ...
    m = re.match(r"(.+) sản xuất (.+)\.?", sentence)
    if m:
        company = clean_value(m.group(1))
        product = clean_value(m.group(2))
        triples.append((company, "PRODUCES", product))
        return triples

    # Pattern: X cung cấp ...
    m = re.match(r"(.+) cung cấp (.+)\.?", sentence)
    if m:
        company = clean_value(m.group(1))
        service = clean_value(m.group(2))
        triples.append((company, "PROVIDES", service))
        return triples

    return []


def build_graph(corpus):
    g = nx.DiGraph()
    for sentence in corpus:
        triples = extract_triples_from_sentence(sentence)
        for subj, rel, obj in triples:
            if not g.has_node(subj):
                g.add_node(subj, type="entity")
            if not g.has_node(obj):
                g.add_node(obj, type="entity")
            g.add_edge(subj, obj, relation=rel, source=sentence)
    return g


def plot_graph(g, output_path: Path):
    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(g, seed=42)
    edge_labels = nx.get_edge_attributes(g, "relation")
    nx.draw(g, pos, with_labels=True, node_size=1800, node_color="#97c2fc", font_size=9)
    nx.draw_networkx_edge_labels(g, pos, edge_labels=edge_labels, font_color="red", font_size=8)
    plt.title("Knowledge Graph from Tech Company Corpus")
    plt.savefig(output_path, bbox_inches="tight")
    plt.close()


def _match_text_to_node(question: str, nodes):
    normalized_question = normalize(question)
    best_score = 0
    best_entity = None
    for entity in nodes:
        score = 0
        entity_norm = normalize(entity)
        if entity_norm in normalized_question or normalized_question in entity_norm:
            score += 10
        for token in entity_norm.split():
            if token in normalized_question:
                score += 1
        if score > best_score:
            best_score = score
            best_entity = entity
    return best_entity if best_score > 0 else None


def find_candidate_entity(question: str, g: nx.DiGraph):
    return _match_text_to_node(question, g.nodes)


def get_graph_facts(entity: str, g: nx.DiGraph, max_hops: int = 2):
    if entity not in g:
        return []
    visited = {entity}
    frontier = {entity}
    facts = []
    for hop in range(max_hops):
        next_frontier = set()
        for node in frontier:
            for _, neighbor, data in g.out_edges(node, data=True):
                facts.append((node, data["relation"], neighbor))
                if neighbor not in visited:
                    visited.add(neighbor)
                    next_frontier.add(neighbor)
        frontier = next_frontier
    return facts


def get_reverse_graph_facts(entity: str, g: nx.DiGraph):
    if entity not in g:
        return []
    facts = []
    for subj, _, data in g.in_edges(entity, data=True):
        facts.append((subj, data["relation"], entity))
    return facts


def fact_to_text(fact: tuple[str, str, str]) -> str:
    subj, rel, obj = fact
    return f"{subj} {rel} {obj}"


def detect_requested_relations(question: str) -> set[str]:
    q = normalize(question)
    relations = set()
    if any(token in q for token in ["sáng lập", "thành lập bởi", "founder", "founded by"]):
        relations.add("FOUNDED_BY")
    if "năm" in q or "founded in" in q or "thành lập vào" in q:
        relations.add("FOUNDED_IN")
    if "trụ sở" in q or "headquarters" in q or "ở đâu" in q:
        relations.add("HEADQUARTERS")
    if "phát triển" in q or "develop" in q or "android" in q or "windows" in q:
        relations.add("DEVELOPS")
    if "sản xuất" in q or "produce" in q or "sản phẩm" in q:
        relations.add("PRODUCES")
    if "cung cấp" in q or "provide" in q or "aws" in q:
        relations.add("PROVIDES")
    return relations


def filter_facts_for_question(question: str, facts: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    requested = detect_requested_relations(question)
    if not requested:
        return facts
    filtered = [fact for fact in facts if fact[1] in requested]
    return filtered or facts


def format_graph_answer(entity: str, facts: list[tuple[str, str, str]], reverse: bool = False) -> str:
    if not facts:
        return ""
    if reverse:
        lines = [f"- {fact_to_text(fact)}" for fact in facts]
        return f"Thông tin tìm được cho '{entity}' từ đồ thị:\n" + "\n".join(lines)

    if len(facts) == 1:
        return f"{entity} có thông tin: {fact_to_text(facts[0])}"
    return f"Thông tin liên quan đến '{entity}' từ đồ thị:\n" + "\n".join(f"- {fact_to_text(fact)}" for fact in facts)


def graph_answer(question: str, g: nx.DiGraph):
    entity = find_candidate_entity(question, g)
    if entity is None:
        return "Không tìm được thực thể chính để truy vấn trong đồ thị."

    facts = filter_facts_for_question(question, get_graph_facts(entity, g, max_hops=2))
    if facts:
        return format_graph_answer(entity, facts, reverse=False)

    reverse_facts = filter_facts_for_question(question, get_reverse_graph_facts(entity, g))
    if reverse_facts:
        return format_graph_answer(entity, reverse_facts, reverse=True)

    return f"Không tìm được thông tin liên quan đến '{entity}' trong đồ thị."


def flat_rag_answer(question: str, corpus):
    question_tokens = set(normalize(question).split())
    scored_sentences = []
    for sentence in corpus:
        sentence_tokens = set(normalize(sentence).split())
        score = len(question_tokens & sentence_tokens)
        scored_sentences.append((score, sentence))
    scored_sentences.sort(reverse=True, key=lambda x: x[0])
    top_sentences = [sent for score, sent in scored_sentences if score > 0][:3]
    if not top_sentences:
        return "Không tìm được thông tin phù hợp trong Flat RAG."
    return "Flat RAG trả lời dựa trên câu sau:\n" + "\n".join(f"- {s}" for s in top_sentences)


BENCHMARK_QUESTIONS = [
    {"question": "Ai là người sáng lập OpenAI?", "expected": ["Sam Altman", "Elon Musk"]},
    {"question": "OpenAI được thành lập vào năm nào?", "expected": ["2015"]},
    {"question": "Công ty nào có trụ sở tại Seattle?", "expected": ["Amazon"]},
    {"question": "Tesla sản xuất sản phẩm gì?", "expected": ["xe điện", "pin năng lượng"]},
    {"question": "Công ty nào phát triển Android?", "expected": ["Google"]},
    {"question": "Google có trụ sở ở đâu?", "expected": ["Mountain View"]},
    {"question": "Microsoft được thành lập bởi ai?", "expected": ["Bill Gates", "Paul Allen"]},
    {"question": "Apple được thành lập vào năm nào?", "expected": ["1976"]},
    {"question": "Amazon được thành lập bởi ai?", "expected": ["Jeff Bezos"]},
    {"question": "Facebook có những người sáng lập nào?", "expected": ["Mark Zuckerberg", "Eduardo Saverin"]},
    {"question": "Công ty nào có trụ sở tại Cupertino?", "expected": ["Apple"]},
    {"question": "Công ty nào phát triển Windows?", "expected": ["Microsoft"]},
    {"question": "Công ty nào cung cấp AWS?", "expected": ["Amazon"]},
    {"question": "Tesla được thành lập vào năm nào?", "expected": ["2003"]},
    {"question": "Công ty nào có trụ sở tại Menlo Park?", "expected": ["Facebook"]},
    {"question": "Apple phát triển sản phẩm gì?", "expected": ["iPhone", "MacBook"]},
    {"question": "Google được thành lập vào năm nào?", "expected": ["1998"]},
    {"question": "Công ty nào được thành lập bởi Elon Musk?", "expected": ["OpenAI", "Tesla"]},
    {"question": "Công ty nào được thành lập bởi Steve Jobs?", "expected": ["Apple"]},
    {"question": "Công ty nào có trụ sở tại Redmond?", "expected": ["Microsoft"]},
]


def contains_expected(answer: str, expected: list[str]) -> bool:
    answer_norm = normalize(answer)
    return all(normalize(item) in answer_norm for item in expected)


def evaluate(corpus, g):
    results = []
    for item in BENCHMARK_QUESTIONS:
        question = item["question"]
        expected = item["expected"]

        graph_start = time.perf_counter()
        graph_resp = graph_answer(question, g)
        graph_elapsed_ms = (time.perf_counter() - graph_start) * 1000

        flat_start = time.perf_counter()
        flat_resp = flat_rag_answer(question, corpus)
        flat_elapsed_ms = (time.perf_counter() - flat_start) * 1000

        results.append({
            "question": question,
            "expected": expected,
            "flat_rag": flat_resp,
            "graph_rag": graph_resp,
            "flat_correct": contains_expected(flat_resp, expected),
            "graph_correct": contains_expected(graph_resp, expected),
            "flat_time_ms": round(flat_elapsed_ms, 3),
            "graph_time_ms": round(graph_elapsed_ms, 3),
            "flat_estimated_tokens": estimate_tokens(question + "\n" + flat_resp),
            "graph_estimated_tokens": estimate_tokens(question + "\n" + graph_resp),
        })
    return results


def save_evaluation(results, output_path: Path):
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def save_benchmark_report(results, output_path: Path):
    total = len(results)
    flat_correct = sum(1 for item in results if item["flat_correct"])
    graph_correct = sum(1 for item in results if item["graph_correct"])
    flat_time = sum(item["flat_time_ms"] for item in results)
    graph_time = sum(item["graph_time_ms"] for item in results)
    flat_tokens = sum(item["flat_estimated_tokens"] for item in results)
    graph_tokens = sum(item["graph_estimated_tokens"] for item in results)

    lines = [
        "# Day 19 GraphRAG Benchmark Report",
        "",
        "## Summary",
        f"- Benchmark questions: {total}",
        f"- Flat RAG correct: {flat_correct}/{total}",
        f"- GraphRAG correct: {graph_correct}/{total}",
        f"- Flat RAG total retrieval time: {flat_time:.3f} ms",
        f"- GraphRAG total retrieval time: {graph_time:.3f} ms",
        f"- Flat RAG estimated tokens: {flat_tokens}",
        f"- GraphRAG estimated tokens: {graph_tokens}",
        "",
        "Token usage is estimated from prompt/answer text length because this offline implementation does not call an external LLM API.",
        "",
        "## Benchmark Table",
        "| # | Question | Expected | Flat Correct | Graph Correct | Flat ms | Graph ms |",
        "|---|---|---|---|---|---:|---:|",
    ]
    for index, item in enumerate(results, start=1):
        expected = ", ".join(item["expected"])
        lines.append(
            f"| {index} | {item['question']} | {expected} | "
            f"{item['flat_correct']} | {item['graph_correct']} | "
            f"{item['flat_time_ms']:.3f} | {item['graph_time_ms']:.3f} |"
        )

    lines.extend([
        "",
        "## Notes",
        "- GraphRAG uses extracted triples and graph traversal, so it preserves entity relations better than plain token matching.",
        "- Flat RAG may return the right sentence plus unrelated sentences, which is the main hallucination risk in this lab.",
        "- The implementation uses deterministic rule-based extraction for offline reproducibility.",
    ])
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    configure_output()
    corpus_path = Path("TechCompanyCorpus.json")
    graph_image = Path("Day19_GraphRAG_Graph.png")
    evaluation_path = Path("Day19_GraphRAG_Evaluation.json")

    print("1. Xây dựng corpus và trích xuất triple từ văn bản.")
    graph = build_graph(CORPUS)

    print("2. Lưu corpus mẫu vào file TechCompanyCorpus.json.")
    corpus_path.write_text(json.dumps(CORPUS, ensure_ascii=False, indent=2), encoding="utf-8")

    print("3. Vẽ và lưu đồ thị tri thức.")
    plot_graph(graph, graph_image)
    print(f"- Đồ thị lưu tại: {graph_image}")

    print("4. Thực hiện so sánh Flat RAG và GraphRAG.")
    evaluation_results = evaluate(CORPUS, graph)
    save_evaluation(evaluation_results, evaluation_path)
    print(f"- Kết quả đánh giá lưu tại: {evaluation_path}")
    save_benchmark_report(evaluation_results, BENCHMARK_REPORT)
    print(f"- Báo cáo benchmark lưu tại: {BENCHMARK_REPORT}")

    print("5. In kết quả sample:")
    for result in evaluation_results:
        print("\nCâu hỏi:", result["question"])
        print("Flat RAG:\n", result["flat_rag"])
        print("Graph RAG:\n", result["graph_rag"])

    print("\nHoàn thành pipeline GraphRAG cơ bản.")


if __name__ == "__main__":
    main()

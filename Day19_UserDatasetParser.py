import json
from pathlib import Path

DATA_DIR = Path("user_dataset/dataset")
OUTPUT_JSON = Path("user_dataset_summary.json")


def parse_document(path: Path):
    text = path.read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    data = {"filename": path.name, "query": "", "title": "", "link": "", "snippet": "", "full_content": ""}
    section = None
    content_lines = []
    for line in lines:
        if line.startswith("Query:"):
            data["query"] = line[len("Query:"):].strip()
            section = None
        elif line.startswith("Title:"):
            data["title"] = line[len("Title:"):].strip()
            section = None
        elif line.startswith("Link:"):
            data["link"] = line[len("Link:"):].strip()
            section = None
        elif line.startswith("Snippet:"):
            data["snippet"] = line[len("Snippet:"):].strip()
            section = None
        elif line.startswith("Full Content:"):
            section = "content"
        elif section == "content":
            content_lines.append(line)
    data["full_content"] = "\n".join(content_lines).strip()
    return data


def main():
    docs = sorted(DATA_DIR.glob("*.txt"))
    parsed = []
    for doc in docs:
        parsed.append(parse_document(doc))

    print(f"Parsed {len(parsed)} documents from {DATA_DIR}")
    OUTPUT_JSON.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved summary to {OUTPUT_JSON}")


if __name__ == "__main__":
    main()

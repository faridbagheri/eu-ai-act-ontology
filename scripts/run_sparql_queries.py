from pathlib import Path
from rdflib import Graph

root = Path(__file__).resolve().parents[1]
g = Graph()
g.parse(root / "ontology" / "eu-ai-act-ontology.ttl", format="turtle")

for qfile in sorted((root / "queries").glob("*.rq")):
    print("\n===", qfile.name, "===")
    q = qfile.read_text(encoding="utf-8")
    results = g.query(q)
    for row in results:
        print(" | ".join(str(x) for x in row))

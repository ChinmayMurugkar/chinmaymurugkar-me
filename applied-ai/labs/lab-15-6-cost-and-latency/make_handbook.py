"""Builds handbook.md, a long, stable support handbook used as the cached prompt prefix."""
import pathlib

LAB = pathlib.Path(__file__).resolve().parent
docs = sorted((LAB.parent / "lab-15-4-rag-with-citations" / "docs").glob("*.md"))
parts = ["# Store support handbook\n"] + [d.read_text() for d in docs]
products = ["kettle", "lamp", "vase", "desk", "chair", "rug", "mug", "clock", "mirror", "shelf"]
colours = ["blue", "green", "white", "black", "oak", "grey"]
parts.append("# Product care and warranty\n")
for i, (p, c) in enumerate(((p, c) for p in products for c in colours), start=1):
    parts.append(f"## {c.title()} {p}\nThe {c} {p} (SKU {1000 + i}) has a {1 + i % 3}-year warranty. "
                 f"Clean with a dry cloth. Replacement parts ship in 5 business days. Returns follow the refund policy.\n")
(LAB / "handbook.md").write_text("\n".join(parts))
print(f"handbook.md: {sum(len(x.split()) for x in parts)} words")

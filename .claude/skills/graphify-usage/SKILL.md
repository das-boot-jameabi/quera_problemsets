---
name: graphify-usage
description: "Use the graphify knowledge graph in graphify-out/ before grep or source reads for codebase questions; run 'graphify update .' after modifying code; /graphify uses the graphify skill."
---

# graphify-usage

- The project has a knowledge graph in `graphify-out/` (god nodes, communities,
  cross-file relationships).
- When `graphify-out/graph.json` exists, use the graph before the first
  grep/search/source read for a codebase question; put this rule in every
  subagent prompt that explores code.
- Structural lookups: `graphify def NAME`, `graphify callers NAME`,
  `graphify callees NAME`, `graphify chain FROM TO`, `graphify importers FILE`,
  `graphify tests NAME`, `graphify outline FILE`, `graphify path A B`,
  `graphify explain CONCEPT`, `graphify query "question"`,
  `graphify section "heading"`.
- Read `graphify-out/GRAPH_REPORT.md` only for broad architecture review.
- `graphify-out/wiki/index.md` (if present) is the navigation entry.
- After modifying code, run `graphify update .` (AST-only, no API cost).
- When the user types `/graphify`, use the graphify skill first.

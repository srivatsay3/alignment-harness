# Reviewer 4: citations and prior work

Read COMMON.md in this folder first. You may use web search and web fetch tools for this review (this is the one exception to "no download": open pages, do not save files into the repository).

1. List every \cite, \citep and \citet key in docs/paper/main.tex, sec_*.tex and appendix.tex. For each key: find the entry in docs/paper/refs.bib, open the primary page (arXiv abs page, publisher or vendor page) yourself, and check title, authors, year, and the claim that the paper's sentence makes with that citation (quote the paper's sentence and the supporting words of the source). docs/paper/CITATION_CHECK.md is an earlier check by another agent; do not trust it, but you may use its URLs. Mark each key OK, WRONG (say what) or NOT FOUND. An entry that does not exist is a FATAL issue. A claim that the source does not support is MAJOR.
2. Check the numbers that the paper takes from other work (for example 81.0%, "six coding assistants") against the source page.
3. Search for prior work that removes a novelty claim of the paper: (a) a control evaluation that calibrates its attacker on defences with known or planted holes before it reads a zero (search terms such as positive control, planted vulnerability, mutation testing of guardrails or monitors, red team calibration, known-vulnerable baseline); (b) a machine-checked theorem about harm in a file-system model with symbolic links for an agent guard; (c) a direct comparison of a proved guard with Claude Code auto mode or a similar classifier. For each hit give the reference and what it removes. The paper says "we are not aware of" in two places; judge if that is fair.
4. Check that the paper does not present the classifier stand-in or the replica as the product, and does not attribute recommendations to METR.

Write the review to docs/paper/review/R4_citations_review.md.

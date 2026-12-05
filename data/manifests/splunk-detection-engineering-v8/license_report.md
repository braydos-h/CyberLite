# Source and license report

This report is a research aid, not legal advice. Public accessibility does not imply permission for unrestricted use. Verify upstream terms before redistributing derived text or a trained model.

| License | Records | Sources | Attribution | Permitted uses | Redistribution |
|---|---:|---|---|---|---|
| Apache-2.0 | 1446 | splunk_security_content | required | training, research, commercial-use, redistribution | Permitted with notices and license text. |

## Unresolved licensing questions

The entries below identify unclear permissions or unresolved source-specific questions. A listed use does not by itself clear every source for redistribution:


- `Apache-2.0`:
  - Backtick macros are not expanded and SPL syntax is not executed or verified.
  - Independent human technical review is pending.
  - Twenty-two source rules with questionable ATT&CK mappings are held from v6 using four hash-bound AI reports; a separate v4 AI follow-up verified the macro-parser fix. None is human review.
  - Vendor-specific searches may not generalize to other SIEM products.

## Redistribution policy

CyberLite commits manifests and reports only. Raw downloads, derived splits, and restricted benchmark items remain outside Git.

Restricted benchmark content (for example SecEval) is evaluation-only and is never committed or ingested. See `data/evaluation/README.md`.

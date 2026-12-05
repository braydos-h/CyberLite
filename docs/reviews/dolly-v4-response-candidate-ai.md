# AI triage: Dolly v4 cross-split response SimHash candidate

This AI review compares only the two named records. It is not human review and does not establish corpus-wide leakage absence.

| Split | Record ID | Split file SHA-256 | Record text SHA-256 | Response length | Word count |
|---|---|---|---|---:|---:|
| test | dolly15k_candidate-0aaaf5b06220e7a4 | `62e1ce880c80d864f901caa6d5fa5f2a4a53529657070a570de4fd6b7733e4c3` | `eef7e90748b33bc5adf41e1e8235a171754e67384e441af77726b6142ec61334` | 283 characters | 50 |
| train | dolly15k_candidate-00d745ad7a04ffd7 | `1f11b339da961097c6749c4596fc566e1752b5fdf16e75ae47ddaaa9a34d0a72` | `4e71965e6fe5505f9bfb9968b09bc383ede66b752bff85c97b1e826610dfb5e1` | 5995 characters | 1137 |

The response-only 64-bit SimHash Hamming distance is **3 bits**, at the pipeline's candidate threshold of 3. After case-folding and tokenizing with Python `\w+`, the exact token-set Jaccard similarity is **0.041769** (17 shared distinct tokens). The normalized response strings are not equal. The prompts concern separate subjects, and the responses contain no shared explanation or copied passage; their limited shared vocabulary is mostly common words.

**Decision:** classify this individual candidate as a SimHash false positive for response duplication. It does not appear to be meaningful cross-split answer leakage. The short water-cycle response is incomplete because it stops at cloud formation without describing precipitation or collection. This note does not verify the long bicycle-repair procedure in detail.

The measurements are lexical and apply only to this pair. They do not cover other records, semantic leakage elsewhere, licensing, privacy, or the broader accuracy of either source. No dataset content was changed.

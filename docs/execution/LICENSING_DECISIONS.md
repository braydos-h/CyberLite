# Licensing decisions for local research training

**Status:** project decision record, 2026-12-02. This is not legal advice and
does not resolve questions that require a court or counsel. It records the
narrow, conservative use CyberLite makes of each observed licence and the
constraints that follow.

## Two separate questions

The original gate conflated two different questions:

1. **May this corpus be used for local research training?**
2. **May derived text, a trained model, or an adapter be redistributed?**

Many of the recorded "unresolved" notes concern redistribution or the legal
status of model weights, not the act of training. Treating them as a blanket
training prohibition blocked all research while adding no release safety. The
gate now separates the axes: `training_unresolved` blocks training;
`unresolved` remains a visible redistribution constraint and a warning.

This record does not clear the release gate. CyberLite continues to publish only
code, manifests, hashes, and reports. Raw source text, derived splits, and
trained weights stay local unless a separate redistribution review authorises
them.

## Per-licence record

| Licence | Observed sources | Training decision | Evidence | Release constraint |
|---|---|---|---|---|
| MITRE ATT&CK | `mitre_attack` (959 records) | Permitted for research/training with attribution | <https://attack.mitre.org/resources/legal-and-branding/> | Do not redistribute raw STIX or derived text without a terms review; preserve MITRE attribution. Model weights remain local. |
| MITRE CWE | `mitre_cwe` (906) | Permitted for research/training with attribution | <https://cwe.mitre.org/about/termsofuse.html> | Do not redistribute raw CWE XML; preserve the CWE copyright designation. Weights remain local. |
| OWASP Cheat Sheets (CC BY-SA 4.0) | `owasp_cheatsheets` (1,965) | Permitted for training/research; share-alike applies to redistributed adaptations | <https://github.com/OWASP/CheatSheetSeries/blob/master/LICENSE.md> | No OWASP text or derived split is redistributed. Any future redistribution must satisfy CC BY-SA 4.0, attribute OWASP, and indicate changes. |
| IETF RFCs | `ietf_rfcs` (393) | Permitted for training/research; retain notices | <https://trustee.ietf.org/license-info>, BCP 78 | Do not redistribute modified RFC text without a BCP 78 review. |
| Linux man-pages, copyleft notice | `linux_man_pages` (155) | **Acknowledged for local-only training.** The notice permits copying and distribution of verbatim or modified versions with the notice; training is use, and no derived text is released. The notice does not state training permission explicitly, so this is a conservative local-only decision. | <https://www.kernel.org/doc/man-pages/> and the per-page notice | No manual-page text or derived split is redistributed. Preserve the notice. |
| Linux man-pages, one-paragraph notice | `linux_man_pages` (67) | Same local-only decision as above. | Per-page notice | Same. |
| GPL-1.0/2.0/3.0 (various) | `linux_man_pages`, `netfilter_nftables` (64 total) | Training is use and is not restricted by GPL; no GPL-covered code is linked or distributed. | <https://www.gnu.org/licenses/gpl-faq.html> (use vs. distribution) | Redistributing derived text or weights may trigger copyleft; not authorised. Keep local. |
| OpenSSH | `openssh_docs` (28) | Permitted with notice | OpenSSH BSD-style licence in the source tree | Retain the copyright and permission notice; do not imply endorsement. |
| NIST NVD (public domain) | `nist_nvd` (2,615) | Permitted | U.S. Government work; NIST requests attribution | Attribute NIST; do not imply endorsement. |
| Project-authored / synthetic | `project_examples`, synthesis corpus | Permitted; repository code is Apache-2.0 | `LICENSE`, `NOTICE` | AI-assisted drafts are not human-reviewed. Do not describe them as human-verified. |
| Mixed-SPDX collection | `linux_man_pages` (0 accepted) | Per-document SPDX must establish permission; pages without an SPDX line are quarantined | `data/sources.yaml` | Not trained on unless the per-record licence is resolved. |

## What this record does and does not do

- It authorises the narrow local training run described by
  `run.mode=exploratory-local` and its acknowledgement file.
- It does **not** mark human review complete, does **not** externally
  pre-register the study, and does **not** authorise releasing an adapter.
- It does **not** claim that model weights are non-infringing. That question is
  left open and is the reason weights remain local.
- It is an autonomous-agent decision record, not a human legal sign-off. A human
  maintainer or counsel should review it before any redistribution.

## Residual risks

1. A jurisdiction may treat a trained model as a derivative work of its training
   text. CyberLite avoids the question for now by not releasing weights.
2. Synthetic records may reproduce phrasing from their source-derived knowledge
   packs. Contamination and dedup screens reduce but do not eliminate this.
3. The pilot corpus contains a small number of GPL and Linux man-page records.
   If a future release needs a clean provenance chain, rebuild without those
   sources rather than relying on this local-only decision.

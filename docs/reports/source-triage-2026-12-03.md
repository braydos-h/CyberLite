# Additional source triage — 2026-12-03

This is **discovery, not approval for training**. It supplements the earlier
[source and licensing review](source-licensing-review.md). On 2026-12-03 we
queried GitHub's repository metadata for the default branch and detected
repository-level SPDX identifier, and independently queried `git ls-remote`
for HEAD. These observations are not a file-level licence audit. The exact
commits below identify what was inspected; they are not recommendations to
track moving branches. No source text from this table was acquired for training.

Every candidate remains quarantined pending a file allowlist, pinned licence
and third-party notice review, explicit permitted-use and redistribution
assessment, source-specific normalisation, provenance, quality/privacy/safety
review, and benchmark-contamination screening. Record sizes have not been
measured, and relevance below is a discovery assessment rather than a quality
assessment. Public availability, a repository licence label, and an SPDX
identifier alone do not establish training or redistribution rights for each
file. All candidates may overlap public or private benchmarks; no risk has been
measured. Operational logs, rules, or examples could contain identifiers,
secrets, live targets, or unsafe content and must be screened prior to use.

| Publisher and source | HEAD observed | GitHub-reported repository licence | Potential relevance / open issue |
|---|---|---|---|
| [OWASP ASVS](https://github.com/OWASP/ASVS) | `621f8e2cce5c2eabaf626d4f3608585938fa1831` | CC-BY-SA-4.0 | Application-security requirements; share-alike review |
| [OWASP MASVS](https://github.com/OWASP/masvs) | `bbe226fd17e6dab51927f392936deef31c816423` | CC-BY-SA-4.0 | Mobile security; share-alike review |
| [OWASP WSTG](https://github.com/OWASP/wstg) | `3eb9864077e48cfd9010bccc68d7a54c0de9ae6d` | CC-BY-SA-4.0 | Web testing; share-alike and safety review |
| [OWASP API Security](https://github.com/OWASP/API-Security) | `33cea37b2ffde3e2e62f6b5d79a029a22a846633` | NOASSERTION | API security; identify per-file terms |
| [OWASP SAMM](https://github.com/OWASP/samm) | `c58b69e79f47db17c3ca8b51895903cf3291e03f` | none detected | Security maturity; identify licence before any use |
| [OpenSSF Scorecard](https://github.com/ossf/scorecard) | `4c48271472229429091d1e65621856a377c13982` | Apache-2.0 | Supply-chain checks; verify documentation and third-party files |
| [OpenSSF best practices](https://github.com/ossf/wg-best-practices-os-developers) | `fdf719cac71693512c76b5587d427b8d6a926638` | Apache-2.0 | Developer guidance; verify file-level licences |
| [Kubernetes website](https://github.com/kubernetes/website) | `3cd2839be572d3c33f0acd20ed48b415fe1c7c6e` | CC-BY-4.0 | Cluster security; already considered in earlier review, recheck third-party files |
| [Docker documentation](https://github.com/docker/docs) | `12deae494430e7770c2de3b105ffe5db8e9d9947` | Apache-2.0 | Container operations; check file-level notices and site terms |
| [Cilium](https://github.com/cilium/cilium) | `7aae6cba64188ff49a674a8b55b16f335fc8450e` | Apache-2.0 | Network policy; isolate documentation from code and third-party material |
| [HashiCorp Terraform](https://github.com/hashicorp/terraform) | `443ebd734f18bd3a2344e66ed6cadc5de184c6a4` | NOASSERTION | Infrastructure as code; resolve mixed/custom licence terms |
| [Prometheus documentation](https://github.com/prometheus/docs) | `9124693ff7c4fbd447c53af355dfd7c224a8f7c0` | Apache-2.0 | Monitoring; inspect examples for secrets and attribution |
| [OpenTelemetry documentation](https://github.com/open-telemetry/opentelemetry.io) | `40ca7a3d03d32da51cd94abeb5d285131df1fc84` | CC-BY-4.0 | Observability; check per-file licences and example data |
| [Suricata](https://github.com/OISF/suricata) | `0bcdc9cc467537d9d1551a0550290d1a3de4222c` | GPL-2.0 | Network detection; copyleft and rule-content review |
| [Zeek](https://github.com/zeek/zeek) | `50c424a68330fd4c81f20ab57b2bb97bddcb3f96` | NOASSERTION | Network telemetry; identify per-file terms and screen examples |
| [YARA](https://github.com/VirusTotal/yara) | `8832f99216423b05f749096aff7a1bdbc1ca1e7d` | BSD-3-Clause | Rule language; review notices and safety of examples |
| [osquery](https://github.com/osquery/osquery) | `257740350592e9ff6943573410761c84e0027e70` | NOASSERTION | Endpoint visibility; identify per-file terms and screen example data |
| [Trivy](https://github.com/aquasecurity/trivy) | `6e9f1773c2204ba911895383f928b65580cd7f2c` | Apache-2.0 | Dependency and configuration scanning; verify documentation and notices |
| [Falco](https://github.com/falcosecurity/falco) | `793504cebdbfca53138140d368cd2455bd435ad1` | Apache-2.0 | Runtime detection; verify rule licences, notices and safety |

The `OWASP/DependencyCheck` repository lookup returned HTTP 404 and was not
counted as a verified candidate. A 404 does not establish that an associated
project or alternative repository does not exist.

Example reproducibility checks (network access required; metadata and HEAD can
change):

```bash
curl -fsSL -H 'Accept: application/vnd.github+json' https://api.github.com/repos/docker/docs
git ls-remote https://github.com/docker/docs.git HEAD
```

GitHub's aggregate licence detection was not substituted for reading the
pinned licence. Separately, the pinned [Go website licence](https://github.com/golang/website/blob/0eef789c9f9a7cc074eab1b3fb2d96baea282546/LICENSE)
was fetched and its three-clause BSD text inspected; this does not complete a
third-party or benchmark-overlap audit of the Go page.

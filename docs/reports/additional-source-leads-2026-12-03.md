# Additional source leads: discovery only

On 2026-12-03 repository metadata and the default-branch head were checked with
`gh api repos/OWNER/REPO` and `git ls-remote`. These are leads, **not approved
training sources**. Repository SPDX labels are only coarse metadata; they do
not establish the terms of each file or third-party contribution. Size,
training rights, attribution, redistribution, quality, privacy and benchmark
contamination remain unverified for every lead. All remain quarantined pending
those checks and a source-specific scope. Overlap with earlier candidates is
possible; do not add these numbers to claim a count of independent approvals.

| Candidate | Observed default-branch commit | GitHub license metadata | Potential use / review needed |
|---|---|---|---|
| [CPython](https://github.com/python/cpython) | `b40f5b9fc3993952ffe32ac14f622ba3373c55a3` | NOASSERTION | Python security documentation; mixed notices and examples |
| [Node.js](https://github.com/nodejs/node) | `9cf1a9c6c2182466554284ac47ff633377ba47c6` | NOASSERTION | JavaScript security guidance; file and bundled dependency terms |
| [Go vulnerability database](https://github.com/golang/vulndb) | `d8a8b1ad05e834fdd40b66c80c618ec7a557ba53` | NOASSERTION | Vulnerability metadata; descriptions and contributor rights |
| [OSV schema](https://github.com/ossf/osv-schema) | `513e3de15bd86e681d9eae40d43cc2ee686faaee` | Apache-2.0 | Vulnerability schema documentation; sample record rights |
| [Apache HTTP Server](https://github.com/apache/httpd) | `bd5057323b4ff32eacf494ad1cbdf801fc2016ef` | Apache-2.0 | HTTP configuration; notices and version relevance |
| [systemd](https://github.com/systemd/systemd) | `25e17857ccbbc1328de022a46016d0aa68139437` | GPL-2.0 | Linux service hardening; copyleft and file-level terms |
| [curl](https://github.com/curl/curl) | `85dbcf59dbf69e905569db68a568d806384017c7` | NOASSERTION | TLS and HTTP troubleshooting; license and bundled files |
| [OpenSSL](https://github.com/openssl/openssl) | `6bc31a9f24e030fdc3632fbf5303d7958b5d216f` | Apache-2.0 | Cryptography API documentation; version and sample safety |
| [Vault](https://github.com/hashicorp/vault) | `8ccf61dda8a05511f9a32461b021ba6f4850ff63` | NOASSERTION | Secrets management; mixed and nonstandard terms |
| [PostgreSQL](https://github.com/postgres/postgres) | `7f81519ec3fc88ee650ddeb6344cba10327ad71b` | NOASSERTION | SQL and authorization; file-specific notices and examples |
| [Clippy](https://github.com/rust-lang/rust-clippy) | `3de432653c83ad8aafdd320e2754d2d6f54e40cb` | Apache-2.0 | Rust diagnostics and code examples; mixed notices and overlap |
| [Moby](https://github.com/moby/moby) | `d23bee97c735fac08d63e062928ec429d392e239` | Apache-2.0 | Container security; docs and bundled-content rights |

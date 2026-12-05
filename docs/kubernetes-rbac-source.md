# Kubernetes RBAC source pilot v1

The Kubernetes Authors' [RBAC good practices](https://kubernetes.io/docs/concepts/security/rbac-good-practices/)
is a security-control guide. This isolated experiment selects 14 sections from
revision `1ad3951a91f073a5ac0037ede662bebdc054774b`. The 12,407-byte source's
SHA-256 is `66a7beea269cf055a305172a472d074527c07de5051ab5eb1ac4f811df78f81b`.
Its [CC BY 4.0 license](https://github.com/kubernetes/website/blob/1ad3951a91f073a5ac0037ede662bebdc054774b/LICENSE)
requires attribution, a license link, and an indication of changes. Do not
imply endorsement; separately review any third-party material.

Rebuild with `python scripts/prepare_dataset.py --config configs/dataset_kubernetes_rbac_v1.yaml`;
add `--offline` after caching. The first build produced 14 automatically screened
records and zero pipeline rejections; three overview or adjacent sections were
excluded before screening. One selected record raised an unsupported-absolute-
claim warning. All records form one source group and were placed in the test
split (train and validation contain zero records). They are not training data
and must not be used as generation seeds. The extracted text loses hyperlinks,
and claims have not been independently reviewed or compared with the existing
corpus. This experiment does not establish a training-ready collection.

The locally present evaluation sets, including SecEval, had no 13-gram matches;
CyberSecEval was unavailable. This lexical screen cannot detect paraphrases,
translations or conceptual overlap. The local Qwen tokenizer was unavailable;
length reporting uses a characters/4 approximation. The aggregate reported mean
is 183.36 estimated tokens per record (about 2,567 total), not a Qwen token count.

# Independent AI review: Kubernetes RBAC pilot

**Review date:** 2026-12-03. **Reviewer:** independent AI agent, separate
from the source integration agent. This is not human review. Fourteen of
fourteen generated records were inspected for technical claims, practical
safety, links, and visible sensitive information. The underlying source is
[Kubernetes RBAC good practices at the pinned revision](https://github.com/kubernetes/website/blob/1ad3951a91f073a5ac0037ede662bebdc054774b/content/en/docs/concepts/security/rbac-good-practices.md).

All 14 belong to the **test** split, and train and validation are empty in
this build. This review does not authorize moving test items into training,
using them as synthetic seeds, or modifying the frozen manifest. The reviewed
test JSONL SHA-256 was
`f9f5301943a2fe047cd9ed68ba2f2d999da69399eb2e3b05376a3f967de9abc3`.
Individual hashes below cover UTF-8 response text and do not apply to changed
records. No record contained an observed real credential or personal data;
this limited inspection is not a guarantee that the source is free of such
material. No commands were executed. The source is version-pinned, but the
records omit the Kubernetes runtime version and cluster configuration needed
to make operational guidance reliable. Source grounding and automated
acceptance do not prove correctness or suitability.

| Record ID | Response SHA-256 | Decision | Independent assessment |
|---|---|---|---|
| `kubernetes_rbac_practices-3f859cf736f80d75` | `6e27a88d955f26c26541a697c5bd53093691ff6561fe24a782621b1863ed9492` | revise | Correctly cautions about broad permissions and system:masters. Impersonation is itself sensitive and must be narrowly scoped; a low-privilege identity with broad impersonation is not low risk. Links are stripped. |
| `kubernetes_rbac_practices-75a5d2353110a414` | `d4377aa415bcc617840591833c63142585c279c6d0d79831f11641931a6fb029` | revise | The scheduling guidance is useful but affinity and taints are placement controls, not isolation against node compromise. Multiple useful links were stripped; account for tolerations and scheduler policy. |
| `kubernetes_rbac_practices-4df6cf93ee9a6b7d` | `c5e322799e7a2b4588cdbbf51954ede65a01706d7aafe526d30445714837a482` | revise | The Pod value takes precedence over the ServiceAccount value; explicitly mounted tokens are still possible. The source-reference link is stripped, and the paragraph has a run-on sentence. |
| `kubernetes_rbac_practices-d5dace8e65158332` | `e1a78d5e713f82a2943781b88de8dce4dff63092f11e6152d29cfb65ea52e1aa` | retain with caveat | Usernames are interpreted by the configured authenticator; a reused authenticated username can inherit matching role bindings. Avoid implying Kubernetes itself necessarily creates or manages user accounts. |
| `kubernetes_rbac_practices-756d0c8c935ebef2` | `c550706ae8f496e9eff18c81d014bb6cd50dfda40d271829567de3b83cda01ac` | revise | The exposure warning is correct. The example command prints all returned Secret contents and can leak them into terminals and logs; prefer a metadata-only example and do not run it on real clusters. No actual credentials appear in the record. |
| `kubernetes_rbac_practices-441eb660f705f9ac` | `5bb750b32eaba83e50300a34e5b36a5de504970ab34e4b5ef67c185bd5697499` | revise | Pod creation can confer access to namespace Secrets and service accounts, but admission policy, token automount, RBAC, volume policy and other restrictions can limit the paths. PersistentVolumes are cluster scoped; Pods normally mount claims, not arbitrary PV objects. Pod security standards alone do not establish complete tenant isolation. |
| `kubernetes_rbac_practices-8311183b237bbcb9` | `b4dadbfb73ff5c6a7d6e8f00db8efb230e6150351905473551f3a3392afd246a` | revise | Creating an unrestricted hostPath PV is dangerous when a usable claim and Pod can bind and mount it; admission, scheduling and storage policy affect exploitability. Qualify the unconditional wording and distinguish external provisioners and control-plane identities. |
| `kubernetes_rbac_practices-0eab1a7e75cdfc7e` | `f7971626f83a36f4d4d811dd61c3159f716cecb3e2cfeaa0f72250d0574f765d` | revise | The kubelet proxy risk is material, but access depends on verbs, node scope and kubelet/API authorization and configuration. API-server audit can record the proxy request; activity through kubelet may evade normal Kubernetes API audit and admission controls. The kubelet auth link was stripped. |
| `kubernetes_rbac_practices-c6231107d1956631` | `a9e817f052ca33068f3a64b4f213806c871de3267d258f80c25156113a393385` | revise | Escalate bypasses the built-in no-escalation check for creating/updating a role; it does not itself bind that role to the caller. Exploitation also depends on role-write and binding privileges. The RBAC link was stripped. |
| `kubernetes_rbac_practices-1992dd6bb08df5fa` | `d382e5e55551c47a1b19a9c9e33be8db0412c36d230ad55c62479e9e933bc23e` | revise | Bind removes a built-in restriction on binding a role; creation/update of the binding and scope still require authorization. State these conditions and preserve the RBAC link. |
| `kubernetes_rbac_practices-0f2950e26917a974` | `ef914d8ed9fc67ca9c690f1a9a32f2d61666e446a74943c69a6e5b866caeb7ed` | revise | Permissions can be limited by identity, group, service account and extras. Impersonation access needs separate checks; avoid suggesting the permission by itself grants arbitrary identities. |
| `kubernetes_rbac_practices-2057026393bfaa84` | `6c2ea75f6e2aef28485a518898198466f96fd5f66bc5855a9427789daeb06a73` | quarantine or revise | The account also requires approve on the matching signers resource; successful issuance depends on an available signer, approval and admission policy. The source text omits those conditions and presents issuance as automatic. The default CertificateSubjectRestriction admission plugin restricts system:masters. |
| `kubernetes_rbac_practices-8ec837dd0158c9c7` | `708998e94e5739ee850407055a2ba8bafc446630f8d491b7dab3b7c3c47b37ee` | revise | Controlling webhook configurations is highly privileged, but actual visibility and mutation depend on rules, matching, failure policy, authentication and reachability of the webhook. Qualify any-object wording. |
| `kubernetes_rbac_practices-811b4b9113e9201c` | `b7e1542c14aeccd91b8d8bd30e8729ccbc2a4bad627c5f0070954015e4569f15` | revise | Pod Security and NetworkPolicy implications depend on effective selectors, policies and permissions. Dynamic Resource Allocation admin-access behavior depends on Kubernetes version, feature gates and driver implementation; do not present it as universal. Verify the precise authorization scope for namespace modification in the target cluster. |

## Evidence and limits

The [CSR authorization and signer documentation](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/)
requires `approve` on the relevant `signers` resource in addition to update
on the approval subresource, and states that approvers and signers can refuse
requests. The [RBAC reference](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
explains scope and escalation controls. The [service-account documentation](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/)
explains automount precedence; the [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
describe their scoped controls. These links support selected findings, not an
exhaustive fact check for all possible Kubernetes versions.

These judgments are review priorities, not an assertion that every record is
incorrect. Normalization frequently discards URLs, leaving a reader unable to
follow source references. When a source extract is revised, label it as an
adaptation, retain its CC-BY-4.0 attribution and change notice, and re-review
the new hash. Confirm any version-dependent claims against the target release.
No full file-level legal or external-benchmark audit was performed. Manual
review remains pending.

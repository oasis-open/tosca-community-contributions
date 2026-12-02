# TOSCA Community — Proposed Agenda (2026-12-02)

**Status:** Draft agenda for 2026-12-02, following 2026-11-18 (2026-11-25 was cancelled)
**Related documents:** [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md) · [profile-organization](../profiles/community/tosca/docs/profile-organization.md) · [spec-implementation-binding-proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md) · [open-issues](open-issues.md) · [decision-log](decision-log.md)

The 11-18 decisions are in the profiles, and most of what follows came out of carrying them out.
Part 2 settles the type for public trust material that #399 converged on. Part 3 takes up
Roberto's proposal to reorganize the examples and the technology profiles by orchestrator, which
grew out of updating the examples. Part 4 is a first reading of binding as a third mechanism for
translating between levels, and Part 5 the one detail left on implementing files before they go
to the TC.

---

## Part 1 — Since 11-18 — 5 min · **presentation**

- **#398 is merged** (Roberto): the credential kinds in dash case (N26), one `ServiceApplication`
  whose `Endpoint` carries a `url` (N27), and `core` declaring function signatures only (D18).
  **#400** records them, corrects D18's premise, and retires the abstract-profile proposal
  document, its last open question moving into I1.
- **#401** (Roberto): the Online Boutique's `main-endpoint-url.yaml` retyped to
  `ServiceApplication`.
- **#403**: implementing files take effect by configuration only, and refine operations on node
  and relationship types. It also drafts binding as a third mechanism (Part 4).
- **#404**: `io.kubernetes:1.35` regenerated with `any2tosca`, and `io.kubernetes:1.37` beside it.
- **tosca-core 1.1.0** is on PyPI and implements the configured form of implementing files for
  functions, which makes it a reference implementation of the proposal (I43).
- **The test suite**: Paul Jordan is resuming work, starting with a wrapper for `tosca-core`, so
  the suite runs against an open source validator installed with `pip`.
- **The TOSCA Path grammar** correction is filed as tosca-specs#383, for the next TC meeting with
  #288.

---

## Part 2 — A type for public trust material — 15 min · **decision sought** · *I65* · [#399](https://github.com/oasis-open/tosca-community-contributions/discussions/399)

Agreed in #399: secrets stay references in `core`; public trust material, a CA bundle or a
certificate, may be carried inline or by reference in a type of its own; and inline test values
belong in test types derived from `core`'s credential types, outside `core`. Proposed: the
trust-material type takes exactly one of a `file` reference or the PEM content inline.

**Decision sought:** the type's name and that it lives in `core`; exactly one of `file` or inline
content; and whether `ca-bundle` (N25) leaves `ContainerPlatform`'s `credentials` for a property
of the new type, since a CA bundle is not a credential.

---

## Part 3 — Reorganizing the examples and the technology profiles — 15 min · **input wanted** · *I53, I66, I68* · [#402](https://github.com/oasis-open/tosca-community-contributions/discussions/402)

Roberto proposes grouping the examples by TOSCA version, giving each 2.0 example a portable
`main.yaml` with orchestrator-specific input files, and putting substituting templates and
technology profiles in a directory per orchestrator, `technology/base` keeping only what is
common.

My reply agreed that `main-endpoint-url.yaml` replaces `main.yaml` in the Online Boutique, and made
two points on the profiles:

- **`io.kubernetes:1.35` names `base:Kubernetes` and `base:KubernetesCluster`**, which
  `technology.base` does not define, so the published profile does not onboard against the
  community's own technology base. That is a defect of its own (I68), and it is what blocks
  retyping the `microservice` substitution (I66).
- **`io.kubernetes` is not orchestrator-specific.** Its types are generated from the Kubernetes
  OpenAPI specification; only the artifacts and the cluster binding depend on an orchestrator, and
  those are what would move.

**Proposed instead of a Ubicity-only Kubernetes profile: keep `io.kubernetes` generic, and move
its implementations into implementing files.** What is orchestrator-specific in it today is small:
`create` and `delete` on five types (`Pod`, `Namespace`, `Service`, `ServiceAccount`,
`Deployment`), implemented by Bash scripts in its `artifacts/` directory, which are also the hand
edits reapplied after every regeneration. The rest is generated from the Kubernetes OpenAPI
specification, including `Resource`'s `standard` interface, whose inputs (`kubeconfig`, `context`,
`metadata`) any client of a Kubernetes API needs. So:

- `io.kubernetes` keeps the operations and their inputs, and carries no implementations, no
  `artifacts/` and no `Bash` type, and becomes purely generated;
- each orchestrator supplies an implementing file, `implements: io.kubernetes:1.37`, carrying its
  own implementations, or implements the operations natively. A directory such as
  `technology/ubicity/kubernetes` then holds that file, not a copy of the profile.

It depends on three things: implementing files that refine operations on node types (#403), which
`tosca-core` 1.1.0 does not yet support, being functions only; the open rule on whether a type
inherits an implementation refined on an ancestor, since a generic "apply the manifest" belongs on
`Resource` and should reach every type derived from it; and inputs staying in the generic profile,
since an implementing file may add only implementations. The `kubeconfig` input reads an attribute
of the `base:KubernetesCluster` target, so defining that type (I68) completes the generic
contract.

**Proposed alongside: `io.kubernetes:1.37` replaces `1.35`.** #404 added 1.37 beside 1.35, generated
the same way and adding the `storagemigration` group. Keeping one version keeps one target for the
implementing files and for I68. What imports 1.35 today and would move: `io.kubevirt:2.5`,
`sh.helm:3.0`, the `microservice` substitution example, and the references in
`kubernetes-modeling.md`, `profile-organization.md` and the technology README.

**Input wanted:** whether the version and orchestrator directories go ahead, which also answers
I53; whether `io.kubernetes` stays generic with implementing files per orchestrator; whether 1.37
replaces 1.35; and where the two missing Kubernetes types belong.

---

## Part 4 — Binding as a third mechanism — 10 min · **first reading** · *I67* · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md#translating-between-levels-of-abstraction)

The methodology names two mechanisms for translating between levels, derivation and substitution.
A third is in use: binding a requirement to a capability. Placement fulfils a dangling `host`
requirement by binding, and *Two Dimensions* in `profile-organization.md` expresses an
Administrator View application concept as a capability the Device View product node offers. The
amendment, marked in both documents, names binding as a mechanism and gives a rule for choosing:
derivation refines an identity, binding a dependency, substitution a component.

**Input wanted:** whether the rule holds; on agreement the callouts are removed and the decision
recorded.

---

## Part 5 — Implementing files: the last detail — 5 min · **input wanted** · *I43*

With `tosca-core` 1.1.0 implementing the configured form, one detail from 10-28 remains: supporting
definitions an implementation needs, such as a helper function, scoped to the implementing file
and visible nowhere else. Roberto is to point Tal at the proposal, and it then goes to the TC as a
language extension.

---

## If time permits

- **The cluster example (I59)**: one cluster node above, its nodes created from `size` below.
- **The `implementation-details` pattern (I62)**: decoding in a node template, to be written into
  the methodology.
- **For the TC meeting**: requirement mapping onto counted templates (I61), `value` on inputs
  (I62), and #383 with #288.
- **What a platform is designated to be (I57)**, **I44, the relationship kind**, **orchestrated
  credentials (I27, I41)** and **the artifact calling convention (I10)**.
- **A pinned announcement in Discussions**, deferred on 09-30.

---

**Decision sought (Part 2):** the trust-material type, and where `ca-bundle` goes.

**Input wanted:** the reorganization, `io.kubernetes` kept generic with implementing files, and
1.37 in place of 1.35 (Part 3), the rule for choosing a mechanism (Part 4), and supporting
definitions in implementing files (Part 5).

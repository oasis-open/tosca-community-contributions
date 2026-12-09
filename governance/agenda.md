# TOSCA Community — Proposed Agenda (2026-12-09)

**Status:** Draft agenda for 2026-12-09, following 2026-12-02
**Related documents:** [io.kubernetes:1.37](../profiles/io/kubernetes/1.37) · [kubernetes-hosting-proposal](../profiles/community/tosca/docs/kubernetes-hosting-proposal.md) · [spec-implementation-binding-proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md) · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md) · [profile-organization](../profiles/community/tosca/docs/profile-organization.md) · [open-issues](open-issues.md) · [decision-log](decision-log.md)

The aim this week is a community Kubernetes profile that any orchestrator can onboard and run.
Part 2 holds the three decisions it needs, and Part 3 is the language mechanism the second of
those depends on. Part 4 is a methodology question that has been waiting since 11-24, and Part 5
is the examples that exercise the result. Policies, which Tal asked for a slot for, are now
tracked upstream and wait for a meeting he can attend.

---

## Part 1 — Since 12-02 — 5 min · **presentation**

- **The test suite runs in Codespaces (#406, Paul Jordan, merged 12-03).** It adds a devcontainer
  for the example tests and another for `tosca-core`, so the suite runs against an open source
  validator installed with `pip`, in a browser, and nothing has to be installed locally.
- **It had been passing tests it never ran (#407).** The `tosca-core` wrapper ran under the system
  `python3` while `tosca-validate` was installed in the codespace's `.venv`, off the path. The
  wrapper raised, Python exited 1, and every test that expects a file to be rejected passed on that
  error. The wrapper now finds `tosca-validate` on the path or in `.venv/bin` and exits 99 when it
  is absent, and both containers put `.venv/bin` on the path.
- **Two issues Tal filed against the specification are now tracked (I70, I71).** He asks that `SELF`
  be restricted while a node filter is evaluated (tosca-specs#381), and that `node_filter` be
  renamed `capability_filter` in requirements (#382). I disagree with both. A node filter is a
  declarative condition, so `SELF` naming the relationship the fulfillment produces states what must
  hold of that relationship rather than describing a moment in time. And what a filter selects is a
  node: the capability is where the relationship attaches, which the requirement's own `capability`
  keyname already says. Both belong to the TC; the argument against each is in open-issues.md.
- **One thing from 12-02 is not done.** I have not yet validated the Puccini profiles and
  substitutions with `tosca-core`, and it stays on I66.

---

## Part 2 — Making the community Kubernetes profile work — 25 min · **decisions sought** · *I66, I68* · [#402](https://github.com/oasis-open/tosca-community-contributions/discussions/402)

`io.kubernetes` cannot be onboarded. Every Kubernetes resource derives from `Resource`, whose
`cluster` requirement asks for `capability: base:Kubernetes` and `node: base:KubernetesCluster`, and
`community.tosca.technology.base` defines neither, so the two names do not resolve. Regenerating
with `any2tosca` changes nothing: 1.37 asks for the same two as 1.35. What a Kubernetes resource is
placed on is a cluster, whoever deploys it, and the community has never said which of its own types
represents one. Three decisions take the profile from there to one any orchestrator can onboard and
run.

**1. What a Kubernetes resource is placed on (I68).** My proposal is
[What a Kubernetes Resource Is Placed On](../profiles/community/tosca/docs/kubernetes-hosting-proposal.md),
and I would like it read before the meeting. `technology.base` gains one capability type, derived
from `Container`. It means the ability to host Kubernetes resources, and it carries the credentials
a resource authenticates with. `Resource.cluster` then asks for that capability without naming a
node type. Any cluster qualifies by advertising it, and nothing derives from a community node type.
The document has the grammar and the argument for putting the credential on the capability rather
than on a node. It also weighs the two alternatives from 12-02 and lists five open questions, the
first of which is the name.

**2. Whether the implementations leave the profile.** 1.37 carries ten `implementation` entries on
operations, backed by Bash scripts under `artifacts/`. The principle I would adopt is that the
community profiles define types and ship nothing executable. The ten entries and their scripts then
move to an implementing file. Implementing files reach only functions today, in the proposal and in
both implementations of it, so the move waits on Part 3 extending them to operations. Alternative
implementations sit side by side afterwards, with a README recording which orchestrators have
tested each, rather than in a directory per orchestrator, which is what #402 proposed.

**3. How many versions the community keeps.** Either 1.37 replaces 1.35, or the two stay side by
side. The question arises now because `any2tosca` can regenerate the profile for any Kubernetes
release.

**Decisions sought:** a hosting capability in `technology.base` that carries the kubeconfig, with
`Resource.cluster` naming that capability and not a node type, and what to call it; that the
implementations leave the profile for an implementing file; and which versions the community
keeps.

---

## Part 3 — Implementing files for operations — 10 min · **decision sought** · *I43* · [proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md)

Part 2's second decision cannot be taken until an implementing file can carry operations. The
proposal already makes the case: §11.4 permits an implementation only in a refinement and not where
an operation is declared, so an implementing file is the refinement site the language lacks.

What exists today reaches functions only. `tosca-core` 1.1.0 released the configured form for
functions on PyPI on 11-27, and my orchestrator followed on 12-02, with `tosca-core` validating the
files. Operations are the extension this part asks for, and the same section is why they are
refined on node and relationship types rather than in an interface type (I14).

One question remains from 10-28. An implementation may need definitions of its own, a helper
function being the obvious case, and the proposal says nothing about them: whether an implementing
file may declare such definitions at all, and if it may, whether anything outside the file can see
them. The answer sketched on 10-28 was that it may, and that they are visible nowhere else, which
keeps an implementing file from extending the profile it implements. That needs writing into the
proposal, or recording as open.

**Decision sought:** that the proposal covers operations and is ready to go to the TC as a language
extension, with the supporting-definitions question settled or recorded as open.

---

## Part 4 — A third mechanism for translating between levels — 10 min · **decision sought** · *I67* · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md#translating-between-levels-of-abstraction)

We did not get to this on 12-02. The methodology gives two ways to say the same thing at two
levels of abstraction: derive one type from another, or substitute a whole service template for a
node. There is a third that we use all the time and have never named. A single capability type
defines the abstraction, and it is realized by encapsulating that capability type into various
technology-specific node types. Those node types do not have to share a base type, which is what
sets this apart from derivation: a node type has one parent, while one capability can be offered by
any number of unrelated types. A consumer asks for the abstract capability and is answered by
whichever technology node offers it. Placement is the case we all know: a dangling `host`
requirement in an abstract template is answered by the `host` capability of one of the platforms
available to it.

#403 drafts the amendment, and the methodology already carries a callout at every passage that
depends on it. Those come out once we agree how to choose between the three.

The name is worth a minute of its own. The draft calls it binding, which describes the consumer's
side, and the consumer's side is ordinary requirement fulfillment. What translates between the
levels happens on the other side, where a technology node type encapsulates the abstract
capability, so a name taken from there may serve better. It is cheaper to settle now than later:
the word appears in this section, in the rule for choosing a mechanism, in seven callouts, and in
`profile-organization.md`.

**Decision sought:** that encapsulating one abstract capability in unrelated technology node types
is named as the third mechanism, what to call it, and that the rule for choosing between the three
holds.

---

## Part 5 — The examples that exercise the profile — 5 min · *I66*

- The Online Boutique's `main-endpoint-url.yaml`, retyped in #401.
- The `microservice` substitution, which waits on I68.
- What #398 left behind: the two documents, `core/functions/`, the substitutions README.

---

## Part 6 — Policies, for information — 5 min · [tosca-specs#384](https://github.com/oasis-tcs/tosca-specs/issues/384)

Twenty-three open items across both repositories are now labelled `policy`, and #384 holds the
order: say what the events are, since §16.5 makes `event` mandatory and the specification names
none; then let a policy type declare attributes, filed as #385, since §16.3 allows one only
`properties`, `targets` and `triggers` while §9's reflection rule is a MUST for every declared
property, and §10.2.1.3 reaches only nodes and relationships; then the declarative direction, open
as #281 and #287. Items that correct published text also carry `Errata`, which separates an erratum
from design work.

Tal raised four questions on Discord, and #384 asks him to put them in the record. The substance
waits for a meeting he can attend, or for the errata meeting at the TC.

---

## If time permits

- **A type for public trust material (I65)**: both of us to bring a proposal around a concrete use
  case, from 12-02.
- **An `$if` function (I69)**: compare the two signatures and semantics and propose one for `core`,
  or to the TC as a built-in.
- **What a platform is designated to be (I57)**, **I44, the relationship kind**, **orchestrated
  credentials (I27, I41)** and **the artifact calling convention (I10)**.
- **A pinned announcement in Discussions**, deferred on 09-30.

---

**Decisions sought:** the hosting capability that answers I68, the implementations leaving the
profile, and which versions to keep (Part 2); that the proposal covers operations (Part 3); the
rule for choosing a mechanism, and what to call the third (Part 4).

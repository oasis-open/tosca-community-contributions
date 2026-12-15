# TOSCA Community — Proposed Agenda (2026-12-16)

**Status:** Draft agenda for 2026-12-16, following 2026-12-09
**Related documents:** [kubernetes-hosting-proposal](../profiles/community/tosca/docs/kubernetes-hosting-proposal.md) · [spec-implementation-binding-proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md) · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md) · [technology base profile](../profiles/community/tosca/technology/base/profile.yaml) · [io.kubernetes:1.37](../profiles/io/kubernetes/1.37) · [open-issues](open-issues.md) · [decision-log](decision-log.md)

The last meeting before the break, aiming to finish the `io.kubernetes` work. Part 2 brings back
the hosting proposal, prototyped as agreed on 12-09, for adoption. Part 3 is the other half of
taking the implementations out of the profile, implementing files for operations, on which
Roberto is commenting. Part 4 proposes restructuring the test suite so that each case carries its
context. Part 5 is carried from 12-09, and Part 6 is what to pick up in January.

---

## Part 1 — Since 12-09 — 5 min · **presentation**

- **The test suite runs against Puccini too (#410, Paul Jordan).** A wrapper and a devcontainer
  beside the `tosca-core` ones, so the same cases run against both validators.
- **Test framework improvements (#411, #413, Paul)**, with follow-ups so that every case reports
  the processor's stderr and the documented pattern matches the generated tests (#412, #415).
- **The hosting proposal is prototyped (#414)**, with the binding proposal's corrections. What the
  prototype found is Part 2.
- **Paul's #418 is merged, and he filed #416 and #417.** #418 adds placeholder scripts for the
  function-definition cases; #416 asks that a run report the processor's name and version; #417
  asks that every profile in the repository be validated. Reviewing them led to Part 4.
- **Replies to Tal on tosca-specs#381 and #382** (I70, I71): a node filter is a declarative
  condition, so its wording and its keyname both stand, with the evaluation-order gap #381 points
  at offered as an issue of its own and the retitling of §8.6 supported as an editorial change.
  Both go to the next TC meeting.
- **Roberto met Tal and Damien in Rome on 12-10**: what came of it for these meetings,
  implementing files, `$if` and policies.

---

## Part 2 — The hosting capability — 20 min · **decision sought** · *I73, I68, N28* · [proposal](../profiles/community/tosca/docs/kubernetes-hosting-proposal.md)

N28 settled that a Kubernetes resource is placed on a capability carrying the credentials, not on
a node type. I73 asked whether that generalizes. Prototyping it against one implementation's
profiles found:

- **Credentials are read across a requirement 124 times, in six path forms**, every one beside an
  address read on the same path with a capability on the end. Reading the credentials from the
  capability the requirement bound covers the forms that 103 of the 124 use.
- **Three capability types already carry a credentials map of their own**: Kubernetes hosting, the
  runtime a machine advertises, and an OCI registry a publisher deposits into. They have drifted
  to two different entry schemas. The other four capabilities derived from `Container` are
  containment a consumer never authenticates to.
- **So a general hosting capability is an intermediate type**, between `Container` and the
  capabilities a consumer authenticates to, declaring the map with its keys open and each
  specialization narrowing them. It is free to insert while the technology column holds one
  hosting capability, and dearer with each technology profile that picks one.
- **The abstract column already has it**: `community.tosca.abstract.base` declares `Host` as the
  ability of a platform to host other nodes. `Hosting` is the better name in both columns, since
  `host: {type: Host}` gives one word to a requirement, a capability and its type. The credentials
  map belongs in the technology column only: at the abstract level a login is supplied intent,
  carried into the realization by a property mapping, and nothing reads it across a requirement.
- **The management address stays off the capability.** The orchestrator reads it, not a consumer;
  the address a consumer reaches a host by is an endpoint's, already a capability property; and a
  kubeconfig carries the cluster's address with the credential.

**Decision sought:** a general `Hosting` capability in `technology.base` declaring the credentials
map, with `KubernetesHosting` derived from it and `io.kubernetes`'s `cluster` requirement naming
it; `Host` renamed `Hosting` in the abstract base profile; which kinds `KubernetesHosting` admits,
`kubeconfig` alone or the list N19 settled for `ContainerPlatform`; whether the generator learns
the `cluster` mapping or the profile keeps a hand edit; and whether to enumerate more facts for a
hosting capability now or revise it as consumers arrive. The proposal's last question, what the
specification says about a mapped requirement whose target is substituted, goes to the TC.

---

## Part 3 — Implementing files for operations — 10 min · **input wanted** · *I43* · [proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md)

An interface operation declared in a profile can receive an implementation only through a derived
type, so an orchestrator has to publish a profile of its own to supply one. Implementing files
work for functions; extending them to operations is the other half of taking the implementations
out of `io.kubernetes`. Roberto is commenting on the proposal. Open with it: the derivation rule,
whether a type inherits an implementation refined on an ancestor, which a generic "apply the
manifest" on `Resource` needs; and supporting definitions scoped to the implementing file.

**Input wanted:** Roberto's comments, and whether the proposal is ready to go to the TC with
operations included.

---

## Part 4 — How a test case carries its context — 10 min · **input wanted** · *I74* · [proposal](../tests/structure-proposal.md)

A case in the test suite is a loose TOSCA file in a directory it shares with other cases, so a
processor has no archive to resolve an artifact or an import against: `tosca-validate` reports
every function-definition case's script as missing, which #418's placeholders cannot change.
Wrapping each case as a CSAR fails the many that are fragments, and nothing in the structure lets
a case be deployed, Levels 2 and 3. The proposal:

- **The specification's 149 examples leave the suite** for a collection of their own, where
  validating them serves tosca-specs#56: they illustrate the text, while a conformance case
  states an expectation about a processor.
- **One parametrized test replaces the 422 generated pytest files.** Each case's kind (snippet,
  profile, service, CSAR) and expected result are inferred from its content and its `-inv` name,
  with a short description only where a case differs from its default.
- **The runner builds each case's context in a temporary directory**, writing a `TOSCA.meta`
  only for a profile or service, so nothing is written into the shared directories and cases run
  in parallel.
- **Levels 2 and 3 run only for cases that declare them**, and only those cases become
  directories of their own; the wrapper gains `version` (#416), `outputs`, `deploy` and `delete`.
- **Known deviations are recorded per processor** and run as expected failures with reasons;
  support files and external profiles move to `tests/support/`; the community profiles become
  cases of their own, reported apart (#417).

**Input wanted:** whether this is the direction, Paul maintaining the suite and deciding its open
questions as the runner is built.

---

## Part 5 — A third mechanism for translating between levels — 10 min · **decision sought** · *I67* · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md#translating-between-levels-of-abstraction)

Carried from 12-09. The methodology names derivation and substitution; binding a requirement to a
capability is a third, already in use for placement and in *Two Dimensions*. The amendment is
marked in both documents, with a rule for choosing: derivation refines an identity, binding a
dependency, substitution a component. Part 2's hosting capability is binding at work.

**Decision sought:** whether the rule holds; on agreement the callouts are removed and the
decision recorded.

---

## Part 6 — Before the break — 5 min

- **What the `0.2` release carries**, and whether it waits for the hosting capability to be in the
  profiles and `io.kubernetes:1.37` to onboard against them.
- **Dropping `io.kubernetes:1.35`** once 1.37 is repointed.
- **January**: the date we resume, policies early in the year (I72), and Roberto's review of
  Tal's `io.krm`.

---

## If time permits

- **A type for public trust material (I65)**: both of us to bring a proposal around a concrete use
  case, from 12-02.
- **An `$if` function (I69)**: compare the two signatures and semantics and propose one for `core`,
  or to the TC as a built-in.
- **What a platform is designated to be (I57)**, **I44, the relationship kind**, **orchestrated
  credentials (I27, I41)** and **the artifact calling convention (I10)**.

---

**Decisions sought:** the hosting capability and its name (Part 2); the rule for choosing a
mechanism (Part 5).

**Input wanted:** implementing files for operations (Part 3); the test suite's structure
(Part 4); the `0.2` release and January (Part 6).

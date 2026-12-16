# TOSCA Community Meetings — History and Analysis

**Status:** Working summary, maintained by Chris
**Scope:** Synthesis of the weekly TOSCA Community meeting summaries
**Related documents:** [README](../profiles/community/tosca/README.md) · [prior-art](../profiles/community/tosca/docs/prior-art.md) · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md) · [decision-log](decision-log.md) · [open-issues](open-issues.md)

---

## About this record

This document summarizes the weekly TOSCA Community calls (Wednesdays). It is
derived from the per-meeting summaries. A few notes on the source material:

- Early meetings are referenced as **M0** (the first, kickoff meeting) onward,
  following the order of the summaries, which carry no explicit dates. Recent
  meetings are referenced by **actual date** where known — **2026-06-24** (M38),
  **2026-07-01** (M39), **2026-07-08**, and onward.
- Cadence is roughly weekly, with a holiday break around **M14–M15** and a
  return in January at **M16**. That places the kickoff in approximately
  **September 2025**.
- Three summaries are duplicate exports of the same meeting: **M1=M2**,
  **M5=M6**, **M36=M37**. So the ~39 summaries represent ~36 distinct meetings.

---

## The arc — five phases

### Phase 1 — Kickoff and Kubernetes focus (M0–M9)
Established the purpose: build community profiles to replace the normative types
removed in TOSCA 2.0 and make TOSCA usable across application domains. Work
centered on **Kubernetes/TOSCA integration** — the *Online Boutique*
microservices example, service meshes (Istio), and service discovery. Three
modeling philosophies emerged and would recur throughout the series:
- **Tal** — capability types representing Kubernetes resources (assemblages).
- **Chris** — granular node-type + substitution-mapping decomposition.
- **Roberto** — top-down abstraction (application / platform / data).

External collaborators joined: **Westminster** (Jay, Prachi — *Swarmchestrate*),
with **Stuttgart** (Marcel) referenced for EDMM/translation work.

### Phase 2 — Convergence on the abstraction (M10–M15)
Roberto's **three-node model (application / platform / data)** was adopted as the
organizing structure. The profile hierarchy took shape — **core / base /
abstract** — along with the "continuum" design pattern, the JSON
implementation-details convention, and a repository reorganization (profiles vs.
examples). Ended with the pre-holiday break.

### Phase 3 — January return: platform and data modeling (M16–M19)
First proposals for a **management endpoint + credential** (the thread that runs
to M38), **platform layering** (KubeVirt-on-Kubernetes; control-plane vs.
data-plane), and the **six abstract data node types** (at-rest, batch, streaming,
event, API, cache).

### Phase 4 — Deployment, tooling, and conventions (M20–M29)
Live deployment demos (K3s/KubeVirt, multi-flavor Kubernetes clusters, managed
EKS). Naming conventions; `technology`/`vendor`→`product` properties; credential
simplification to file references; abstraction-level **directory restructuring**;
JSON-env-var artifact I/O; relationship-type simplification; and translation
tooling (Redfish, OpenAPI→TOSCA).

### Phase 5 — Contribution, standardization, and release (M30–M39)
TOSCA 2.0 **errata (2.01)** list; `name` property; **Python/bash artifact types**;
function-signature standardization and **portability** (reference
implementations, JSON stdin/stdout protocol, WASM); contributing existing
profiles upstream; and **M38 (2026-06-24)**: the decision that
credential/management-address properties are **specific to each derived platform
type**, plus the **release-process** discussion.

**M39 (2026-07-01)** turned those threads into decisions: proceed with a PR
adding platform-specific connection properties (management address, credential
file, config/access file) to the abstract platform types (Chris); adopt the
**TOSCA v1.3 2-arg `in_range` signature** to ease v1.3→v2.0 upgrades (Roberto to
PR); and adopt a **simple release process** — a GitHub workflow packaging CSAR
artifacts, starting with a `0.1` release — while **keeping the flat directory
structure** (version subdirectories were considered and rejected). The community
also reviewed the new governance docs and agreed to move them to the repository
top level.

**2026-07-08** was an execution check-in. Roberto was out (medical appointment)
but expected to submit the `in_range` signature PR that day; Chris will add the
platform connection properties to the abstract platform types in the community
repo once it merges (sequencing the N8 work behind D8). For release, the
community will **adapt an existing, proven release workflow** (CSAR build +
signing) into the community repo and cut a **stable `0.1` of the core profile by
~2026-07-15**. A
new thrust opened: build **substituting templates that exercise the abstract
profiles**, starting with the (auto-generated) **Kubernetes** profile —
Westminster (Prachi, Jay) will incorporate the Kubernetes profiles and produce a
simple example template (Prachi and Jay meet 2026-07-13 on deployment; Chris to
help with implementation artifacts). Marcel reported his Netherlands dissertation
work is nearing a first paper draft (~a year to completion).

**2026-07-15** (Chris, Roberto). `in_range` / `in_range_strict` are merged, now
with a **timestamp** signature (Roberto). The community **release workflow** was
reviewed — GitHub Actions, tag-triggered (`v*`), packaging each
`community.tosca.*` profile into a signed CSAR via a `TOSCA.meta`-driven build
script (entry-definitions can point at plain TOSCA files, no service template
needed). On the **`0.1` scope (R5)**: ship **`core` + the five `abstract.*`
profiles (six files)**; the technology-specific profiles are held as not yet
mature. **Kubernetes (K6):** delete the hand-authored `technology.kubernetes`
and keep the **auto-generated** profile (more complete, from the OpenAPI),
relocating the manual profile's README into the community repo — Tal is building
a similar auto-generation by a different method, so multiple modeling approaches
stay open. **Core data types (D9):** add a standard library (email, URL, FQDN,
IPv4 with constraints) — Roberto to PR, and **`0.1` is held until it lands**.
Also: Chris to add the platform connection properties (management address) to the
abstract types (N8) for review next week; start a **GitHub discussion** on
profile organization (`community/tosca` vs `io.kubernetes` naming); and a noted
TOSCA gap — no standard way to describe an operation's **execution location** in
service templates.

**2026-09-02** (Chris, Roberto, Stefano), after a two-week break, and the first meeting to work
straight down the [abstract-profile proposal
document](https://github.com/oasis-open/tosca-community-contributions/blob/b8dc434/profiles/community/tosca/docs/abstract-profile-proposed-changes.md). It ran the
full hour and went through all eight of its proposals, agreeing five of them — 2.1, 2.3, 2.4,
2.6 and 2.7 — while 2.2 was already adopted, 2.5 came away reopened and 2.8 was taken
provisionally. Five decisions were recorded, which is a different five: **credentials** as a
reference data type with a per-type key vocabulary (D13, realizing D11); **one containment
requirement name**, `host`, everywhere, with the relationship-type collapse left open and a
warning against constraining capability and relationship both (N9); **never use a base
capability or relationship type directly** (N10), which came out of Roberto asking what a
property-free `Service` capability buys; **one interaction port on `Application`**, replacing
the same-type interactions declared on two of its children (N11); and **`SingleHostApplication`
→ `ServerApplication`** with `processes` dropped, Roberto proposing `implementation-details` as
where such a list would go if it returns (N12). **2.4 is the odd one of the five agreed:** it
carries no decision of its own, being the write-up of N8 from M39, so what 09-02 recorded from
it is the two items it put back in question. Reopened or newly raised: whether `mgmt-address`
should be a URL rather than a structured type (I28) — which reopens the 2026-06-24 resolution;
the container-platform credential vocabulary, agreed to be too Kubernetes-specific (I29);
whether `RelationalDatabase` is a derived type or a `technology` value (I30); an inventory of
storage constructs, Stefano to supply (I31); and orchestrated credentials, Tal's point from
discussion #281, which needs node types rather than a data type (I27). `cidr_block` on
`Network` was taken as-is and openly called provisional, with Roberto proposing `technology`
carry IPv4 / IPv6 / dual-stack instead (I2). Two process outcomes: the agreed changes go into
the **upstream profiles** rather than staying in the document (P6), and Chris expects to bring
an **OPAF/OPAS** participant into the meetings, that profile sitting at the same System View
level for the same vendor-neutrality reason (C4).

**2026-09-09** (Chris, Roberto), a two-person meeting — Damien and Stefano were expected and
neither joined — which decided the one item that was blocking work and postponed the rest rather
than settle them thinly. **The decision is A8: `core` becomes the standard library and the six
base capability and relationship types leave it** for `abstract.base`, with the technology column
declaring its own. The argument that carried it had not been made before, and it is about
interfaces. A relationship type can only be given an interface where the type is declared, so an
interface type for the base relationship types would have to be declared in `core`, putting
technology-specific operations in the profile every other profile imports. And the abstract
profiles cannot use relationship interfaces at all: substitution replaces a node's operations with
workflows on the substituting template, and that mechanism exists for nodes only, so an operation
on an abstract relationship has nothing that can implement it. One profile cannot hold relationship
types serving both columns. N13 had already removed the objection that the six must be shared, so
nothing remained requiring a single definition, and Roberto agreed.

Two questions came out of it. Roberto asked whether the `relationship_kind` metadata is inherited
by derived types (**I44**); it is not — §6.4.2 excludes `metadata` from derivation and §5.3.1 says
metadata may be ignored and should not affect runtime behavior — and the repository already shows
both consequences, `InteractsWith` carrying no kind and the vocabulary differing in case between
`core` and `abstract.base`. Posted as discussion
[#363](https://github.com/oasis-open/tosca-community-contributions/discussions/363). And Roberto raised the portability of `core` itself (**I43**): its
eight functions carry sixteen implementations and every one of them is typed as `Python`, so a
platform that executes custom functions as WebAssembly plugins has to edit the profile to adopt it. The directions raised were splitting
definitions from implementations, or asking TOSCA 2.1 for a profile that can carry alternative
implementations with the orchestrator selecting one — the same problem operations have, where the
choice between Bash, Python, Ansible and Terraform belongs to the orchestrator rather than to the
profile. Roberto to open a discussion.

Chris also walked the **orchestrated-credential** proposal (I27) end to end against a certificate
example, and placed the `Credential` capability type in the technology base profile, orchestration
happening in the technology column and reaching abstract nodes by attribute mapping; Roberto to
review. Everything else on the agenda — `mgmt-address`, the container-platform vocabulary,
`RelationalDatabase`, `control-host`, the three unratified drafts, the artifact calling convention
and the naming amendments — was held for a meeting with fuller attendance. **Chris stated a
target of releasing the `0.1` during September 2026** and announcing it to the community as a
usable deliverable.

**2026-09-16** (Chris, Roberto), the third two-person meeting running, on an agenda restructured into
three parts: what changed since 09-09, the decisions the `0.1` still waits on, and the outstanding
proposals. The first part was presented, and the second produced two decisions, both on the
release path. **N16: `mgmt-address` is a URL**, declared once on `Platform` as a URL type in
`core` with `SshUrl` and `HttpUrl` derived from it, each platform type narrowing the scheme;
Roberto had read the proposal and agreed. **N17: one hosting capability on `Platform`**, as
permissive as possible, with derived platform types restricting what they host rather than the
base differentiating it. The argument that carried it: a derived type cannot remove an inherited
capability, and a requirement cannot ask for a platform offering two capabilities at once, which
the O-PAS case of a component needing both compute and attached I/O runs into. Roberto supplied
the history, that three capabilities existed because three relationship types did, and Chris
recalled the NFV base types, which assumed every workload was a virtual machine and left
container-based functions with nothing to be placed on. `control-host` as a second requirement was
held for the following week.

The rest was discussion. On the relationship kind (I44), Roberto restated the proposal to give the
kind through `directives` on a requirement assignment; Chris's view was that the kind is a
matter of type design rather than template design, floating a wider vocabulary of kinds aligned
with UML's relationships and noting Tal's likely objection to putting that semantics in the
language. On function portability (I43), both agreed that a function can be refined only inside a
service template and that the positional refinement syntax cannot be implemented
(tosca-specs#376). Chris described separating implementations from function and operation
definitions, so that a profile could associate an implementation with a definition it does not
own; Roberto preferred a list of implementations per signature to repeated signatures. Both saw the
same need for operations, with implementations varying by the target platform's technology, by
the orchestrator and by the tooling, and Chris suggested that attaching implementations may be
the missing translation from Device View to Instance View, recalling work from the Stuttgart group
that overlaid alternative implementations on an existing model. On the calling convention (I10),
Roberto proposed a distinct `Bash` artifact type per convention for passing values, which Chris
welcomed. Chris said the `0.1` is close, with release planning for the next week or two;
Roberto asked whether to number it `0.1` or `0.1.0`, and Chris proposed semantic versioning, a
missing patch number read as zero, and no compatibility commitment before 1.0, to be confirmed with
more participants. Not reached: I29, I45, the `Bash` deletion, the drafted resolutions for I13,
I16(c) and I17, orchestrated credentials, and the §1.2.2 amendments.

**2026-09-23** (Chris, Roberto), the fourth two-person meeting running; Stefano and Damien were
kept away by university commitments. The meeting turned on the release. **R6: cut the `0.1` now**,
as published CSAR release artifacts, numbered `0.1`, which Roberto confirmed as the version string;
the workflow that builds the CSARs on a tag already exists. Two questions the `0.1` had been
waiting on were settled by deferring them rather than answering them. **D14: custom function
implementations and artifact types stay in `core` for the `0.1`**, until there is a strategy for
carrying alternative implementations (I43), which also means `Bash` is not deleted from `core` for
this release (I10). **N18: `AtRestData` becomes `StoredData`** (I45), a name drawn from the same
axis as `BatchData`, `StreamingData` and `EventData`, which classify data by how it is delivered.

The naming question closed in the other direction from where it started. Chris had drafted
amendments asking the specification to permit snake case; they are withdrawn, and the profiles
standardize on §1.2.2 as published, which is dash case (P7, D2). Roberto agreed. Chris
reported what had gone into the profiles since 09-16: `mgmt-address` as a URL, which now accepts a
DNS name as readily as an IP address, the two properties on `Network`, and `kubeconfig` among the
container platform's credential kinds. Both noted that a `key_schema` can be widened later without
breaking anything, which is what makes shipping a narrow credential vocabulary in the `0.1` safe.

Roberto will open a pull request adding a `to_lowercase` function to `core`, which Chris will
merge before the tag. Roberto also asked for the technology-specific profiles, which Chris
proposed as the deliverable after the `0.1`, and reported trouble with requirements in substitution
mappings; Chris offered to present a worked example next week, together with an error found in
the specification's use of the `UNBOUNDED` keyword. The names written into the profiles since
09-16 were approved: `Host`, `control-host`, `Socket`, `ssh_url_to_socket` and `socket_to_ssh_url`,
and `ssh_key` among the virtualization platform's credential kinds. What goes back to the
Kubernetes example is the workload question, whether a control node also hosts workloads, where
Chris wants the same abstract service template for the Online Boutique realized by two
profiles and two orchestrators. Chris also asked for a wider agenda
and more participation. **I29 was agreed as drafted** (N19): the container platform accepts
`[kubeconfig, token, x509_cert, x509_key]`, the SSH kinds stay on the server platform that hosts
it, and its `mgmt-address` admits `https`, `tcp` and `unix`. Roberto agreed to all three; the
profile change follows the `0.1`, since widening a `key_schema` breaks nothing. Not reached: I44,
and the drafted resolutions for I13, I16(c) and I17.


**2026-09-30** (Chris, Roberto), the fifth two-person meeting running, and the first with a
published release to report. Roberto had read the release notes and had no comments. The meeting
settled the two questions the release left open and left the third where it was.

**R7: the release is announced on three further channels.** Chris emails the TOSCA TC list and
links the release from the top-level README; Roberto posts to the OASIS TOSCA LinkedIn group,
which Chris asked for so that the announcement carries more than one name. Chris will also look
into whether people watching the repository can be notified. Nobody proposed another channel.
**P8: the version on `master` moves as soon as a release is cut.** All seven profiles go to `0.2`
now, including the technology profiles the `0.1` did not carry, which is what Roberto asked about
and accepted as consistent, and everything in the repository that imports them moves with them.
Chris will revisit it if keeping the set in step proves tedious, on the view that what matters is
being right by `1.0`.

I44 was discussed and not decided. Chris described treating the relationship kind as a derivation
rule, where a derived type that declares none takes its parent's, and said plainly that this is
inconsistent with what §5.3.1 and §6.4.2 say about metadata, but that nothing stops the community
adopting a convention for particular metadata keys. Roberto has not raised it with Tal. It stays
on the list, and may become a proposed change to the specification when spec work resumes.

The rest of the meeting was the substitution-mappings example Roberto asked for on 09-23. Chris
walked through the abstract service, the realization, the `[host, UNBOUNDED]` key with
`$relationship_index` giving one assignment to each counted agent, and the `implementation-details`
mechanism that carries the agent count across the boundary. Roberto raised no objection and
observed that requirement mappings are a very tricky part. Chris said he has yet to meet a case
the 2.0 grammar cannot express, apart from the §15.5 error he has filed (I51, tosca-specs#362),
where a lone mapping is presented as shorthand for consuming every assignment while the same form
elsewhere consumes one. Tal asked about requirement mappings on Discord and is to be pointed at
both the example and the issue.

Two items came out of the example. Roberto asked whether the requirement-count function proposed
in #372 would remove the need for the count in `implementation-details`; it would not on its own,
because the abstract node has no property to reflect a count into, so a **cluster or platform size
property** on the abstract type is what would reduce the mechanism to a plain property mapping
(I52, with I49). And the repository does not separate examples that use the community profiles
from other contributions, while where technology- or orchestrator-specific substituting templates
belong, in `profiles/` or in `examples/`, has been discussed before without a decision (I53).

What follows the release is Kubernetes examples: Chris to realize the Online Boutique with the
generated `io.kubernetes` profile, hoping for next week, beside Roberto's realization with Tal's
Kubernetes types, and Roberto noted the abstract Online Boutique template itself has to be brought
to the revised profiles. Roberto reported filing an issue against Puccini over the
refinement of keynames that are not mandatory, found while parsing the released CSARs, and noted
that the CSARs carry Python implementations his toolchain will not use, which is I43 seen from a
consumer.

**2026-10-07** (Chris, Roberto, Stefano), the first three-person meeting since 09-02. Stefano is
working through the Online Boutique with Tal and is analysing TOSCA repositories for his doctoral
work, on which a paper and its dataset are already published. Chris reported the week: the
profiles on `master` at `0.2`, the release announced on the TC list, LinkedIn and Discord, and
the agreement in #377 that a refinement need not repeat an inherited keyname.

**R8: the `0.2` is organized around the Online Boutique**, one abstract service realized with two
different Kubernetes profiles and orchestrators, to show the same topology deployed two ways.
Chris asked whether anything else should come first, and nobody proposed anything. Roberto
confirmed the approach and noted that the abstract example is out of date and lacks its
requirement to a platform. Chris had not finished his part of it, his week having gone to his own
release work.

**N22: `ContainerPlatform` gains a size, defaulting to 1** (I52). Roberto knew of no container
platform without one, so it belongs on `ContainerPlatform` rather than on `Platform`, and the
default lets a realization that does not need it ignore it. Chris will add it, update the
Kubernetes realizations that distribute placements across nodes, and look at Docker Swarm over
the next weeks, as an experiment in what the property looks like across implementations.

**N23: the credential kinds keep their spelling**, against the agenda's proposal. Chris argued
the case for leaving them: the kinds are values listed in a `$valid_values` clause rather than
names, §1.2.2 says nothing about values, and they are published in the `0.1`. Roberto would have
accepted either, there being no compatibility to keep before `1.0`, and Stefano preferred one
convention for everything over distinguishing names from values. Both found Tal's profiles mixed
on the point. No objection was raised to leaving them.

Where examples and substituting templates live (I53) was discussed without a decision. Roberto
suggested an `abstract` folder under `examples` and substituting templates grouped by
orchestrator, including standard ones for technologies such as Kubernetes microservices; Chris
suggested renaming `examples` to `services`, since what is there is a catalogue of services
meant to work, with `abstract` and `substitutions` beneath it. Roberto or Stefano are to put
proposals in a discussion or an email for comment. Not reached: the association proposal (I54),
one meaning one type (I1), I44, and whether Tal files the refinement erratum.

**2026-10-21** (Chris, Roberto). Roberto had hoped Tal would attend for the discussion-384 item.
Chris reported the two 10-07 decisions written into the `0.2` profile: `ContainerPlatform`'s
`size` (N22), so that a substitution reads the number of nodes from a property rather than from
`implementation-details`, and the credential kinds and address schemes of N19, which cover Docker,
Docker Compose and Docker Swarm as well as Kubernetes. Roberto is to look them over.

**`Endpoint` was discussed without a decision** (I56). Chris agreed with Roberto that `port` and
`target-port` are too technology-specific for an abstract profile, and that on `ServerApplication`
they are worse, having nothing beneath them in a substitution. He set out three options: remove
`Endpoint` and use the base `Service`; keep it without properties; or keep it with a URL that
says how the service is reached, as `mgmt-address` does on the platform types, so that the port
stays and only `target-port` moves to `implementation-details`. Roberto asked what the second
option adds over `Service`, and Chris agreed it adds nothing. Chris is to try the URL on Roberto's
latest Online Boutique, and Roberto will hold the template until `Endpoint` is decided and then
update it.

**The application node types were discussed as a first reading** (I58). Chris's argument was that
the types differ only in the host they expect, that the System View's application types describe
an application's architecture independent of its platform, and that placement could decide
whether a component is realized on a Kubernetes cluster or installed on a server, with that
choice driving the substitution. The types would then differ by the service they provide or
require. Roberto described it as moving the knowledge from the node type to the capability type,
more abstract and harder to see, and noted that the types are still distinct node types, each
adding a capability, a requirement or properties. Chris recalled the ONF Common Information Model,
which abstracted until everything was a thing, as the risk on the other side. On
`MicroServiceApplication`, which specializes nothing, Roberto explained it as a black box, an
application known only to be built from microservices, against `MicroService` as one node of an
exploded topology; Chris saw a use for it as a whole Helm chart or manifest, the whole Online
Boutique as one node, but no reason it should differ from `MicroService` unless what it exposes or
requires does. Roberto suggested taking the question to a GitHub discussion, where Tal is more
likely to respond.

**D16: the function implementations leave `core` for the `0.2`** (I9). Chris now agrees with Tal
that implementations do not belong in the most abstract profiles, so that each orchestrator adds
its own, and Roberto agreed. The signatures were not settled. Roberto asked whether they could go
too, or the artifact types with them, since in TOSCA 2.0 an implementation can be attached only
inside a service template (I55) and every template would have to repeat it; `JSON` and `YAML`
validate through `$validate_json` and `$validate_yaml`, which he would derive from `string` with
the validation added by an orchestrator-specific profile. Chris wants the signatures kept: a
function without one is a name nothing can be validated against, and the argument types are what
select among a function's several signatures. He would attach implementations to the profile once,
through an orchestrator-specific extension, rather than in every template, as Tal's own
implementation already does outside the standard, and he sees a separate copy of `core` per
orchestrator as inviting divergence. Chris is to write the mechanism up for discussion next time.

Roberto commented that the container-platform cluster example represents the cluster's structure
at the top level, three servers bound to the cluster, where his Online Boutique has a single
cluster node and leaves the servers to the substituting template. Chris said the example exists to
demonstrate the requirement mapping, agreed that the top level should stay abstract, and is to
look at it again (I59).

**2026-10-28** (Chris, Roberto), held at the usual European time and an hour later in the US, in
the one week between the two daylight saving changes. Chris will be travelling on 11-04, so that
meeting is cancelled and the next is 11-11.

**Implementing files were presented and well received** (I43). Roberto had read the proposal
beforehand and liked that the implementing file names the profile it implements, so the abstract
profile stays the same, where Tal's form in #384 had the reference the other way. Chris stressed
that the rules must allow nothing but implementations: no new types and no new functions, or an
implementing file could change the contract a consumer relies on without the consumer knowing.
Two details came up that the proposal does not yet address. An implementation may need supporting
definitions, such as a helper function, which Chris and Roberto agreed would be scoped to the
implementing file and visible nowhere else. And whether the file needs a profile name of its own:
Chris saw versioning the implementation separately from the implemented profile as the only
reason, and suggested an implementing file should not be importable. Roberto suggested instead a
top-level keyname in the form of `profile`, naming the implementation, with the implemented
profile imported as usual; Chris preferred `implements`, since reusing imports invites importing
several profiles, and Roberto called it a detail, the concept being clear. They agreed that a
function may carry an implementation at the function level, applying to every signature, and that
an implementation on a signature overrides it. Chris will prototype it after next week, Roberto
is to point Tal at the document, and it would then go to the TC as a language extension, which
an orchestrator may implement in the meantime.

**The `url` form of `Endpoint` was shown in the Online Boutique** (I56). Chris noted that the host
is not known before deployment, but the scheme and port still say how a service is reached, and
the container port a Kubernetes realization needs travels in `implementation-details`, as the
example's inputs file shows. Roberto had no strong preference between the `url` and removing
`Endpoint`, and found the `url` more general, not tied to Kubernetes.

**N24: the application node types are distinguished by what an application does, not by the
platform it runs on** (I58). Chris argued that placement comes first, and that the same abstract
node realized on a cluster or installed on a server needs different implementations, so the
platform belongs to placement and substitution rather than to the type. The one distinction that
the models so far need is an application that provides a service across the network, a
`ServiceApplication` whose `Endpoint` carries the `url`; Roberto described it as a long-running
process exposing a service. Roberto asked whether `Application` is worth keeping if
`ServiceApplication` is its only child, and whether `MicroService`, `MicroServiceApplication` and
`ServiceApplication` should sit side by side under it; he suggested `ServerlessApplication` could
derive from `ServiceApplication`, as a service on a different kind of platform. He questioned
whether a cron job or a batch job belongs in a topology at all, rather than being an operation
or an implementation detail, and noted that a daemon collecting metrics or logs exposes no
endpoint. The compromise was to keep `Application`, add `ServiceApplication` beneath it, and add
other derived types only as use cases call for them. Chris also raised whether the base
capability should still be called `Service`, since the word suggests a network, and suggested
looking at how Kubernetes classifies its workloads. Chris will simplify the proposal.

Chris hopes the OPAF TOSCA profile for process control systems will take the community profiles
as its starting point once the O-PAS draft standard's approval completes, which would bring new
kinds of application and, he hopes, a participant from OPAF (C4). He also suggested asking whether
network functions, classified by what they provide rather than whether they run on virtual
machines or containers, would change the hierarchy.

**2026-11-11** (Chris, Roberto), given to the six discussions Roberto opened between 11-02 and
11-06, most of them found by running the community examples and profiles through Puccini. Chris
welcomed having two implementations read the same templates.

**Reverting A8 was discussed without a decision** (I60, #391). Roberto's case is a template in
which only one abstract node is substituted and the nodes related to it are not, as in the cluster
example, where only the cluster is substituted: the mapped requirement then ends on a node with no
compatible capability type, and Puccini rejects the template. Chris's case is that the model
continuum has every abstract node substituted, so a mapped requirement reaches the capability the
target's realization maps, which is the only use capability mappings have, and his implementation
follows them down until it finds a compatible one; keeping the base types out of `core` enforces
that pattern. Roberto agreed it is good practice and was unsure it should be enforced; Chris added
that the types were in `core` in the first place to encourage the three relationship kinds across
all profiles, an argument for putting them back. Chris is to check what reverting would mean for
his implementation and to seek other views, from Tal and from Calin, and the decision is for
11-18. Both agreed the cluster example puts an implementation detail at the top level: the
abstract template should hold one cluster node, and a single substituting template should create
its nodes from the platform's `size`, one control node and a counted set of workers (I59).

**The specification questions go to a TC meeting** (I61, #387, #390). Chris agreed that the cluster
example's requirement mapping is not in the specification, and that the specification cannot
express what it does: whether a requirement's assignments all go to one target or are distributed
across the representations of a counted template. Roberto would accept extending the specification
with the example's form. Chris will extend tosca-specs#362 or file a new issue. On the TOSCA Path
grammar, Chris agreed with Roberto and added a second defect: a path that names no index should
mean all relationships rather than the first, as 2.0 already changed an unstated `count_range` to
`[0, UNBOUNDED]`. Roberto also asked whether a `$get_property` over `ALL` needs its result wrapped
in a list; Chris holds that it returns a list already, and noted that his implementation returns a
single value where a requirement's `count_range` is `[1, 1]` even without `ALL`, which the
specification does not say either. Chris plans a TC meeting before the end of the year to take up
errata, and leans towards publishing them against 2.0 rather than issuing a new version, unless the
implementation binding proposal, which is new function, makes it a 2.1. Roberto, not an OASIS
member, may attend as an observer.

**The `implementation-details` pattern decodes into a node template** (I62, #388). Both agreed
`value` on an input is not allowed by §9.8 and that the simplest correction is Roberto's first
alternative, decoding the details in a node template of the substituting template. Chris also sees
no reason for the restriction, citing an identifier allocated once per service and an operation
input fixed by a derived type, and wants the TC to revisit it.

**D17: `Bash` leaves `core`** (I10, #389). Both agreed, the conflict with `technology.base` and
D16 together arguing for it. Roberto is to submit the pull request. `Python` waits for 11-18:
Chris's own profiles import community `core` and use its function implementations, so he will
prepare for their removal first.

**N25: `ContainerPlatform`'s credentials accept `ca_bundle`** (#392). Roberto needed it for a
platform with a self-signed certificate, and chose `credentials` over a new property as the more
reasonable place, though a CA bundle is not strictly a credential. He will include it in the same
pull request. He also pointed out that the credential kinds, as map keys, would read better in
dash case; Chris noted that the specification's naming rules cover names rather than the keys and
values of a map, but that treating map keys like property names is the more consistent practice,
as with the `relationship-kind` metadata key, and will change them unless his own profiles make
that costly (I64, reopening N23).

The application types proposal moves to 11-18.

**2026-11-18** (Chris, Roberto), a short meeting that settled all four items held over from 11-11.

**A8 stands** (I60, #391). Chris set out what reverting would cost: his technology and device view
profiles associate interfaces with the base relationship types, and the interface type differs by
kind, because an association orders neither end, so the pre-configure and post-configure steps that
a dependency or a containment interface carries mean nothing for one. Reverting would move that
declaration onto each of the twenty to twenty-five derived relationship types, to be remembered
again for every new one. Roberto: *"absolutely, it's not a blocker, we can keep the things as they
are today, so we can accept the decision we already made."* He would still like other opinions, and
no one else has spoken. Chris named the more elegant alternative for a future revisit: derive his
own three from the community types rather than declare them, which would require namespace prefixes,
since his `core` imports community `core` without one precisely so the two read alike. I60 is
closed.

**D18: `Python` and the function implementations leave `core`** (I10, D16, #389). Chris had asked on
11-11 to prepare his profiles first, and reported that nothing of his calls `core`'s functions yet,
so removing the artifact type and losing the implementations costs him nothing for now. Roberto
recalled the Kubernetes scripts deriving environment variable names with `to_uppercase`; Chris
placed that in the Online Boutique rather than in anything he currently runs. Removal buys him the
time to restore the functionality without implementations in `core`.

**N26: the credential kinds are respelled in dash case** (I64, reopening N23). A breaking change,
which Chris accepted on the ground that few people use these types yet, and his artifact processors
can accept both spellings while the profiles move. Roberto has only templates to change. Agreed for
consistency with every other name in the profiles.

**N27: one `ServiceApplication`** (I58, I56). The application profile keeps `Application` and
`Service` and adds a single derived type advertising an `Endpoint` rather than the generic `Service`
capability; `MicroServiceApplication`, `MicroService`, `ServerApplication` and
`ServerlessApplication` go. Roberto confirmed `MicroService` and `MicroServiceApplication` differ
only in the capability they expose, and that whether an application is one black box or a topology
of microservices is a question of substitution rather than of type: two substituting templates can
realize the same abstract node, one creating several node templates of the same type and relating
them, the other hiding the structure. Placement is decided first and drives the selection. Roberto
raised a batch application, something that runs at intervals and writes a file or feeds a Kafka
topic, as a type that might be genuinely different; Chris put the test as whether it takes part in a
topology or is an implementation mechanism, which would show up as different capabilities,
requirements and properties, and both agreed to wait for a use case. Types will be re-added as use
cases motivate them. I58 and I56 are closed.

**R9: the `0.2` carries this.** Chris proposed that the application change together with the
artifact type removals is enough to justify the release, and that it moves the group's attention to
application-level modelling, where little work has been done, rather than to platforms.

**I65, new: a `value` on the credential reference.** Roberto asked whether `CredentialRef`, which
carries a `name` and a `file`, should also carry a value. The Puccini Kubernetes profile wants the
CA bundle and the certificate as separate values, which he can extract from a `kubeconfig` but then
has nowhere to put, and he does not want to write them to temporary files in the orchestrator's
environment. Chris's objection is that the model is what tooling inspects in order to make
orchestration decisions, so the current credential types deliberately keep no secret in the model or
the representation graph; he suggested a derived type used in a technology profile, reached by the
refinement rules, rather than a change to the abstract type, and noted that he keeps the credentials
themselves and the authority that certifies them in separate data types, so a CA bundle may not
belong in this structure at all. Roberto to write it up.

**Roberto takes the implementation.** By email after the meeting he offered to carry all three profile changes, the `Python` removal, dash case and the application types, in one pull request, being in the middle of revisiting his service templates and preferring to adapt them to the new types in one pass. Chris agreed.

Next week is Thanksgiving in the US. Wednesday is a working day and the meeting stands unless Chris
says otherwise, with the application changes implemented by then if possible.

**2026-12-02** (Chris, Roberto), after the Thanksgiving week cancelled 11-25. Parts 4 and 5 of the
agenda, binding as a third mechanism (I67) and supporting definitions in implementing files (I43),
were not reached.

Chris reported what had happened since 11-18. #398, #400 and #401 had carried out the 11-18
decisions. Removing `core`'s function implementations meant his orchestrator needed them from
elsewhere, so it now implements implementing files: a file naming `community.tosca.core` with
`implements` has its implementations attached to `core`'s signatures when it is onboarded, by
configuration only and not by import, as #403 amended the proposal. It covers functions, not yet
operations. The `Python` artifact type lives in his own core profile, beside functions of his own
that `core` lacks, among them an `$if` taking a boolean and two values; Roberto noted Puccini has an
`$if` with much the same signature, and both suggested comparing the two for `core` or for a
built-in (I69). Chris also mentioned the templated type `<T>` his implementation uses in function
signatures, to avoid a signature per type, as something the language may need. The Kubernetes
profiles are regenerated with `any2tosca`, now open source on PyPI, which replaces the earlier
OpenAPI converter and produced `io.kubernetes:1.37` beside 1.35; Chris would keep to the latest
Kubernetes version. `tosca-core`, the parser and validator extracted from his orchestrator, is open
source on PyPI and validates TOSCA 1.3 and 2.0, implementing files included, so differences between
implementations can be found with it. Paul Jordan is back on the test suite, with `tosca-core`;
the aim is a suite that both Chris's orchestrator and Puccini pass, or whose differences are
explained. Asked about joining the TC, Roberto said his company is concentrating on a generative AI
platform for the software lifecycle, and he will ask again next year, or consider an individual
membership.

**Trust material gets a type of its own, where it lives still open** (I65, #399). Chris would
separate the secret material from what certifies it, two data types, rather than extend or derive
from `CredentialRef`; Roberto agreed it is cleaner. Asked whether the new type belongs in `core`,
Chris was unsure: his own profiles declare certificate authorities, enrolment relationships whose
implementation the authority provides, and validation, but only in technology and device views, and
a type belongs in `core` only if the abstract profiles need it. Both are to bring proposals, and to
decide around a concrete use case.

**Reorganizing by orchestrator waits on a prototype** (I53, I66, I68, #402). Chris welcomed the
proposed structure and would spend little more time on the TOSCA 1.0 and 1.3 examples, but asked
why substitutions should be orchestrator-specific. Roberto's answer is the implementations: a
profile could be shared, but Puccini supplies WebAssembly where another orchestrator supplies
scripts, and a substituting template needs artifacts. Chris proposed keeping the community profiles
free of implementations, defining types only, with each orchestrator building them in or supplying
an implementing file, and will prototype it on `io.kubernetes`: remove its implementations into an
implementing file, which needs implementing files for operations, and resolve the two types its
`cluster` requirement names (I68), by dropping the requirement, which the design patterns argue
against, by making it a generic container, or by a capability in the technology base for whatever
can host Kubernetes resources. If it works, the community keeps alternatives side by side rather
than a directory per orchestrator, with READMEs recording which orchestrators have tested each.
Roberto: *"It's the best approach if we are able to achieve it."* Chris will also try validating
the Puccini profiles and substitutions with his validator. Roberto asked whether the technology
level needs the abstract split between platforms and applications; Chris keeps Kubernetes
application types (`io.kubernetes`) apart from the profiles that deploy clusters, and organizes
profiles by the domain name of the technology rather than under base, technology or vendor
directories, which makes them easy to find from their names.

Roberto pointed to Tal's work on policies combining Rego with TOSCA, able to call TOSCA functions
from its rules and is documented on Tal's own pages; Chris recalled a post of it in the tosca-specs
repository, though none was found there afterwards. Chris suggested taking it up next week, policies
being the part of TOSCA most in need of work.

**2026-12-09** (Chris, Roberto, and Jay DesLauriers of the University of Westminster, who intends
to attend regularly from now on). Jay's *Swarmchestrate* project wraps up early in 2027 and runs a
dialect of TOSCA 1.3 with some 2.0 in it; he is adopting 2.0 proper for one or two use cases and
will try the community profiles against his own orchestrator, whose implementations are Python
functions, referenced directly or through a drop-in module. Chris set out the model continuum for
his benefit, the 0.1 release and the 0.2 in progress, and the paper he is writing with Roberto,
Damien Palacio and Oliver Kopp on these levels of abstraction and what infrastructure as code
gains from them. The community has two Kubernetes profiles before it: `io.kubernetes`, generated
from the Kubernetes OpenAPI specification with `any2tosca` and then post-processed by hand, since
Kubernetes expresses through labels what TOSCA expresses as relationships; and Tal's `io.krm`,
which models the resource model largely as capability types. Roberto is to review `io.krm` in a
later meeting. Chris restated why he is against a directory per orchestrator: a profile should be
standard TOSCA that any compliant parser validates, and that one orchestrator can run it is an
artifact of someone having written implementations for it, which belongs apart from the profile.

Since 12-02: Paul Jordan's test suite now runs in GitHub Codespaces against `tosca-core`, so
nothing has to be installed locally, and an error-mapping fault that had made the wrapper report
incorrect results is fixed; coverage is around half to three fifths of the specification, and he
expects to finish the suite over the next couple of months. Tal's two issues on node filters are
tracked as I70 and I71 for the TC, Chris disagreeing with both. Roberto meets Tal and Damien in
Rome on 12-10 and will ask Tal to join these meetings, where his implementation bears on
implementing files, the `$if` function and policies.

**A capability answers I68, and the name is settled** (N28). Chris laid out why `io.kubernetes`
does not validate as published: every resource requires a cluster by a capability and a node type
that came from his own profiles, which the community never defined, and the Ubicity implementation
reads the kubeconfig credentials across that requirement so its artifacts can reach the cluster.
What a replacement has to cover is that clusters may be realized in many ways, that it should not
assume a particular node type for modeling one, that the credentials must be reachable, and that
placement decided at the abstract level must propagate through substitution mappings in the
ordinary way. The answer agreed is a capability type alone in `technology.base`, derived from
`Container`, carrying the credentials as properties, with the `cluster` requirement naming the
capability and leaving the node type out, so the credentials are read from the capability
directly. Roberto: *"I like very much the fact that we are putting the credentials into the
capability... this can help in avoiding the proliferation of different node types."* On the name,
`Kubernetes` alone does not say whether the service, the cluster or the capability is meant, so
the capability is `KubernetesHosting`.

**The same argument may generalize** (I73). Roberto asked whether the control plane's address
belongs on the capability beside the credentials, since reaching a cluster needs both. For
Kubernetes the kubeconfig happens to carry the address, which Chris called cheating a little, and
he took the question further: if a hosting capability carries the credentials, then a server
platform's SSH login is the same case rather than a special one, and `mgmt-address` can leave the
platform node type as well. Both agreed the shape is a general hosting capability carrying both,
with `KubernetesHosting` a specialization of it, each specialization narrowing the credential
kinds it accepts. Chris will update the proposal, prototype it against his own profiles to find
what gets in the way, and bring it back on 12-16.

**Implementing files for operations did not advance** (I43). Chris showed the configured form
working for functions, a file naming `community.tosca.core` with `implements` that restates each
function with an implementation and nothing else, and explained why the language needs it: an
interface operation declared in a profile can only receive an implementation through a derived
type, so a consumer has to publish a profile of its own to supply one, when implementations belong
at the instance level of the continuum. Extending it to operations is the second half of getting
`io.kubernetes` free of implementations, and neither had worked through it. Roberto has started
the proposal and will comment on 12-16; Chris may prototype before then. Asked how each
orchestrator implements things, the three paradigms are an artifact type per technology with a
processor behind it, as Ubicity does for Bash, Python, Ansible and Terraform; WebAssembly almost
throughout, as Tal's Cotaloon does; and Python packages, as Swarmchestrate does. Chris: *"one is
just a proof case, two is alternatives, and three becomes a pattern."*

**Policies wait for 2027** (I72). Chris pointed to the two dozen issues and discussions now
labelled across both repositories, and both put the work early in 2027, the language standing to
gain more from policy support than from anything else on the list. Roberto will read through them
and is trying to bring Tal into it.

One more meeting on 12-16, aiming to wrap up the `io.kubernetes` work, and then a break until
January.

**2026-12-16** (Chris, Roberto, and Calin Curescu, who joined to say hello before the year ended;
Jay sent apologies, moving house). Roberto reported on meeting Tal and Damien in Rome on 12-10. They
talked about the project Roberto's team runs on Puccini and Floria, and Tal explained his view of
what cloud native means, that TOSCA is a strong language with limits, event handling among them.
On the proposals made in these meetings, Tal said the place to discuss them is the TC, and he will
take part when its meetings resume.

**Puccini's `$if` is a selector** (I69). Roberto showed it: rather than a boolean and two
outcomes, it evaluates an expression and picks the result from a map of values to expressions,
more like a switch. Chris thought it useful alongside a two-way `$if`, perhaps under a name such
as `case` or `switch`, and asked what happens when several entries match, since a map is
unordered. Roberto shared the public description of Puccini's built-in profile, and suggested
`$now`, now in `core`, and an in-range function as candidates for built-in functions; Chris
agreed several could be.

**Operations leave the community profiles with their implementations** (D19, I43). Chris recapped
the implementing file for Calin, then put the change since the last version of the proposal: an
implementing file attaches a whole interface to the implemented profile's node types, not only
implementations, because a different implementation may need different inputs and outputs and a
different way of passing them. A Terraform implementation, for one, has to carry the name of a
state file it generates as an input a common profile would never declare. A node type left
without an interface is then as if none was declared. Roberto agreed. Calin welcomed it as keeping
templates and profiles free of artifact paths, and took it a step further: since 2.0 removed the
implied orchestration that artifacts once carried, nothing warrants an artifact type in the base
profiles either, only in the implementing ones, which Tal has also asked for. Chris added that it
ends the argument over how a script receives its inputs and returns its outputs, which the
community could never have agreed on. Asked how an implementation gets its data, Chris pointed to
expressions in the node type that read across a mandatory requirement, whose target is
guaranteed, or across an optional one into an optional input. Chris will implement implementing
files for operations over the holidays and aims to show the whole chain early in January: a
Kubernetes profile free of implementations, placed through the hosting capability, deploying the
Online Boutique example.

That led Calin and Chris to `default`. Chris believes 2.0 is wrong to allow a default only on a
required property: a default that is itself an expression, such as a `$get_input` of an optional
input, need not yield a value, so the value stays optional. Roberto noted that the community
examples already give optional properties defaults. Chris counts some three dozen errata by now,
which he hopes the TC can agree in the first quarter of 2027 and publish as an errata version of
2.0; Roberto's TOSCA Path findings are among them.

**The hosting capability is adopted, in `technology.base`** (N29, I73). Chris walked Calin through
the change in #420: the kubeconfig moves from a cluster node type, which assumed a profile that
models clusters, to the `KubernetesHosting` capability, whose credentials map admits only
`kubeconfig`; the `cluster` requirement names the capability and no node type; and the general
`Hosting` capability, Roberto's suggestion of 12-09, declares the credentials map that
`KubernetesHosting` narrows, so a server's SSH login is the same case. Chris: what is invariant to
the contract between two nodes belongs in the capabilities and relationships, and what is
technology-specific in node types wrapped around them. Calin read it the same way, that the
representation graph is made of the relationships and capabilities, and Chris tied it to
substitution: the topology encoded by binding requirements to capabilities is what substitution
keeps, the connections moving into the substituting template (I67). Roberto agreed to the design
and asked whether `KubernetesHosting` belongs in a Kubernetes technology profile of its own rather
than in the base. Chris kept it in the base, which holds the definitions every technology
realization can use: a community Kubernetes profile would imply one recommended way of providing
Kubernetes, and the capability says nothing beyond a kubeconfig existing somewhere. Renaming the
abstract `Host` to `Hosting` was raised but not settled.

Paul Jordan's test suite now has a Puccini wrapper, so it validates against two implementations,
and running it has found issues both in validators and in test cases, which Chris would take up in
separate meetings (I74). The suite has consumers waiting: the Open Process Automation Forum is
adopting TOSCA for orchestration, and wants a published suite that an implementation can pass to
show it complies.

**2027.** The meetings resume in January. Chris intends to alternate community meetings with TC
language meetings rather than add meetings, at a frequency to be set by how much errata work the
issues in the specification repository hold once triaged; Calin is fine with the time slot. Chris
will propose a cadence by email (I75).

*This narrative skips 2026-07-22, 2026-08-05 and 2026-08-12, whose decisions are recorded in
[decision-log.md](decision-log.md) (A7, D10–D12, I26) but were never written up here.*

---

## Cross-cutting themes

| Theme | Evolution across the series |
|-------|------------------------------|
| **Modeling philosophy** | Minimal types + property-based substitution vs. more derived types — the recurring tension. Resolved pragmatically per case; Roberto's top-down abstraction became the backbone. |
| **Credentials / mgmt-address** | ~6-month arc: endpoint capability + credential type (M16) → simplification to file references (M21–M22) → platform-specific, not base-harmonized (M38). **2026-09-16:** `mgmt-address` a URL, declared once on `Platform` and narrowed per type (N16). |
| **Platform layering** | Server → virtualization → container; KubeVirt/Kubernetes; control-plane vs. data-plane; `kind`/`product` properties to drive substitution; managed clusters lose topology info. **2026-09-16:** one hosting capability on `Platform`, restricted by derived types (N17). |
| **Artifacts & functions** | Bash/Python artifact types; JSON env-var I/O; standardize on a single-module / matching-name / single-arg approach; community impls as reference implementations + JSON stdin/stdout protocol; `integrations/` directory. **2026-09-09:** the portability problem restated as a profile problem — `core` names a `Python` implementation per function, so an orchestrator that runs functions another way must fork the profile (I43). **2026-09-16:** implementations vary by target platform, orchestrator and tooling; separating them from definitions discussed as a language extension; a `Bash` type per calling convention proposed. |
| **Spec gaps → errata** | Implementation surfaced TOSCA 2.0 gaps: metadata support, property refinement in data types, artifact-type-mandatory ambiguity, substitution-mapping limits, a proposed `type-of-node` function — feeding a 2.01 errata effort and resumed TC language meetings. |
| **Tooling** | Puccini (TOSCA 2.0 support), OpenAPI→TOSCA generators, Redfish/AnyTOSCA and Ansible translators, visualization (Winery, Inria CloudNet, Mermaid). |
| **Release process** | Surfaced at M38; at **M39** adopted a simple process — a GitHub workflow packaging CSAR artifacts and a `0.1` release, flat directory structure (version subdirectories rejected). **2026-07-08:** adapt an existing, proven release workflow into the community repo; target a stable `0.1` of core by ~2026-07-15. **2026-07-15:** workflow reviewed and in place; `0.1` scoped to `core` + five `abstract.*` (technology profiles held), and held until the new core data types (D9) land. **2026-09-09:** no longer waiting on a design decision, only on the edits; target **September 2026**. **2026-09-16:** close; semantic versioning proposed, with no compatibility commitment before 1.0. |

---

## Participants and roles

- **Chris (coordinator)** — organizes the meetings; produces most implementations and
  demos; carries the large majority of action items.
- **Roberto** — principal co-designer: top-down abstraction, data node types,
  relationship-type simplification, repo reorganization, `inRange` functions,
  most pull requests.
- **Tal** — Kubernetes/TOSCA integration, Puccini, capability-type modeling,
  OpenAPI→TOSCA generation, Floria/WASM, portability advocacy.
- **Calin** — specification expertise; errata, artifact-type questions, TC
  coordination.
- **Marcel (Stuttgart)** — EDMM, Ansible/Terraform translation, node-placement
  scenarios, the system/admin/device-view organizing principle.
- **Angelo / Domenico** — abstraction simplification, Kubernetes cluster
  provisioning, ingress.
- **Jay DesLauriers & Prachi (Westminster)** — *Swarmchestrate*; OpenAPI→TOSCA tooling. Jay
  returned on 2026-12-09, adopting TOSCA 2.0 for the project's final use cases and intending to
  attend regularly.
- **Stefano** — infrastructure reverse-engineering and visualization; CloudNet
  tools; an analysis of TOSCA repositories, with Tal. **Mohamed (Telefonica)**, **Paul Jordan** (spec test cases) — newer
  / peripheral contributors.

---

## Recurring patterns

- The series is **implementation-driven**: nearly every design decision was
  validated by building it (Online Boutique, K8s cluster deployment, multi-cloud
  service templates), and most open spec issues were discovered that way.
- After the completion of TOSCA v2, the community's stated posture is
  **adoption over new functionality** — profiles, examples, and tooling rather
  than language changes (with errata handled separately).
- The **abstract-profile credential/mgmt-address work** that culminated at M38 is
  documented in detail in
  [abstract-profile-proposed-changes.md](https://github.com/oasis-open/tosca-community-contributions/blob/b8dc434/profiles/community/tosca/docs/abstract-profile-proposed-changes.md).
- Process observations (e.g. contribution-load distribution) are tracked as
  action items in [open-issues.md](open-issues.md).

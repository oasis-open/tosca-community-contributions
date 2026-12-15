# What a Kubernetes Resource Is Placed On

*Drafted with an AI assistant (Claude); reviewed and submitted by Chris Lauwers.*

**Status:** Proposal — for discussion. Tracked as I68. Prototyped and deployed; see *Evidence*.
**Audience:** TOSCA Community.
**Purpose:** Say which community type a Kubernetes resource is placed on, so that `io.kubernetes`
can be onboarded by any orchestrator and its resources can reach the cluster they are created in.

**Related documents:** [technology base profile](../technology/base/profile.yaml) — where the
capability would go · [io.kubernetes:1.37 core](../../../io/kubernetes/1.37/core.yaml) — the
`Resource` type and its `cluster` requirement · [design-patterns](design-patterns.md) — N10 and
*One Port, Many Consumers* · [kubernetes-modeling](kubernetes-modeling.md) ·
[decision-log](../../../../governance/decision-log.md)

---

## Where the question arises

`io.kubernetes` is generated from the Kubernetes OpenAPI specification, and every resource type in
it derives from one base type, `Resource`. That type declares where a resource is placed:

```yaml
requirements:
- cluster:
    capability: base:Kubernetes
    node: base:KubernetesCluster
    relationship: base:ContainedBy
    count_range: [1, 1]
interfaces:
  standard:
    inputs:
      kubeconfig: {$get_attribute: [SELF, RELATIONSHIP, cluster, TARGET, kubeconfig]}
      context:
        type: string
        required: false
      metadata: {$get_property: [SELF, metadata]}
```

`community.tosca.technology.base` defines `ContainedBy`, which the same requirement names, but
neither `Kubernetes` nor `KubernetesCluster`. The two names do not resolve, so the profile cannot
be onboarded as it stands, and regenerating it changes nothing: 1.37 asks for the same two as 1.35.
What a Kubernetes resource is placed on is a cluster, whoever deploys it, and the community has
never said which of its own types represents one.

Two things are therefore missing, not one: a name that resolves, and somewhere for the credential
to be read from. The `kubeconfig` input above reads an attribute of the target that the community
types do not declare, and `context`, which selects which entry of a kubeconfig to use, is an input
nothing assigns.

## The case it must cover

- **A resource must authenticate to the cluster it is placed on.** Nothing can be realized without
  the kubeconfig, token or client certificate, so that fact has to be readable across the `cluster`
  requirement, in a type, before any template exists.
- **The cluster may be realized in any number of ways.** A provider may manage it, the same
  service may install it, or it may be running already and a template may only reference it. The
  community cannot enumerate the ways, and a realization should not have to derive from a community
  type to qualify.
- **The resources are often not placed directly.** They commonly sit inside an application's
  substituting template, with their `cluster` requirements mapped up to the application node's own
  requirement, which the outer service binds to a platform. Whatever carries the credential has to
  work when the requirement is mapped, not only when it is assigned.

## The proposal

**One capability type in `technology.base`, carrying what a consumer reads across the requirement,
named by a requirement that leaves the node type out.**

1. **The capability.** `technology.base` gains one capability type derived from `Container`,
   meaning the ability to host Kubernetes resources. N10 requires a profile to derive a named type
   rather than use `Container` directly.
2. **It carries what a consumer reads across the requirement.** The type declares the kind-keyed
   map of `CredentialRef` that `core` already defines, with the `kubeconfig` entry, and the version
   of the API the hosting serves. Each is a property, so a template can supply the kubeconfig and
   pin the version of a cluster that is already running, while the reflected attributes carry what
   a realization produced or discovered. The list is not a matter of convenience: a fact a consumer
   needs and the capability omits is unreachable, because a requirement naming no node type leaves
   nothing to read it from.
3. **The requirement names the capability alone.** `Resource.cluster` asks for that capability and
   `base:ContainedBy`, which `Container` already admits, and drops `node:`.
4. **The resource reads through the capability.** `kubeconfig` becomes the `file` of the
   `kubeconfig` entry and `context` its `name`, which is what `CredentialRef.name` is for: selecting
   the entry inside a file that holds several.
5. **A cluster qualifies by advertising the capability.** Nothing derives from a community node
   type.

```yaml
# community.tosca.technology.base
capability_types:
  KubernetesHosting:
    description: >-
      The ability to host Kubernetes resources: the cluster an API object is created
      in, however that cluster came to exist.
    derived_from: Container
    properties:
      credentials:
        description: >-
          How a consumer authenticates to this cluster's API, keyed by credential
          kind. The `kubeconfig` entry names the file, and its `name` selects a
          context within it where the file holds more than one. Populated once the
          cluster is serving, or assigned for a cluster already running.
        type: map
        required: false
        key_schema:
          type: string
          validation: {$valid_values: [$value, [kubeconfig]]}
        entry_schema:
          type: CredentialRef
      version:
        description: >-
          The Kubernetes version the advertised hosting serves. Left unset, the
          realization serves whatever version it has or discovers and the reflected
          attribute carries the one actually served; assigned, the realization must
          serve that version. A consumer reads it to decide what the API it is about
          to use supports.
        type: string
        required: false
```

```yaml
# io.kubernetes, on Resource
requirements:
- cluster:
    capability: base:KubernetesHosting
    relationship: base:ContainedBy
    count_range: [1, 1]
interfaces:
  standard:
    inputs:
      kubeconfig:
        $get_attribute: [SELF, RELATIONSHIP, cluster, CAPABILITY, credentials, kubeconfig, file]
      context:
        $get_attribute: [SELF, RELATIONSHIP, cluster, CAPABILITY, credentials, kubeconfig, name]
      metadata: {$get_property: [SELF, metadata]}
```

## Why these facts go on the capability

There are two places a consumer can read a fact about its target from, and they are not
interchangeable.

- **From the target node.** This resolves only where the requirement names a node type, since the
  node type is the one thing a requirement guarantees of its target before any template exists. The
  profile would then need a community Kubernetes cluster node type, and every cluster
  implementation would derive from it.
- **From the capability the requirement binds.** This resolves against the capability type and
  needs nothing else.

The second is what lets the node constraint go, and N13 says the constraint buys nothing in its
place: capability and requirement mappings do not impose type compatibility, so a node type does
not make a mapping safer.

Prototyping turned the first bullet from a preference into a rule. Dropping `node:` from a
requirement made every `[SELF, RELATIONSHIP, <req>, TARGET, <name>]` read across it fail at
onboarding, with the implementation reporting the value as not found: a target reached through a
capability alone has no node type for the name to resolve against. So the choice between the two
bullets is not made once for the credential. It is made for every fact a consumer needs, and the
answer is the same each time, because the first option stops existing the moment the node
constraint goes.

It also puts the credential where this profile family already puts credentials. N19 kept the SSH
kinds on the server platform rather than the platform it hosts, because an SSH login opens the
host. A kubeconfig opens a cluster's API, so it belongs with the thing that advertises being a
cluster. And it meets the test in *Best Practices* for deriving a capability type rather than
restricting a parent: the type needs properties of its own.

## What follows

- **Nothing is published onto a platform node.** §15.1 is explicit that capability and requirement
  mappings do not propagate values and exist to control topology. That is exactly what is needed
  here: where an application's realization maps its resources' `cluster` requirements up to the
  application's own requirement, the mapping stitches each one onto the capability the platform's
  realization advertises, and the credential is read there. The platform node needs neither an
  attribute mapping nor a copy of the kubeconfig.
- **`io.kubernetes` onboards.** With the requirement and the two inputs above, the names resolve
  and so do both inputs, `context` among them, which nothing assigns today.
- **Publishing is the realization's business.** A realization that installs a cluster publishes the
  kubeconfig onto its capability as its configure step produces it; one that references a running
  cluster has it assigned in the template.
- **Independent of I43.** Where the implementations live is a separate decision, and this proposal
  neither settles it nor waits on it.

## Alternatives considered

- **A generic container.** `technology.base` already defines `Container`, so the profile would
  onboard with one edit. N10 forbids using a base type directly, and the reason applies here:
  anything advertising `Container` would satisfy a Kubernetes resource's cluster requirement, so a
  template could place a `Deployment` on a Docker host with nothing to object, and nothing could
  say "this needs a Kubernetes cluster" for a realization to be selected on.
- **Drop the `cluster` requirement.** This disconnects every resource from what it runs on, so the
  graph loses the ordering and propagation that make it a topology, and both the cluster and its
  credential arrive as service inputs instead.
- **Keep a node type and put the credential on it.** This works, and it is what `io.kubernetes`
  means today. The cost is a community Kubernetes cluster node type that every cluster
  implementation derives from, which is the derivation proliferation this profile family keeps
  running into.

## Evidence

One orchestrator ships this arrangement for certificate enrolment. A capability carries a
kind-keyed credentials map and the authority's endpoint; the consumer's requirement names that
capability and not a node type; the consumer reads what it needs as
`[SELF, RELATIONSHIP, ca, CAPABILITY, ...]`; and the authority's own operation publishes onto the
capability through an output mapping. Certificates are issued by a step-ca container and by an OPC
UA discovery server, two node types with different ancestry.

The same implementation already places Kubernetes resources on an abstract container platform this
way: the resources sit in an application's substituting template, their `cluster` requirements are
mapped up to the application's platform requirement, and each relationship is stitched onto the
capability the platform's realization advertises. Its realizations of that platform include a
single-node k3s cluster and a two-server kubeadm cluster, which differ only in what the capability
mapping points at.

That implementation then prototyped this proposal directly, in its own profiles rather than in this
one, and deployed it. `Resource.cluster` named the capability with no `node:`, the relationship
became `ContainedBy`, the credentials moved from the cluster node type onto the capability, and the
resource read `kubeconfig` and `context` through it exactly as the snippet above shows. An nginx
service deployed onto a single-node k3s cluster and tore down again, in three minutes, so the
arrangement onboards, binds and runs rather than merely validating.

The prototype also produced the negative result that generalizes the proposal. Its first attempt
failed to onboard, on a different consumer: a KubeVirt installation whose requirement had lost its
node type still read the cluster's `version` from the target node, which no longer resolved.
The version then moved onto the capability under the same
property-and-attribute reading the credentials get, which is the arrangement item 2 proposes.
A realization that pins a default Kubernetes version does so by refining the property on the
capability definition, and a consumer's required input reaches that default across a requirement to
its target's capability, so the default survives the move. Credentials were the fact everyone
expected to move. The version was found by building it, which is the reason item 2 is phrased as a
rule rather than a list.

Two further consumers then deployed through the same capability. A Helm release and a KubeVirt
installation each had their `cluster` requirement reduced to the capability and the relationship,
with no node type, and each deployed onto a single-node cluster and tore down again, the KubeVirt
case reading the version across the requirement in the arrangement item 2 describes. So three
consumers in three profiles, sharing no ancestor below the root, reach one capability that eight
concrete cluster types across four profiles advertise, five of them cluster distributions and
three managed services.

Placement is the finding the prototype did not go looking for. The capability began in the profile
that realizes clusters, beside the node type advertising it, and had to be moved into the
implementation's shared base profile beside the relationship type it pairs with. Eight node types
advertise it and three consume it, and each consumer's only use of the cluster profile was that
one capability, so leaving it there made a generated technology profile depend on one
orchestrator's cluster realization. A capability consumed across profiles belongs where the
profiles that meet over it can both reach it, which is the argument for placing this one in
`technology.base` rather than anywhere a Kubernetes realization lives.

The generalization was prototyped next, on the case I73 names: a server's SSH login, read by the
software hosted on it. Measured first, in the same implementation's profiles, a host's `credentials`
is read across a requirement 124 times, in 17 files, in six path forms, and the whole of it stands
behind two declarations -- one type declares the map and the capability that advertises hosting, and
its subtypes refine. Every one of the 124 sits beside an address read that uses the identical path
with a capability on the end, so an artifact already reads *where its host is* from the capability
and *how to authenticate to it* from the node, in one property block.

Two profiles' readers then moved onto the capability and deployed: a web server installed and
configured on a machine, reading one hop across its own requirement, and a Postgres user and
database reached through the manager that runs them, reading two hops. Between them they cover the
forms 103 of the 124 reads use. What they read is the capability the requirement bound, written as a
bare `CAPABILITY` after the requirement rather than a walk to the target node naming a capability
there: the name a node gives a capability it advertises is that node's business, and a consumer that
repeats it couples itself to an advertiser it was meant to stop naming.

One limit remains. The prototype's capability derives from the implementation's own `Container`,
not from this profile's, and a capability deriving from *this* `Container` is not reachable by an
implementation's own `ContainedBy` until the implementation adopts this profile, which makes
adoption a prerequisite for testing the proposal exactly as written.

## Open questions

1. **The name.** `Kubernetes` leaves the generated profiles untouched; `KubernetesHosting` reads
   better as a capability.
2. **Whether a general hosting capability declares the map, which the Kubernetes one narrows.**
   The prototype argues for it, and says where it has to sit. Seven capability types derive from
   `Container` in the implementation prototyped here, and three of them already declare a
   credentials map of their own: this Kubernetes hosting, the runtime a machine advertises, and an
   OCI registry a publisher deposits into. The other four are containment a consumer never
   authenticates to -- you authenticate to the cluster that holds a namespace rather than to the
   namespace, and a packet filter is reached through the machine enforcing it. So a general hosting
   capability is neither `Container` nor a renaming of it. It is an intermediate type between
   `Container` and the ones a consumer authenticates to, declaring the map with its keys left open
   and each specialization narrowing them, which is the arrangement N19 settled for
   `ContainerPlatform` and `core` already uses for a principal's port. What it buys is one
   declaration of what a credentials map is: the three had already drifted to two different entry
   schemas, one requiring the principal's name and one leaving it out, for reasons each is right
   about separately. What it costs is an insertion into a published hierarchy, and a property added
   to it later reaches every technology that derived from it.
   Timing decides the rest: the insertion is free while the technology column holds one hosting
   capability and nothing has adopted it, and dearer with each technology profile that picks one.
   The TC should settle it with this proposal rather than after it.
   The abstract column already has such a type, which is the nearest precedent for one here.
   `community.tosca.abstract.base` declares `Host`, derived from that column's `Container`, as the
   ability of a platform to host other nodes: applications, data, networks and other platforms.
   Every abstract platform type advertises it as its `host` capability. The technology column holds
   `Container`, `Feature` and `Partner`, each hosting capability derived straight from `Container`,
   so what this question asks is that the technology column gain what the abstract column has
   already. Two things follow. The columns should carry one name for the concept, since parallel
   copies under one name are what they are for, and `Hosting` is the better of the two names: a
   requirement is conventionally named `host` and so is the capability an advertiser declares, so
   `host: {type: Host}` gives one word to three things, and a capability type names an ability
   rather than the node that has it, which is what `Host`'s own description says it is. Renaming
   costs nothing today, since `0.2` is unreleased and the type's only occurrence is its own
   declaration, and more with each profile that adopts it. The credentials map, though, belongs in
   this column only. An abstract platform node carries a login as supplied intent: an author states
   how the platform is reached and a property mapping carries that into the realization's input.
   Nothing reads it across a requirement at that level, because the reading happens inside the
   realization, where a consumer binds a concrete capability. So the abstract platform types keep
   the property they declare, and this question is about where the technology column puts it.
3. **Which kinds the `key_schema` admits.** `kubeconfig` alone, as above, or the list N19 settled
   for `ContainerPlatform`, which also covers a token and a client certificate.
4. **Whether `io.kubernetes` keeps hand edits.** The `cluster` requirement is generated, so either
   the generator learns this mapping or the profile carries an edit after each regeneration (I66).
5. **What else a hosting capability has to carry.** Under a node type a consumer could reach
   anything the node declared, so the node's property list could grow as consumers appeared. Under
   a capability every fact a consumer will ever read has to be on the capability, and adding one
   later changes a community type that implementations have already adopted. Credentials and the
   version are the two the prototype found. The TC should decide whether to enumerate more now, or
   accept that the type will be revised as consumers arrive.
   I73 asks whether a management address is a third, since reaching a cluster needs an address as
   well as a credential. The prototype's answer is that it is not, on the evidence of its own
   readers. The implementation's management address is a system-view property of its abstract
   platform, assigned by a realization, and nothing reads it through an expression anywhere; the
   address its artifacts use to reach a host is an endpoint's, already a capability property, and
   already read through the capability one line above the credential. For Kubernetes the question
   does not arise at all, because the kubeconfig carries the address with the credential. A fact
   belongs on the hosting capability when a consumer reads it across the requirement, and this one
   is read by the orchestrator instead.
6. **Whether the specification says enough about a mapped requirement whose target is
   substituted.** §15.1 gives the purposes of the mappings and §15.5.4 the mapping rules, but
   neither states that a mapped requirement is resolved into the target's realization when the
   target's own capability does not match. Implementations do this, and this proposal relies on
   it, so the TC should say so.

## Decision sought

Adopt (1) to (5): one capability type in `technology.base` derived from `Container`, carrying a
kind-keyed credentials map with the `kubeconfig` entry and the version the hosting serves, with
`Resource.cluster` naming that capability and not a node type, and the resource's inputs reading
the credential through it. Settle the name, and record the open questions that are not settled
with it.

Settle question 2 with it, in either direction. A general capability between `Container` and the
ones a consumer authenticates to is cheapest to insert now and the credentials map is what it would
declare; deciding to do without it is equally a decision, and either way the next technology
profile to want a hosting capability has an answer. Question 5's address half is answered: the
management address stays off the capability.

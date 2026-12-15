# TOSCA Community — Proposed Agenda (2026-12-16)

**Status:** Draft agenda for 2026-12-16, following 2026-12-09
**Related documents:** [kubernetes-hosting-proposal](../profiles/community/tosca/docs/kubernetes-hosting-proposal.md) · [spec-implementation-binding-proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md) · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md) · [technology base profile](../profiles/community/tosca/technology/base/profile.yaml) · [io.kubernetes:1.37](../profiles/io/kubernetes/1.37) · [open-issues](open-issues.md) · [decision-log](decision-log.md)

The last meeting before the break, aiming to finish the `io.kubernetes` work. Part 2 brings back
the hosting proposal, prototyped as agreed on 12-09, for adoption. Part 3 is the other half of
taking the implementations out of the profile, implementing files for operations, on which
Roberto is commenting. Part 4 proposes reorganizing the test suite. Part 5 revisits how we
translate between levels, and Part 6 is what to pick up in January.

---

## Part 1 — What has happened since 12-09 — 5 min · **presentation**

- **The test suite runs against Puccini too (#410, Paul Jordan).** Paul added a wrapper and a
  devcontainer for Puccini beside the `tosca-core` ones, so the same cases run against both
  validators.
- **The test framework is improved (#411, #413, Paul).** Follow-ups make every case report the
  processor's stderr, and bring the instructions for writing a test in line with what the test
  generator writes (#412, #415).
- **Corrections to the implementing-files proposal, and the hosting proposal tested (#414).** #414
  was merged on 12-11. The hosting proposal was then tried out on a real set of profiles, which led
  to the change presented in Part 2.
- **Paul's #418 is merged, and he filed #416 and #417.** #418 adds placeholder scripts for the
  function-definition cases; #416 asks that a run report the processor's name and version; #417
  asks that every profile in the repository be validated. Reviewing them led to Part 4.
- **Replies to Tal on two node filter issues (tosca-specs#381 and #382; I70, I71).** In #381, Tal
  asks that `SELF` be restricted while a node filter is evaluated. The reply argues that a node
  filter is a condition the result must meet, not a step run at a particular moment, so the
  current wording stands. It offers to file a separate issue on when a filter is evaluated. In
  #382, Tal asks to rename `node_filter` to `capability_filter`. The reply argues that the filter
  selects a node, so the name is right. It supports clearer wording in §8.6 without a rename. Both
  go to the next TC meeting.
- **Roberto met Tal and Damien in Rome on 12-10.** Roberto to report what came of it for
  implementing files, `$if` and policies, and whether Tal will join these meetings.

---

## Part 2 — The hosting capability — 20 min · **decision sought** · *I73, I68, N28* · [proposal](../profiles/community/tosca/docs/kubernetes-hosting-proposal.md)

On 12-09 we agreed (N28) that a Kubernetes resource should be hosted on a capability that carries
the cluster's credentials, rather than on a particular node type. We also asked whether the same
idea should apply to hosting in general (I73). The updated proposal says yes, and the change is now
made in the profiles, so that `io.kubernetes:1.37` validates:

- **A new capability type, `KubernetesHosting`, in `technology.base`.** It holds the credentials a
  resource needs to reach the cluster, in particular the kubeconfig, and the Kubernetes version the
  cluster runs. A template can set these for a cluster that already exists, or the orchestrator
  fills them in when it creates the cluster.
- **A Kubernetes resource asks for this capability, not for a particular kind of node.** It gets
  its kubeconfig from the capability it is connected to, so any node that offers the capability
  can host it.
- **A general `Hosting` capability type that `KubernetesHosting` derives from.** It defines the
  credentials once for every kind of platform you log in to before you can use it. Each derived
  type then says which kinds of credential it accepts. Capabilities that only mean "contained in",
  such as a namespace, do not need credentials and do not derive from it.
- **`Scope` and `ScopedBy` in `technology.base`**, so that a namespace scopes its resources the
  same way the cluster scopes the namespace.
- **`io.kubernetes:1.37` is regenerated with any2tosca 1.1.** The new release applies the
  profile's additions from a rules file kept beside the profile in `io/kubernetes/tools/`,
  including the `cluster` requirement, so a new Kubernetes release is generated without editing
  the result by hand. The lifecycle artifacts are unchanged.
- **The abstract profiles already have a hosting type, under the name `Host`.** We propose renaming
  it `Hosting`, so that both sets of profiles use the same name, and so that `Host` no longer
  shares its name with the `host` requirement and the `host` capability. The abstract type does
  not get the credentials: at that level the login is something the user supplies, and it is
  passed on to the implementation.
- **The management address does not go on the capability.** Only the orchestrator uses it, and for
  Kubernetes the kubeconfig already contains the cluster's address.
- **Now is the time to do it.** `0.2` has not been released yet, so adding these types and renaming
  `Host` will not break anyone. Both get harder once other profiles start to use them.

**Decisions sought:**

- Accept the change to `technology.base` and `io.kubernetes:1.37`, or say what to change in it.
- Rename `Host` to `Hosting` in the abstract base profile.
- Decide which credentials `KubernetesHosting` accepts: just a kubeconfig, as now, or also a token
  and a client certificate, as N19 decided for `ContainerPlatform`.
- Decide whether to list more properties for a hosting capability now, or add them later when
  someone needs them.

One question goes to the TC: the specification does not say clearly what happens to a mapped
requirement when its target is substituted.

---

## Part 3 — Implementing files for operations — 10 min · **decision sought, input wanted** · *I43* · [proposal](../profiles/community/tosca/docs/spec-implementation-binding-proposal.md)

Today, a profile that declares an operation also has to say how it is implemented, or leave it to
a derived type. So an orchestrator that wants to run `io.kubernetes` its own way has to publish a
second profile of its own types. `io.kubernetes:1.37` still ships one set of scripts for this
reason.

The proposal lets an orchestrator supply its implementations in a separate file instead. The file
says which profile it implements, and adds implementations to that profile's types without
changing them or declaring new ones. The orchestrator is configured with the file, and templates
keep importing the profile as they do today. This already works for functions; Part 3 is about
extending it to operations, which is what lets the scripts leave `io.kubernetes`.

Once we agree on this extension, the plan is to remove all interface definitions from the
`io.kubernetes` profiles. The profiles would then describe only the Kubernetes resources, and each
orchestrator would supply its interfaces and implementations in its own implementing file.

That suggests a general rule for every community profile:

> Community profiles define types, their properties, attributes, requirements, capabilities and
> notifications. They do not define operations or implementations. Those are supplied by each
> processor in its own implementing file.

Notifications stay, because the events a node emits are part of what other components depend on.
Two consequences: a community profile on its own no longer deploys anything, since deploying needs
a processor's implementing file; and the rule takes effect together with the implements extension,
since until then removing the operations would leave no way to implement the profiles. One
question remains: whether a shared interface type such as `Standard` in `technology.base` goes as
well, or stays as a common list of lifecycle operation names that no community type uses.

Roberto is commenting on the proposal. The open questions:

- **Do derived types inherit an implementation?** If a file implements `create` on `Resource`, do
  `Deployment`, `Service` and every other resource get it too? A single "apply the manifest"
  implementation for every Kubernetes resource needs the answer to be yes.
- **Can the file declare its own helper types?** An implementation may need types of its own, for
  example an interface type with the inputs its scripts expect. The question is whether the file
  may declare them, visible only within the file.

**Decision sought:** the rule for community profiles, and whether `Standard` stays.

**Input wanted:** Roberto's comments, and whether the proposal is ready to go to the TC with
operations included.

---

## Part 4 — Reorganizing the test suite — 10 min · **input wanted** · *I74* · [proposal](../tests/structure-proposal.md)

Reviewing Paul's latest pull request showed a problem with how the test suite is organized. Each
test case is a single TOSCA file, sitting in a folder with many other test cases. When a validator
checks one of these files on its own, it has nowhere to look for the scripts or other files the
test refers to, so it reports them as missing even when they are there. Many test cases are also
copied from the examples in the specification, which show a piece of TOSCA rather than a complete
profile or service. And nothing in the current layout lets a test case be deployed, which is what
Levels 2 and 3 of the suite need.

The proposal:

- **Take the specification's examples out of the test suite.** There are 149 of them. They
  illustrate the text; a test case states what a processor should do. Checking the examples is
  still worth doing, but as a check on the specification, which tosca-specs#56 already asks for.
- **Replace the 422 small test scripts with one.** Most test scripts differ only in whether the
  file should pass or fail, which the file name already says. One script can work out what each
  file is and what result to expect. A test case that needs something else gets a short
  description file beside it.
- **Give each test case its own temporary folder when it runs.** The test runner copies the test
  file and the files it needs into it. Nothing is written into the shared folders, and tests can
  run in parallel.
- **Only test cases meant for deployment become folders of their own,** with their inputs and
  everything else they need. The wrapper that runs a processor gets new commands to report its
  version (#416), deploy, read outputs, and delete.
- **Record where each processor is known to differ** from the expected result, with the reason, so
  that a run shows which failures are already understood. Keep shared support files in one place,
  and test the community profiles as well (#417), reported separately.

**Input wanted:** whether this is the right direction. Paul maintains the suite and would settle
the details as he builds it.

---

## Part 5 — What substitution preserves — 10 min · **decision sought** · *I67* · [modeling-methodology](../profiles/community/tosca/docs/modeling-methodology.md#what-substitution-preserves)

On 12-09 we discussed adding a third way of translating between levels: binding a requirement to a
capability. On reflection, binding is not a way of translating. It is how a topology is built at
any level, and it is what substitution has to keep.

A System View template describes a system's architecture as a topology: abstract components, and
the relationships between them, each formed by binding a requirement to a capability. That
topology is what stays the same when the template is translated into Administrator View
templates. Substitution replaces each component with technology-specific nodes, and the
substitution's requirement and capability mappings carry each binding across. The contract the
binding expresses is kept, and the Administrator View templates wrap technology-specific node
types around it.

The amendment in the modeling methodology now says this: two mechanisms, derivation and
substitution; a section on what substitution preserves; a concept that other components depend
on modeled as a capability; and placement as completing the System View topology before
substitution.

**Decision sought:** whether this is the right reading; on agreement the callouts are removed and
the decision recorded. If we do not reach it, it is first for January.

---

## Part 6 — Before the break — 5 min

- **What the `0.2` release includes**, and whether it waits for the hosting change in Part 2 to be
  accepted. One candidate is a property saying what a platform is designated to become, so that
  a substitution can tell apart platforms of the same type (I57). It was planned for `0.2`, but
  nobody has proposed it yet.
- **Dropping `io.kubernetes:1.35`.** 1.37 now validates, and the microservice substitution, the
  only template that used 1.35, has been moved to 1.37.
- **A goal for January: make the Online Boutique example work end to end.** The example and its
  microservice substitution still use names that #398 removed (`MicroService`, and the old
  `Endpoint` properties). The goal is for both forms of the example to validate with the new
  hosting capability and `io.kubernetes:1.37`, and then to deploy (I66).
- **January**: the date we resume, policies early in the year (I72), and Roberto's review of
  Tal's `io.krm`. Also waiting for January: the relationship kind (I44), which needs a third
  participant to decide; orchestrated credentials (I27, I41), which need fuller attendance; and
  the artifact calling convention (I10), which needs Tal's input.

---

## If time permits

- **A type for public trust material (I65).** Some nodes need to publish material that others use
  to trust them, such as a CA certificate. Chris and Roberto each agreed to propose types for this,
  around a real use case.
- **An `$if` function (I69).** Chris and Roberto have each defined an `$if` function, with
  different arguments and behavior. Compare the two and propose one for `core`, or ask the TC to
  add it to the language.

---

**Decisions sought:** the hosting capability, now in the profiles, and its name (Part 2); a rule
that community profiles define no operations or implementations (Part 3); what substitution
preserves (Part 5).

**Input wanted:** implementing files for operations (Part 3); the test suite's structure
(Part 4); the `0.2` release and January (Part 6).

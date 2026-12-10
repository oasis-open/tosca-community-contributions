# Attaching Implementations to Imported Definitions

*Drafted with an AI assistant (Claude); reviewed and submitted by Chris Lauwers.*

**Status:** Proposal — for discussion. Tracked as I9, I43 and I55.
**Audience:** TOSCA Community, and the OASIS TOSCA Technical Committee for the grammar in
Sections 1 to 5.
**Purpose:** Let a technology-independent profile carry what a service template is written
against -- node types with their properties, requirements and attributes, and named function
signatures -- and let each orchestrator supply what only it can: the implementations behind those
signatures, and the interfaces its engine drives, with their operations and parameters. Nothing is
derived, the service template author expresses nothing, and an orchestrator is never expected to
support an execution environment it does not have.
**Normative impact:** New grammar. Every document valid today stays valid: the constructs are
optional, and nothing about existing implementation definitions changes.

**Related documents:** [artifact-conventions](artifact-conventions.md) ·
[modeling-methodology](modeling-methodology.md) · discussions
[#365](https://github.com/oasis-open/tosca-community-contributions/discussions/365) and
[#384](https://github.com/oasis-open/tosca-community-contributions/discussions/384)

---

A profile that declares a function or an operation can offer an implementation for one processor
only. A second processor cannot supply its own without owning the declaration, so a profile meant
to be shared is usable as published by the processors whose artifacts it happens to name, and must
be edited by the rest. Editing a published profile is a fork, and a fork of a standard library is
the thing a standard library exists to prevent.

## What is being asked

Of the TC:

1. **Give a function signature a name**, so that something other than its position in a list can
   address it.
2. **Add an `implements` keyname**: a TOSCA file that names a profile it implements may add
   implementations to that profile's definitions, written in the grammar that declared them, and
   may declare interfaces on that profile's types, with the operations and parameters its engine
   drives. It may do nothing else.
3. **Let a processor be configured with implementing files** that apply wherever the profile they
   implement is imported, so that a service template imports the technology-independent profile
   and nothing else.

Of the community:

4. **`core` ships signatures only**, as D16 decided for the `0.2`, and each orchestrator supplies
   its implementations for the execution environment it already runs, in a file that implements
   `core`.
5. **A technology profile does not declare interfaces, and therefore no artifact types either.**
   A Kubernetes `Deployment` is modelled by its properties, its requirements and its attributes.
   Which operations bring it into being, what they are given and what they report, is each
   orchestrator's to declare in a file that implements the profile. An artifact type is named from
   `implementation` and nowhere else, so a profile with no implementations has nothing to name one
   for.

## What the specification says today

**An operation is declared without an implementation, and receives one by refinement.**
`TOSCA-v2.0-os.md` §11.4 *Operation Definition*, in the keyname table:

> May not be used in an interface type definition (i.e. where an operation is initially
> defined), but only during refinements.

and in the prose above it:

> An operation definition or refinement inside an interface type definition may not contain an
> operation implementation definition [...]

The refinement sites it offers are a node or relationship type refining an interface it
inherits, and a template assigning an implementation, which §11.5 *Operation Assignment* makes
the strongest: *"The behavior for implementation of operations SHALL be overwrite."* One creates
types; the other puts the choice of implementation into the model.

**A function may carry an implementation where it is declared, or none.** `TOSCA-v2.0-os.md`
§10.4 *Function Definitions*: *"None of the keynames in the signature definition are
mandatory"*, and where no implementation is specified, *"it's assumed that the TOSCA processor is
preconfigured to handle the function call."*

**A function is refined only inside a service template.** §10.4: *"Function definitions inside a
service_template that have the same `<function_name>` are considered a refinement of the
homonymous definition outside the service_template"*, and *"for an already defined signature only
the implementation may be changed."* A signature is addressed by position: *"If an existing
signature is not refined, an empty element must be used at the relevant location in the list."*

**A function name is defined once.** §10.4: *"Overlapping definitions under the same
`<function_name>` are not allowed."* Importing under a namespace avoids the collision by changing
every call to `$namespace:function_name`.

Who may therefore supply an implementation:

| supplied by | function | operation |
|---|---|---|
| the file that declares it | yes | no, for an interface type |
| a type derived from the declaring type | not applicable | yes, by refinement |
| a service template that uses it | yes, by refinement | yes, by assignment |
| a profile that declares neither | **no** | **no** |

**The gap is the last row: a refinement site that is neither a derived type nor a service
template.** §10.4 already defines the restriction such a site needs, implementation only, and
scopes it to the service template.

## 1. A signature needs a name

A function holds an ordered list of signatures, and nothing names one. Positional addressing
cannot carry a refinement written in another document: a signature inserted into the declaration
silently rebinds every refinement after it, and an empty element is indistinguishable from a
signature that legitimately takes no arguments. The defects are filed as
[oasis-tcs/tosca-specs#376](https://github.com/oasis-tcs/tosca-specs/issues/376), which is a
prerequisite for this proposal.

**Proposed:** an optional `name` keyname on a signature definition, unique within the function.

```yaml
functions:
  to_string:
    signatures:
      - name: integer
        arguments:
          - type: integer
        result:
          type: string
      - name: float
        arguments:
          - type: float
        result:
          type: string
```

## 2. The `implements` keyname

**`implements`** names a profile, by the same name and version an import of it would use. A
TOSCA file that carries it is an *implementing file*, and everything it defines adds
implementations to the definitions of the profile it implements:

- **The implemented profile's definitions are in scope by their declared names**, as if the
  profile were imported into the file's default namespace, so a refinement never takes a prefix
  and never has to resolve which of several homonymous definitions it means: there is one
  implemented profile, and its names are unique within it.
- **Every entry is a refinement.** An entry under `functions`, `node_types`,
  `relationship_types`, `group_types` or `policy_types` must name a definition of the implemented
  profile, and may contain only `implementation`, with the keynames that lead to it: `signatures`
  and a signature's `name` for a function, `interfaces` and `operations` for an operation.
- **The file declares nothing of its own**: no types, no functions, no service template.
- **Other imports are ordinary.** A file may import the profile that declares the artifact types
  its implementations name, under a namespace or not, and nothing it contributes can be refined.

The keyname switches what the file's sections mean: under `implements`, `node_types: Deployment:`
refines the implemented `Deployment` where an ordinary file would declare one. `profile` already
changes what a file is in the same way. The switch is also what lets the file use the grammar
that declared the definitions, rather than a parallel grammar for refinements. And since the file
declares nothing, a refinement is never a second definition of the same name, which is what
§10.4's rule against overlapping definitions prevents.

An implementing file takes effect only by configuration (Section 5). It is never imported, and
an import that names one is an error. It follows the ordinary rule for `profile`: the keyname is
optional. A processor configured with the file finds it by its `implements` value rather than
its name, so a name serves to identify the file: a name with its own version is how a corrected
implementation of an unchanged profile is released, and how a processor records which file was
in effect for a service. Where one artifact implements many definitions, as a single plugin may
implement every function of a profile, the definition is written once and repeated with a YAML
anchor and aliases.

## 3. Functions

The implemented profile, shipping no implementation:

```yaml
tosca_definitions_version: tosca_2_0
profile: community.tosca.core:0.2

functions:
  to_uppercase:
    signatures:
      - arguments:
          - type: string
        result:
          type: string
  to_string:
    signatures:
      - name: integer
        arguments:
          - type: integer
        result:
          type: string
      - name: float
        arguments:
          - type: float
        result:
          type: string
```

An implementing file for an orchestrator that runs WebAssembly plugins, naming its own artifact
type and its own file, and attaching one implementation to several functions. A signature entry
without a `name` refines a function's only signature:

```yaml
tosca_definitions_version: tosca_2_0
profile: community.tosca.core.wasm:0.2
implements: community.tosca.core:0.2

imports:
  - profile: com.example.wasm:1.0
    namespace: wasm

functions:
  to_uppercase:
    signatures:
      - implementation: &core
          primary:
            type: wasm:WasmPlugin
            file: artifacts/core-0.2.wasm
  to_string:
    signatures:
      - name: integer
        implementation: *core
      - name: float
        implementation: *core
```

An implementing file for an orchestrator that runs Python, with one file per signature:

```yaml
tosca_definitions_version: tosca_2_0
profile: community.tosca.core.python:0.2
implements: community.tosca.core:0.2

functions:
  to_string:
    signatures:
      - name: integer
        implementation:
          primary:
            type: Python
            file: functions/to_string_integer.py
      - name: float
        implementation:
          primary:
            type: Python
            file: functions/to_string_float.py
```

## 4. Operations

A function and an operation are called from opposite sides. A template author writes
`$to_uppercase: [name]` and depends on what comes back, so a function's signature is part of the
model and belongs with the function's declaration. An operation is called by the orchestrator,
in a workflow the orchestrator generated, and a template author names one only to override it.
What an operation is given and what it reports is a matter between an engine and its own
implementation, and those two ship together.

So an implementing file may declare an interface that the implemented profile's type leaves
undeclared, naming an interface type of its own and refining that type's operations with the
parameters and the implementations it needs. The operations originate in the interface type, the
only place a new one may be defined (§11.4), and a node type's interface definition refines them
(§11.2). What it adds is what an interface type cannot hold -- an implementation, and an output's
mapping onto an attribute -- together with any interface-level input it needs, which §11.2 lets
an interface definition declare outright:

```yaml
tosca_definitions_version: tosca_2_0
profile: io.kubernetes.ubicity:1.37
implements: io.kubernetes:1.37

imports:
  - profile: com.ubicity.base:3.0
    namespace: ubct

node_types:
  Deployment:
    interfaces:
      standard:
        type: ubct:Standard
        inputs:
          kubeconfig:
            $get_attribute: [SELF, RELATIONSHIP, cluster, TARGET, credentials, kubeconfig, file]
        operations:
          create:
            inputs:
              spec: {$get_property: [SELF, spec]}
            outputs:
              spec: [SELF, spec]
              status: [SELF, status]
            implementation:
              primary: {type: ubct:Bash, file: artifacts/deployment/create.sh}
          delete:
            implementation:
              primary: {type: ubct:Bash, file: artifacts/deployment/delete.sh}
```

The implemented profile declares `Deployment`'s properties, its `cluster` requirement and its
attributes, and stops there. A second orchestrator's file declares its own interface, under its
own interface type, with the parameters its plugin expects: the kubeconfig's content rather than
a path to it, a bearer token rather than a kubeconfig, a result read field by field rather than
a whole object. Neither file refines the other, and the profile holds no compromise between them.

This is what makes a technology profile independent in practice rather than in principle. A
profile that declares `create`'s inputs has already chosen how credentials reach an
implementation and what an implementation reports back. An orchestrator whose implementation
needs them otherwise must edit the profile, which is the fork this proposal exists to prevent.
The operation names an engine looks for are then its own: a processor's workflow generator and
its implementing file agree because the same party writes both, where today they agree because
every party accepts the names a shared profile happens to use.

An operation a profile does declare is refined as before, and the file supplies `implementation`
alone, matching the declaration rather than redefining it (Section 7). A profile declares an
operation when its parameters are part of what it models, so that every implementation matches
them -- a controller's firmware upgrade takes an image and reports a version whoever runs it:

```yaml
tosca_definitions_version: tosca_2_0
profile: com.example.device.wasm:1.0
implements: com.example.device:1.0

imports:
  - profile: com.example.wasm:1.0
    namespace: wasm

node_types:
  Controller:
    interfaces:
      Firmware:
        operations:
          upgrade:
            implementation:
              primary:
                type: wasm:WasmPlugin
                file: artifacts/firmware.wasm
```

An implementing file declares and refines operations where a node or relationship type uses an
interface, never in an interface type. §11.4 forbids an implementation in an interface type
definition, refinement included, because no node or node type context exists there, and an
implementing file has no more context than the declaration had. An implementation that every node
type using an interface shares is therefore written once and repeated per type with YAML aliases.

The node type is the site §11.4 permits, but today only a derived type or a service template
reaches it. In an implementing file the entry creates no type: `Deployment` is still the
implemented profile's `Deployment`, so a template that names it, and a substitution that matches
it, are unchanged.

## 5. How a template gets the implementations

A processor is configured with implementing files, each applying wherever the profile it
implements is imported. A service template then imports the implemented profile and nothing
else: it never names an implementing file, because which implementation runs
is not a modelling question. This is §10.4's *"preconfigured to handle the function call"* given
a form that can be inspected, and extended to operations. `implements` is both what makes a file
eligible, since a file that declares nothing cannot bring types or functions into a template
that never asked for them, and the key the processor looks it up by when a template imports the
implemented profile.

Configuration happens in two steps. **Onboarding installs the binding.** The implementing file
enters the processor's catalog beside the profile it implements, and is checked there against
that profile's definitions and against any other file implementing them, so a refinement that
cannot apply is refused before any service template exists. **An import puts it into effect.**
When a template imports the implemented profile, the processor resolves its definitions together
with the implementations it holds for them. The implemented profile is never modified: it stays
as published, and the binding lives beside it.

A processor with no implementations for a profile can still parse, validate and reason about
every template that imports it, and fails only if asked to execute an operation or evaluate a
function for which it has no implementation. That is the §18.3 processor and §18.4 orchestrator
split, unchanged. The implemented profile is also self-contained: it names no implementation it
cannot resolve and imports nothing that exists only per orchestrator, so a processor with no
orchestration capability reads it as published.

## 6. The community profiles

`core` declares its functions' signatures and ships no implementations (D16). Each orchestrator
supplies its own for the execution environment it already runs, in a file that implements
`core`, configured into the orchestrator. Declaring
`core` then creates no expectation that any orchestrator support Bash, Python or WebAssembly, and
no user installs an interpreter their orchestrator does not use.

Two consequences follow for `core`:

- **Data types that validate through a function** depend on an implementation like any call.
  `JSON` and `YAML` validate through `$validate_json` and `$validate_yaml`, so a processor with
  no implementation of them can parse a value of either type and cannot check it.
- **Where implementing files are published** is open. They belong with whoever ships the
  execution environment, which argues against the community repository hosting them; one for a
  single orchestrator is still a useful example of the convention (I9).

The technology base follows `core`. `community.tosca.technology.base` declares nine types, and
three of them exist only to serve implementations: a six-operation `Standard`, a `Bash` artifact
type, and a `Root` whose entire content is the assignment of that `Standard`. The fifth ask above
is that a technology profile declares neither interfaces nor artifact types. This is what that
leaves behind:

- **`Bash` goes.** An artifact type is named from `implementation` and nowhere else, so this
  profile has nothing to name it from. An orchestrator declares the artifact types it executes,
  which is where the one property this `Bash` lacks already lives: Ubicity's carries
  `credentials`, a `NamedCredentialRef` per credential kind, read when `host` is set.
- **`Root` goes too.** Its content was the assignment, and the property that might have replaced
  it belongs elsewhere. An orchestrator's base profile is the right home for a `name`: the
  abstract column declares one on `Base` because an abstract node is a placeholder with no API of
  its own, so a name is the only identity it has, where a technology node models a real resource
  that already carries whatever identity its own API gives it. `io.kubernetes`'s `Resource` has
  `metadata.name`, and an inherited `name` beside it would be a second identity that TOSCA
  provides no way to remove. Fifteen technology node types across the Ubicity profiles declare a
  `name` for themselves today, in `com.ubicity.infra`, `com.ubicity.kubernetes` and
  `com.ubicity.net`, inconsistently: most a bare string, one `required: true`, one with a
  description of its own. They collapse onto one declaration on that profile's own root, which is
  also where it reaches them without any change here.
- **`Standard` goes as well.** The same argument retires it: an interface type is named from an
  interface declaration, and this profile makes none. Its only consumer anywhere in the community
  repository is the `Root` above, so once that assignment goes the type has no caller left; the
  abstract column declares a `Standard` of its own rather than using this one. Offering it would
  also preserve a collision for no gain. An orchestrator whose lifecycle is not exactly these six
  operations cannot extend the type under its own name, so Ubicity's seventh operation, `collect`,
  would have to move into a second interface to dodge a name rather than for any reason of its
  own, and an engine would read one lifecycle out of two interfaces. An engine spells its
  lifecycle itself, for the same reason it spells the operations' parameters.

What remains is six types: three capability roots and three relationship roots. No node types, no
interfaces, no artifact types, and nothing that serves an implementation.
That is a residue rather than a remnant, and it is the right one. A capability and the
relationship that reaches it are a contract between two types: one declares what it offers, the
other what it needs, and everything modelled above them depends on the pair being spelled the
same way everywhere. That is precisely what a profile shared across orchestrators should own. An
interface and the artifact types it names are the opposite kind of thing, the terms on which one
engine acts.

An orchestrator's own base profile then extends this one the way `com.ubicity.core` extends
`core`, by adding names rather than shadowing them, which needs an import without a namespace and
so needs the two profiles to share none. `com.ubicity.base` shares nine names today, and six of
them resolve outright. Its `Container`, `Feature` and `Partner` are identical to this profile's,
a description and a `valid_relationship_types` each and no properties, so deleting them loses
nothing. Its `Standard`, its `Root` and its `Bash` stop colliding when this profile drops all
three names.

The other three do not resolve on their own. Its `ContainedBy`, `DependsOn` and `AssociatesWith`
differ from this profile's only by assigning an interface named `configure`, and deleting them
deletes that assignment, which an orchestrator cannot restore under a name it now imports. The
twenty-three relationship types in `com.ubicity.base` that descend from those three reach the
assignment only through the derivation rule in the next section, declared once in the
orchestrator's own implementing file for this profile. That rule therefore decides whether this
import can be namespace-free. It is decided first by the Kubernetes case in the next section, and
an orchestrator's relationship types are the same question with a smaller count.

What is left is additive: a `Root` that declares `name` and is the one place the orchestrator's
own lifecycle interface attaches, that interface's type with all seven of its operations, the
artifact types it executes, and the capability and relationship types it adds.

Importing under a namespace instead is not the tidy fallback it appears to be, because §6.8.4
nests namespaces rather than hiding them. A profile importing this one under `tb` leaves
`tb:KubernetesHosting` reachable from everything above it, as the spec's own `my:k8s:Pod` example
shows, but the spelling grows a segment for every prefixed import between a consumer and this
profile. A capability this profile owns, which the orchestrator neither defines nor refines,
would then be named for the depth of the chain above it and renamed whenever that chain changes.
The three shadowed relationship types fare worse: a consumer sees both `inf:ContainedBy` and
`inf:tb:ContainedBy`, two live types one deriving from the other, told apart by a segment in the
middle of a name. Shadowing under a namespace is what `com.ubicity.abstract.platform` accepts
because it genuinely refines what it imports, and what this arrangement should not have to.

The abstract column is a separate question, and its `name` is not in doubt for the reason above.
Its `Base` declares a `Standard` of its own, with three operations, which the deletion above
leaves untouched, and it survives on `name`, `technology` and its `host` requirement whatever
becomes of that assignment.

## 7. Rules that need to be decided

- **Derivation carries an entry, and one implementation already works this way.** A type
  deriving from one whose interface an implementing file declared inherits that declaration. The
  economy is what makes the design usable: `io.kubernetes:1.37` has 67 node types, of which 40
  descend from its `Resource`, so a file declares the interface and its shared inputs once on
  `Resource` and adds an implementation only to the types it implements, five of them today.
  Without the rule it repeats the declaration 40 times. The remaining 27 derive from nothing, so
  they need an entry each either way, which argues for finishing that profile's inheritance
  rather than against the rule. The rule is also what an implementation arrives at on its own.
  Ubicity carries `implements` as an import with a flag, and an implementing file's function
  implementations attach to the implemented profile's own signature entities, keeping a record
  of which profile supplied each one so that the catalog reports that profile in place of an
  `implementation` the implemented profile never declared. A binding is therefore a change to
  the implemented profile's entities rather than a table consulted when an operation runs. Its
  type entities hold a reference to their parent rather than a flattened copy of the parent's
  definitions, so a declaration merged onto a parent is reachable from everything that resolves
  through it. What remains untested is the path itself: a function derives from nothing, so the
  merge has never had to reach a descendant. Whether an implementing file may refine a type the
  implemented profile itself imports from elsewhere is the same question from the other side,
  and the same answer serves.
- **Whether a profile may refine what an implementing file declared.** A profile that imports
  another, and derives a type from one of that profile's types whose interface an implementing
  file declares, may want to refine the inherited declaration. Ubicity's `MonitoredBy` derives
  from the technology base's `AssociatesWith` and adds three interface-level inputs, one of them
  a `$get_attribute` expression, so under the previous rule it refines a declaration that nothing
  it imports contains. Permitting it keeps the contract of a profile's own types in the profile
  that defines them, at the cost that such a profile no longer validates against its imports
  alone: one of its refinements has no target until a binding is configured. Forbidding it moves
  those inputs into an implementing file, which leaves a profile defining a type whose contract
  is stated somewhere the profile cannot name.
- **A function implementation at its declaration.** Operations may not carry one where they are
  declared (§11.4). Aligning functions with them would make an implementation reach a function
  only by refinement, and would break any profile that ships function implementations today.
- **Conflicts, and what the same type means along a derivation chain.** Two implementing files
  refining the same definition, or declaring the same interface on the same type, are an error,
  rather than resolved by a precedence rule. A precedence rule would make the effective
  implementation depend on import order or on what happens to be installed, where the point of
  the design is that a model means one thing. Files refining disjoint parts of one profile do
  not conflict. Derivation makes the test less obvious than it reads: where one file declares an
  interface on a type and another declares it on a descendant, the second refines what the first
  supplied rather than colliding with it, so the rule tests the type a declaration names and not
  the set of types it reaches. Two declarations on one type stay an error however far apart
  their files sit, and a conflict can be reported precisely, since a binding records which
  profile supplied it.
- **Templates.** Whether a template may still override an implementation an implementing file
  supplies. Allowing it keeps §11.5's behavior; forbidding it keeps the choice out of the model
  entirely.
- **Permitted keynames.** In a refinement, `implementation` only, including an artifact's own
  `properties`, with the keynames that lead to it: arguments, results, inputs and outputs,
  descriptions and metadata belong to the implemented profile and are matched rather than
  redefined. In an interface the implemented profile leaves undeclared, the implementing file
  supplies all of them, since it is the declaration.
- **Artifact types.** An implementing file declares the artifact types its implementations name,
  or imports them from its own orchestrator's profile as Section 2 has it. They cannot be left to
  the implemented profile, which has no implementation to name one from, and a profile that
  declared one anyway would be asserting the execution environment that Section 8 says a processor
  owes nobody.
- **Artifact paths.** `file` is relative to the implementing file's own archive root, not the
  implemented profile's.
- **Validation.** An entry naming an entity, function or signature the implemented profile does
  not define is an error, detectable when the file is onboarded, without a service template. An
  interface entry is a refinement where the type assigns that interface and a declaration where it
  does not, and an operation entry under a refined interface must name an operation that interface
  declares. Declaring an interface under a name the type already assigns is an error rather than a
  declaration.
- **What an implementing file may declare, and what it may import.** Interfaces on the
  implemented profile's node and relationship types, and the supporting definitions its own
  implementations need. Node types, properties, requirements, capabilities and attributes belong
  to the implemented profile, so a file that would add one of those is asking to be a profile
  instead. The supporting definitions are of two kinds: the interface types its interfaces name,
  which it cannot do without, since a new operation may be defined only in an interface type
  (§11.4), and the artifact types its implementations name. Where it imports them rather than
  declaring them, the profile it imports should depend on nothing beyond the implemented profile
  and what that profile itself imports, so that an implementing file cannot observe its own
  binding through its own imports. An orchestrator's whole base profile fails that test: it
  imports the implemented profile and carries everything else along, placing content between the
  implemented profile and the binding that may call what the binding supplies. A profile holding
  only the interface types the orchestrator drives and the artifact types it can execute keeps
  that path empty, and is the smallest thing an implementing file ever needs.
- **Versions.** `implements` names one version of a profile, so a new version needs its own
  implementing file, and a template importing a version with none is in the position of a
  processor with none.
- **Scope of a configured binding.** A binding is global to the processor: every template
  importing the implemented profile gets the same implementations. That is the purpose, but it
  leaves no way for two tenants of one orchestrator to choose differently, and whether one should
  is a question for the operator rather than the model.
- **Change over time.** If a configured implementing file is replaced, a service deployed under
  the old one runs the new implementations at its next operation, unless the orchestrator records
  which file was in effect when the service was deployed and keeps applying it. That is closer to
  an operational rule than a grammar rule, but the claim that a model means one thing depends
  on it.

## 8. What is not proposed

- **No change to how an implementation is described.** The implementation definition grammar is
  reused as it stands.
- **No obligation on a processor** to support any particular artifact type, or to accept
  configured implementing files. A processor executes what it executes.
- **No change to the contract.** An implementing file cannot alter a signature, an operation's
  parameters, or anything else a consumer depends on. Declaring an interface the implemented
  profile leaves undeclared adds rather than alters: a template naming only the profile's own
  definitions runs wherever the profile is implemented, and one naming a declared interface is
  specific to the orchestrator whose file declares it.
- **No preprocessing.** Selecting an implementation is a processor decision at parse or run time,
  not a textual variant of the file.
- **No import of an implementing file.** Importing one would put the choice of implementation
  back into the model, which Section 5 keeps out of it, and would need rules of its own for a
  file both imported and configured, and for implementations a substituting template's imports
  bring into the substituted service.

## 9. Alternatives

**An `implementations` section in any profile.** A top-level section mirroring the grammar of the
definitions it refines, allowed in any profile beside its own definitions, with targets named
through the file's namespaces (`cc:to_uppercase`, `k8s:Kubernetes`). It lets one file both
declare and implement, but it needs a parallel grammar for refinements, infers a file's targets
from what it refines rather than stating them, and leaves a processor to inspect a file's
content to decide whether it may be configured. `implements` states the target once and makes
eligibility a property of the file.

**Extend §10.4's refinement scope** from the service template to any profile that imports the
definition, so that a homonymous entry under `functions` refines it. It needs little new
grammar, but in an ordinary file a homonymous entry cannot say which function it refines. It
reads as a declaration, it has to be exempted from the rule against overlapping definitions, and
it cannot reach a function imported under a namespace at all, since a key under `functions`
declares and never takes a prefix. It also covers functions only, and §10.4's refinement may add
signatures and overwrite descriptions, which in a profile would change a function's contract for
everything that imports it. `implements` keeps the homonymous form and removes each of these
problems by declaring the file's purpose.

**Named implementations.** Tal Liron proposed in #384 a top-level `implementations` keyname that
maps a symbolic name to an implementation definition, with `implementation` accepting the name
wherever a definition is allowed. In his form the name is what connects two files: the profile
that declares a function holds the name, and imports an `implementations:0.1` profile whose
content each orchestrator maps to its own file. `implements` reverses the direction of the
reference: the implementing file names the profile it implements, and the implemented profile
names nothing. The remapping is declined for two reasons. The declaring profile stops being
self-contained, since it holds a name it cannot resolve and imports a profile that exists only
per orchestrator. And one profile name then denotes different content on different engines,
where §6.7.3 asks designers to *"use the proper string name to make sure they import the desired
versions of these profiles"*. Within one implementing file, the reuse a symbolic name offers is
what YAML anchors already give.

**Several implementations in one published set, the processor choosing the first it can
execute.** One set of artifacts would then serve several processors, but the declaring profile or
a shared binding file must name every artifact type in advance, and what runs depends on what a
processor can execute rather than on what was configured.

**Import under a namespace and declare a second function.** Legal today, and it changes every
call site, so a template becomes specific to one processor.

**Conditional variability.** Variability4TOSCA and OpenTOSCA Vintner put conditions on templates,
properties and deployment artifacts, and a preprocessor resolves them against inputs the modeller
supplies. That answers which product variant is wanted, selects in a tool outside the
orchestrator, and emits generated types. This answers which engine is running, selects in the
orchestrator that owns the execution environment, and emits nothing.

**Derivation.** A type per implementation technology changes the type name every template
mentions, and produces the profile proliferation the community modelling methodology rejects.

## 10. Adjacent: implementation types

Tal Liron has proposed that implementations have their own type system rather than reusing
artifact types. A file is not a universal way to name an implementation: a library or namespace
reference, or a call to an execution service, are reasonable too, and an artifact type conflates
the artifact with how it is invoked. Implementation types would make the contract at the boundary
between processor and implementation a typed, first-class thing.

It is a larger change than attachment and separable from it. Attachment works with artifact types
today and would work with implementation types unchanged, since both appear only inside
`implementation`.

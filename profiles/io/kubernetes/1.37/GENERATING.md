# Generating and Post-Processing the Kubernetes Profile

**Status:** Working procedure.
**Scope:** How `io.kubernetes:1.37` is generated from the upstream Kubernetes
OpenAPI specification with `oas2tosca --kubernetes` from
[any2tosca](https://github.com/ubicity-corp/any2tosca), and the manual post-processing that turns the generated
types into a working TOSCA 2.0 profile.

The Kubernetes profile is **not written by hand**. It is generated from the
Kubernetes OpenAPI specification and then post-processed. This document records
both halves so the profile can be regenerated and re-finished reproducibly.

## Design principles

TOSCA node types mirror the structure of a Kubernetes manifest:

```yaml
apiVersion: <api-group/version>
kind: <ResourceKind>
metadata:
  name: <resource-name>
  namespace: <optional-namespace>
  labels: { key: value }
  annotations: { key: value }
spec:
  # resource-specific configuration
```

Accordingly, every TOSCA Kubernetes node type:

- defines a `metadata` property, and
- defines a resource-specific `spec` property whose data type is specific to the
  resource kind.

Because each manifest field — down to the resource-specific `spec` — is modeled
as a typed TOSCA data type mirroring the Kubernetes schema, a TOSCA processor can
**validate resource definitions at design time**, catching malformed or
out-of-range values before they are applied to a cluster.

---

## Part 1 — Generation (automatic)

### 1. Download the Kubernetes OpenAPI specification

Resolve the latest stable Kubernetes minor-release branch and download its
OpenAPI (v2 / swagger) spec:

```bash
# stable.txt returns the latest stable patch (e.g. v1.37.2); derive the
# matching release-<major>.<minor> branch (e.g. release-1.37).
BRANCH=$(curl -sL https://dl.k8s.io/release/stable.txt | sed -E 's/^v([0-9]+\.[0-9]+).*/release-\1/')
curl -o k8s-openapi-v2.json \
  "https://raw.githubusercontent.com/kubernetes/kubernetes/$BRANCH/api/openapi-spec/swagger.json"
```

To pin a specific Kubernetes version instead, set `BRANCH` explicitly
(`BRANCH=release-1.37` for this profile).

### 2. Convert to TOSCA with `any2tosca --format kubernetes`

[any2tosca](https://github.com/ubicity-corp/any2tosca) (`pip install "any2tosca>=1.1"`)
writes one TOSCA 2.0 file per API group, packaged as one profile. Run it from
`io/kubernetes/1.37/` with this profile's rules file,
[`../tools/rules.yaml`](../tools/rules.yaml):

```bash
any2tosca --format kubernetes --base-types --split ../tools/rules.yaml \
  k8s-openapi-v2.json --profile io.kubernetes:1.37 \
  --manifest ../tools/types-1.37.yaml -o k8s-generated
```

The rules file holds any2tosca's packaged Kubernetes split rules unchanged, and
this profile's additions to the generated files: the external profile imports
(Part 2, Step 1) and the declarations it adds to the generated base types
(Steps 2 and 3).

What the generated files contain:

- **Files.** One per GA API group (`core.yaml`, `apps.yaml`, `batch.yaml`, …; the
  `resource.k8s.io` group is `dra.yaml`), plus `meta.yaml`, `resource.yaml`
  (`Quantity`), `runtime.yaml` and `intstr.yaml` for the apimachinery packages the
  groups share, and `apiextensions.yaml` and `apiregistration.yaml`. Alpha and beta
  versions and the `*List` kinds are left out; for `autoscaling`, `v2` replaces
  the `v1` `HorizontalPodAutoscaler`. `profile.yaml` imports every file in
  dependency order, and `TOSCA.meta` names it as the entry definitions.
- **Node types** for the resources: the schemas the API creates in a collection
  it can also read back. Action requests (`Binding`, `Eviction`, `TokenRequest`,
  the access reviews) and `Scale` are data types.
- **Base types.** `core.yaml` holds `Resource`, which declares `metadata`, and
  `NamespacedResource`, derived from it. Every resource derives from
  `NamespacedResource` when it is created in a namespace and from `Resource`
  otherwise, and declares no `metadata` of its own. The rules file gives both their
  hand-written declarations (Part 2, Steps 2 and 3).
- **Resource metadata.** Each resource node type carries its
  `x-kubernetes-group-version-kind` (`group: ''` for the core group) and
  `namespaced` as metadata, has no `apiVersion` or `kind` property (the type
  determines both), and declares `status` as an attribute.
- **Merge semantics** of lists and maps (`x-kubernetes-list-type`,
  `x-kubernetes-list-map-keys`, `x-kubernetes-map-type`) as property metadata.
- **Embedded resources.** A resource used as a value inside another schema has a
  companion data type with the same properties: `StatefulSetSpec.volumeClaimTemplates`
  is a list of `core:PersistentVolumeClaimValue`.
- **Untyped values.** TOSCA has no `any` type, so a schema that accepts any JSON
  value derives from `string`, as does `IntOrString`.
- **Fields of alpha and beta types.** A GA field whose type is an alpha or beta
  type falls back to its JSON type: `batch/v1` `JobSchedulingConfiguration`'s
  four `scheduling.k8s.io/v1alpha3` fields.
- **Validation** where the schema states bounds (`minimum`, `maximum`,
  `pattern`, `enum`). Integer formats (`int32`, `int64`) add no range check.

### 3. Copy the generated files into the profile

Copy the generated files, except `profile.yaml` and `TOSCA.meta`, into
`io/kubernetes/1.37/`, and set the `imports` list of the profile's `profile.yaml`
to the generated one.

The generated node types of each file, with their group-version-kind and
whether they are namespaced, are listed in
[`../tools/types-1.37.yaml`](../tools/types-1.37.yaml), which the run writes
(`--manifest`).

The community repository (`tosca-community-contributions`) keeps the output
of the separate `oas2tosca` tool for 1.35 at `profiles/io/k8s/`. The
any2tosca design (`business/engineering/design/any2tosca-kubernetes.md`,
*Baseline comparison*) lists how the 1.35 generation differs from it.

---

## Part 2 — Post-processing (manual)

The generated node types derive from the two generated base types and nothing
else. Post-processing turns them into a DRY, working profile. Apply the steps in order. The overarching goals are:

1. **Introduce inheritance** to promote DRY (don't repeat yourself).
2. **Introduce capabilities and requirements** to formalize the allowed
   interactions between resources.
3. **Wire `spec` values across relationships** with `$get_property` /
   `$get_attribute` so template authors don't repeat them.

When the profile is regenerated, [`../tools/merge_profile.py`](../tools/merge_profile.py)
reapplies the edits these steps made to the previous version, by three-way merge:
the previous generator output, the published profile, and the new generator
output. It prints every hand edit it carries over and every one it does not.
The steps below then describe what the merged profile holds, and are applied by
hand only for new types.

```bash
python ../tools/merge_profile.py . k8s-previous k8s-generated k8s-merged
```

`k8s-previous` is the generator output the published profile was made from: the
command above, run on the specification of the published version. The base types and the derivation from them are the
generator's, so the merge does not reapply a hand-written `derived_from` that names
`Resource` or `NamespacedResource`; what the profile adds to the base types lives
in the rules file.

### Step 1 — Add the external profile imports

The hand-written additions in the steps below use types from other profiles.
The rules file's `imports` adds them to `core.yaml` and `apps.yaml`, the files
those additions go into:

- `community.tosca.core:0.2` (default namespace).
- `community.tosca.technology.base:0.2` (namespace `base`): the `base:Root` node type the base
  types derive from, the `base:KubernetesHosting` capability and `base:ContainedBy`
  relationship the `cluster` requirement names (Step 2), the capability and
  relationship types the profile's own types derive from (Step 5), and the
  `base:Bash` artifact type (Step 7).

### Step 2 — The `Resource` base type

The generator writes `Resource` with the `metadata` property every resource
shares. The rules file's `extend` adds:

- `derived_from: base:Root`;
- a mandatory `cluster` requirement for the cluster the resource is created in:
  the `base:KubernetesHosting` capability, through `base:ContainedBy`, with no
  node type named, so any node that advertises the capability qualifies;
- the `standard` interface's inputs: the kubeconfig and context, read from the
  `credentials` of the capability the `cluster` requirement is bound to, and the
  resource's `metadata`.

The generated types have no `apiVersion` or `kind` property, carry their
`x-kubernetes-group-version-kind` metadata, and declare `status` as an attribute
(Part 1, Step 2). The lifecycle artifacts hard-code the manifest's `apiVersion`
and `kind` (Part 3).

### Step 3 — Cluster-scoped and namespaced resources

A resource created in a namespace derives from `NamespacedResource`, and a
cluster-scoped one directly from `Resource`, by the `namespaced` metadata the
generator reads from the specification's collection paths; the manifest
([`../tools/types-1.37.yaml`](../tools/types-1.37.yaml)) lists both kinds.

The generator writes `NamespacedResource`, derived from `Resource`. The rules
file's `extend` adds:

- an optional requirement for a `Namespace` (the `Scope` capability, through the
  `ScopedBy` relationship);
- `metadata.namespace`, set to the name of the target namespace.

### Step 4 — Introduce workload types

- **Pod:** a base `Pod`; a `Pod` that advertises the `Workload` capability and
  makes `labels` mandatory; and a `StandalonePod`.
- **`WorkloadController`:** a base node type from which all workload controllers
  (`Deployment`, `ReplicaSet`, `StatefulSet`, `DaemonSet`, …) derive. It defines
  a `pod` requirement for the pod workload it controls (via the `Controls`
  relationship). Derived classes set their pod template from the properties of
  the `pod` relationship's target.

### Step 5 — Introduce capabilities and requirements

Formalize the allowed interactions between resources using the profile's
capability and relationship types (defined in `core.yaml`). `Scope` derives from
`base:Scope` and `ScopedBy` from `base:ScopedBy`, so a namespace scopes its
resources as the cluster scopes the namespace; `Identity` and `Workload` derive
from `base:Feature`, and `RunsAs`, `Controls` and `Exposes` from
`base:DependsOn`:

| Capability | Advertised by | Consumed via relationship |
|---|---|---|
| `Scope` | `Namespace` | `ScopedBy` (namespaced resource → namespace) |
| `Identity` | `ServiceAccount` | `RunsAs` (pod → service account) |
| `Workload` | `Pod` | `Controls` (controller → pod), `Exposes` (service → pod) |

### Step 6 — Wire `spec` values across relationships

Where possible, set `spec` property values in the node types using
`$get_property` / `$get_attribute` across TOSCA relationships, rather than
requiring the template author to repeat them. This is done with `default:`
values on the spec fields. For example, `Deployment` defaults its
`selector.matchLabels` and `template.spec` from the pod it controls:

```yaml
spec:
  selector:
    default:
      matchLabels: {$get_property: [SELF, RELATIONSHIP, pod, TARGET, metadata, labels]}
  template:
    default:
      spec: {$get_property: [SELF, RELATIONSHIP, pod, TARGET, spec]}
```

### Step 7 — Wire lifecycle operations into the deployable types

Add `interfaces:` / `operations:` to the node types the orchestrator deploys,
pointing each operation at its Bash artifact (the `base:Bash` type imported in
Step 1). For example, on `Deployment`:

```yaml
interfaces:
  standard:
    operations:
      create:
        inputs:  { spec: {$get_property: [SELF, spec]} }
        outputs:
          spec: [SELF, spec]
          status: { mapping: [SELF, status], required: false }
        implementation:
          primary: { file: artifacts/deployment/create.sh, type: base:Bash }
      delete:
        implementation:
          primary: { file: artifacts/deployment/delete.sh, type: base:Bash }
```

An output is required unless it says otherwise, and an operation that succeeds without producing
a required output fails. So an output of a field the resource does not always report -- one the
OpenAPI schema does not list as required, such as `status` right after an apply, or a
`ServiceAccount`'s `automountServiceAccountToken`, `imagePullSecrets` and `secrets` -- is mapped
with `required: false`, as `status` is above.

Only the types that are actually deployed carry these — currently `Namespace`,
`StandalonePod`, `Service`, `ServiceAccount`, and `Deployment`. The artifacts
themselves are described in Part 3; which types still lack them is listed under
[Remaining work](#remaining-work).

---

## Part 3 — Implementation artifacts

Lifecycle artifacts stay minimal:

1. Build the manifest from `apiVersion` + `kind` (specific to the resource) plus
   `metadata`, `spec`, and any other resource-specific values.
2. Use **JSON** for the manifest to avoid YAML formatting glitches.
3. `kubectl apply` the manifest.

Which types currently have `create.sh` / `delete.sh` (and which are still
missing) is listed under [Remaining work](#remaining-work).

---

## Known issues / generator limitations

- **`IntOrString`.** Kubernetes' `IntOrString` is a union type: a field that
  accepts either an `int32` or a `string` (a port given as the number `8080` or
  the named port `"http"`). TOSCA has no union (or `any`) type, so it derives
  from `string` (see `intstr.yaml`). A numeric value must be quoted (`"8080"`),
  and design-time validation can enforce only "string", not "int32 *or* string".
- **Untyped values.** A schema that accepts any JSON value derives from
  `string`.
- **No range checks from integer formats.** `int32` and `int64` fields accept
  any integer.

---

## Remaining work

Work still needed to complete the `io.kubernetes:1.37` profile.

### Lifecycle scripts

3.0 ships `create.sh` / `delete.sh` only for `Namespace`, `StandalonePod`,
`Service`, `ServiceAccount`, and `Deployment`. These defined types have no scripts
yet, so the orchestrator cannot deploy them:

- `ConfigMap`, `Secret`
- `PersistentVolumeClaim`
- `Pod` (only `StandalonePod` has artifacts)
- `ReplicaSet`, `StatefulSet`, `DaemonSet`
- `Ingress`, `NetworkPolicy`
- `ClusterRole`, `ClusterRoleBinding`, `Role`, `RoleBinding`

Each follows the same pattern as `artifacts/deployment/create.sh` — render the
resource spec from properties, `kubectl apply`, wait for readiness, emit outputs —
then wire it into the type per Step 7.

### API groups

Every GA API group is generated (Part 1). Lifecycle scripts and the hand-written
post-processing of Part 2 cover only `core`, `apps`, `storage`, `networking` and
`rbac`; the other groups (`batch`: `Job`, `CronJob`, among them) have their
generated types only.

### Service convenience subtypes (decision)

3.0's single `Service`, discriminated by `spec.type`, is fully expressive but
verbose for common cases. Either keep it as-is (most consistent with the
OpenAPI-driven design; recommended unless templates start accumulating
boilerplate) or layer `ClusterIPService` / `NodePortService` /
`LoadBalancerService` on top with `spec.type` defaulted.

### Helper scripts (decision)

`io.kubernetes:2.5` shipped `artifacts/template.sh` and `artifacts/patterns.sh`
(manifest templating helpers); 3.0 has only `common_lib.sh`. Decide whether the
templating helpers are still useful — they predate the OpenAPI-driven approach and
may be obsolete now that every type carries its own spec schema.

### Open design questions

1. **Volume sources as node types vs. data types.** 2.5 made each volume source a
   node type, which let templates wire them as first-class topology nodes; 3.0
   treats them as data. If the first-class modeling is genuinely useful, consider
   reintroducing it as a thin layer over the generated types — but only when a
   concrete use case appears.
2. **`Pod` vs. `StandalonePod`.** 3.0 distinguishes the two. Confirm the semantics
   are clear to template authors before adding `Pod` lifecycle scripts.

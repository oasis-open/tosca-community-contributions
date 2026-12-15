"""Regenerate the Kubernetes profile: reapply its hand edits by three-way merge.

    base   = the generator output the published profile was made from
    theirs = the published profile (base plus the hand-written GENERATING.md
             Part 2 edits)
    ours   = new generator output (any2tosca: oas2tosca --kubernetes)

A hand edit is wherever theirs differs from base; it is reapplied onto ours.
Everything else comes from ours. Hand-written types are carried over as they
are; generated types get their hand-edited keys (derived_from, requirements,
capabilities, interfaces, ...) and properties, and lose the properties removed
by hand. Type metadata always comes from ours. profile.yaml keeps the published
header with the generated profile name and imports; TOSCA.meta, README.md, GENERATING.md and
artifacts/ are copied from the published profile.

Usage (needs any2tosca installed):

    python merge_profile.py [--from-oas2tosca] PUBLISHED BASE GENERATED OUT

BASE is either a directory of unit files (meta.yaml, core.yaml, ...), such as
the previous any2tosca output, or, with --from-oas2tosca, the oas2tosca output
layout (io/k8s: apimachinery/pkg/apis/meta/profile.yaml, api/core/profile.yaml,
...). --from-oas2tosca also skips the hand edits that the move to any2tosca
replaced or that were accidental (MIGRATION_* below).

Every decision is printed: hand-written types and properties carried over,
properties removed by hand, hand edits not reapplied.
"""
import argparse
import copy
import shutil
from pathlib import Path

import yaml

from any2tosca.yaml_utils import FoldedStr, dump_tosca_yaml  # noqa: F401  (registers representers)
import any2tosca.yaml_utils as yu

_args = argparse.ArgumentParser(description="Reapply the Kubernetes profile's hand edits.")
_args.add_argument("--from-oas2tosca", action="store_true",
                   help="BASE is oas2tosca output; apply the migration exceptions")
for _name in ("published", "base", "generated", "out"):
    _args.add_argument(_name, type=Path)
ARGS = _args.parse_args()
PUB, RAW, GEN, OUT = ARGS.published, ARGS.base, ARGS.generated, ARGS.out
# Unit file → its directory in the oas2tosca layout (others are api/<unit>).
RAWFILE = {"meta": "apimachinery/pkg/apis/meta", "resource": "apimachinery/pkg/api/resource",
           "runtime": "apimachinery/pkg/runtime", "intstr": "apimachinery/pkg/util/intstr"}
SECTIONS = ("data_types", "capability_types", "relationship_types", "interface_types",
            "artifact_types", "node_types", "group_types", "policy_types")
# External profile imports belong only to the files with hand-written additions.
EXTERNAL_IMPORT_FILES = {"core", "apps"}
# The base types the generator writes (--base-types), finished by tools/rules.yaml.
# Which of them a resource derives from is the generator's: a hand-written
# derived_from naming one of them is not reapplied, and a hand-written type of
# that name gives way to the generated one.
GENERATED_BASES = {"Resource", "NamespacedResource"}

# Hand edits NOT reapplied when moving from oas2tosca: replaced by what any2tosca
# generates, or accidental.
MIGRATION_DROP_TYPES = {
    ("core", "data_types", "PodTemplate"),            # pod-template data type: generated PodTemplateSpec
    ("core", "data_types", "PersistentVolumeClaim"),  # duplicate of the node type: generated ...Value
}
MIGRATION_IGNORE_MEMBER_EDITS = {
    ("core", "PodSpec", "topologySpreadConstraints"),   # renamed by a find-and-replace
    ("core", "PodSpec", "topologySpreadValidation"),
    ("storage", "VolumeAttributesClass", "driverName"),  # required Kubernetes field
    ("core", "PodTemplateSpec", "metadata"),            # metadata removed from data types
    ("core", "PersistentVolumeClaimTemplate", "metadata"),
    ("apps", "DaemonSetSpec", "template"),              # retyped to the PodTemplate data type
    ("apps", "DeploymentSpec", "template"),
    ("apps", "StatefulSetSpec", "template"),
    ("apps", "ReplicaSetSpec", "template"),
}

DROP_TYPES = MIGRATION_DROP_TYPES if ARGS.from_oas2tosca else set()
IGNORE_MEMBER_EDITS = MIGRATION_IGNORE_MEMBER_EDITS if ARGS.from_oas2tosca else set()

report = []


def strip(v):
    """A member definition without description and v1.3/v2.0 range-check noise."""
    if isinstance(v, dict):
        return {k: strip(x) for k, x in v.items() if k not in ("description", "constraints", "validation")}
    if isinstance(v, list):
        return [strip(x) for x in v]
    return v


def load(path):
    return yaml.safe_load(path.read_text()) if path.exists() else {}


def merge_type(unit, name, base, theirs, ours):
    """Reapply the hand edits of one type onto ours."""
    for k in set(base) | set(theirs):
        if k in ("description", "properties", "attributes", "metadata"):
            continue
        if k == "derived_from" and str(theirs.get(k, "")).split(":")[-1] in GENERATED_BASES:
            if theirs.get(k) != ours.get(k):
                report.append(f"{unit}:{name}: derives from {ours.get(k)} (generated), "
                              f"not {theirs.get(k)}")
            continue
        if theirs.get(k) != base.get(k):
            if k in theirs:
                ours[k] = copy.deepcopy(theirs[k])
            else:
                ours.pop(k, None)
    # A member is a property or an attribute; base may declare it as either
    # (oas2tosca output has properties only; any2tosca output declares status
    # as an attribute).
    bp, ba = base.get("properties") or {}, base.get("attributes") or {}
    tp, ta = theirs.get("properties") or {}, theirs.get("attributes") or {}
    op, oa = ours.setdefault("properties", {}), ours.setdefault("attributes", {})
    for m in sorted(set(bp) | set(ba) | set(tp) | set(ta)):
        if (unit, name, m) in IGNORE_MEMBER_EDITS:
            continue
        b = bp.get(m) if m in bp else ba.get(m)
        b_is_attribute = m not in bp and m in ba
        if m in tp:
            if not b_is_attribute and strip(tp[m]) == strip(b):
                continue
            op[m] = copy.deepcopy(tp[m]); oa.pop(m, None)
            report.append(f"{unit}:{name}.{m}: hand-written property")
        elif m in ta:
            if b_is_attribute and strip(ta[m]) == strip(b):
                continue        # unchanged attribute: ours wins
            bb = {k: v for k, v in strip(b or {}).items() if k != "required"}
            if not b_is_attribute and b is not None and strip(ta[m]) == bb:
                continue        # property → attribute: the generator does this now
            oa[m] = copy.deepcopy(ta[m]); op.pop(m, None)
            report.append(f"{unit}:{name}.{m}: hand-written attribute")
        elif b is not None:
            op.pop(m, None); oa.pop(m, None)
            report.append(f"{unit}:{name}.{m}: removed by hand")
    for k in ("properties", "attributes"):
        if not ours[k]:
            del ours[k]


def ordered_type(t):
    order = ["description", "derived_from", "version", "metadata", "properties", "attributes",
             "requirements", "capabilities", "interfaces", "artifacts", "valid_target_types",
             "valid_source_types", "valid_capability_types"]
    return {k: t[k] for k in order if k in t} | {k: v for k, v in t.items() if k not in order}


def merge_file(unit, pub, raw, gen):
    out = copy.deepcopy(gen)
    raw_types = {}
    for sec in ("node_types", "data_types"):
        for n, t in (raw.get(sec) or {}).items():
            raw_types[n] = (sec, t or {})
    gen_sec_of = {n: sec for sec in SECTIONS for n in (gen.get(sec) or {})}

    # Imports: the published external (profile) imports first, then the generated ones;
    # those tools/rules.yaml already adds are not repeated.
    external = [i for i in pub.get("imports") or [] if isinstance(i, dict) and "profile" in i
                and i not in (gen.get("imports") or [])]
    if unit in EXTERNAL_IMPORT_FILES and external:
        out["imports"] = external + (gen.get("imports") or [])

    handwritten: dict[str, dict] = {}
    for sec in SECTIONS:
        for name, theirs in (pub.get(sec) or {}).items():
            theirs = theirs or {}
            if (unit, sec, name) in DROP_TYPES:
                report.append(f"{unit}:{name} ({sec}): hand-written type dropped")
                continue
            if name not in raw_types and name in GENERATED_BASES and name in gen_sec_of:
                report.append(f"{unit}:{name} ({sec}): now generated; the hand-written type is dropped")
                continue
            if name not in raw_types:
                # A hand-written type: carried over as it is (placed below).
                handwritten.setdefault(sec, {})[name] = copy.deepcopy(theirs)
                report.append(f"{unit}:{name} ({sec}): hand-written type")
                continue
            base_sec, base = raw_types[name]
            ours_sec = gen_sec_of.get(name)
            if ours_sec is None:
                if strip(theirs) != strip(base):
                    report.append(f"{unit}:{name}: hand-edited, but no longer generated; dropped")
                else:
                    report.append(f"{unit}:{name}: no longer generated")
                continue
            if ours_sec != sec:
                report.append(f"{unit}:{name}: generated as {ours_sec}, published as {sec}; hand edits not reapplied")
                continue
            merge_type(unit, name, base, theirs, out[sec][name])
    # Hand-written types first in their section, in published order; then generated types.
    for sec, types in handwritten.items():
        out[sec] = types | {k: v for k, v in (out.get(sec) or {}).items() if k not in types}
    for sec in SECTIONS:
        if sec in out:
            out[sec] = {n: ordered_type(t) for n, t in out[sec].items()}
    # Sibling imports the reapplied hand edits need (rbac derives from core:Resource).
    have = {i.get("namespace") for i in out.get("imports") or [] if isinstance(i, dict)}
    text = dump({s: out.get(s) for s in SECTIONS})
    for i in pub.get("imports") or []:
        if isinstance(i, dict) and "url" in i and i.get("namespace") not in have \
                and f"{i['namespace']}:" in text:
            out.setdefault("imports", []).append(copy.deepcopy(i))
            report.append(f"{unit}: import {i['url']} as {i['namespace']} (used by hand edits)")
    top = ["tosca_definitions_version", "description", "imports"] + list(SECTIONS)
    return {k: out[k] for k in top if k in out}


# Flow style for function calls ({$get_property: [...]}) and short scalar lists.
class Dumper(yu._dumper):
    pass


def _dict(dumper, data):
    flow = len(data) == 1 and isinstance(next(iter(data)), str) and next(iter(data)).startswith("$")
    return dumper.represent_mapping("tag:yaml.org,2002:map", data, flow_style=flow or None)


def _list(dumper, data):
    flow = all(not isinstance(x, (dict, list)) or (isinstance(x, dict) and len(x) == 1
               and str(next(iter(x))).startswith("$")) for x in data) and len(str(data)) < 80
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=flow or None)


Dumper.add_representer(dict, _dict)
Dumper.add_representer(list, _list)


def fold(v):
    """Long descriptions in folded style (>-), as generated."""
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if k == "description" and isinstance(x, str):
                # oas2tosca folded URLs at hyphens ("api- conventions.md").
                x = x.replace("sig-architecture/api- conventions", "sig-architecture/api-conventions")
                out[k] = FoldedStr(x) if len(x) > 60 else x
            else:
                out[k] = fold(x)
        return out
    if isinstance(v, list):
        return [fold(x) for x in v]
    return v


def dump(doc):
    doc = fold(doc)
    return yaml.dump(doc, Dumper=Dumper, default_flow_style=False, sort_keys=False,
                     allow_unicode=True, width=88)


OUT.mkdir(parents=True, exist_ok=True)
for gen_file in sorted(GEN.glob("*.yaml")):
    unit = gen_file.stem
    if unit == "profile":
        continue
    gen = load(gen_file)
    pub_file = PUB / f"{unit}.yaml"
    if pub_file.exists():
        if ARGS.from_oas2tosca:
            raw = load(RAW / RAWFILE.get(unit, f"api/{unit}") / "profile.yaml")
        else:
            raw = load(RAW / f"{unit}.yaml")
        doc = merge_file(unit, load(pub_file), raw, gen)
    else:
        doc = gen
    (OUT / f"{unit}.yaml").write_text(dump(doc))

# profile.yaml: the published header, with the generated profile name (the
# Kubernetes version the generator converted) and the generated imports.
pub_profile, gen_profile = load(PUB / "profile.yaml"), load(GEN / "profile.yaml")
if gen_profile.get("profile"):
    pub_profile["profile"] = gen_profile["profile"]
pub_profile["imports"] = gen_profile["imports"]
(OUT / "profile.yaml").write_text(dump(pub_profile))
for keep in ("TOSCA.meta", "README.md", "GENERATING.md"):
    shutil.copy(PUB / keep, OUT / keep)
shutil.copytree(PUB / "artifacts", OUT / "artifacts", dirs_exist_ok=True)

for line in report:
    print(line)

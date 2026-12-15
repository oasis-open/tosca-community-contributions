# Giving Each Test Case Its Context

*Drafted with an AI assistant (Claude); reviewed and submitted by Chris Lauwers.*

**Status:** Proposal — for discussion. Tracked as I74.
**Audience:** TOSCA Community; contributors to the test suite.
**Purpose:** Restructure the test suite so that each case is validated, and later deployed, with
the context it needs, without converting every case into a directory of its own; and take the
specification's examples out of it, since they serve a different purpose.

**Related documents:** [framework](framework.md) · [validation](validation.md) ·
[conformance-clauses](conformance-clauses.md) · [wrapper documentation](../tools/wrappers/README.md)

---

## The problem

A case under `tosca_2_0/` is a TOSCA file in a directory it shares with other cases, beside a
pytest file of the same name that runs the wrapper on it and asserts a return code. Many cases are
specification snippets that declare only types or functions, with neither a `profile:` name nor a
`service_template`.

That structure gives a processor no context:

- **Artifacts and imports have nothing to resolve against.** Validated as a bare file, a case that
  names `scripts/sqrt.py` has no archive around it, so `tosca-validate` reports the file as not
  found for every function-definition case, whatever is placed beside it. The earlier Ubicity
  wrappers wrote a `TOSCA.meta` next to the case and validated the directory as a CSAR; the
  `tosca-core` wrapper passes the bare file.
- **Wrapped as a CSAR, a snippet meets a processor's restrictions rather than the
  specification's.** The specification lets `Entry-Definitions` name any TOSCA definitions file
  ("the TOSCA definitions file that SHOULD be used as entry point"), and a file of definitions
  only is one. Some processors nonetheless refuse a CSAR whose entry definitions declare neither a
  profile nor a service template, as `tosca-core` 1.1 does, so such a snippet fails as fatal for a
  reason that has nothing to do with what it tests. That refusal is the processor's deviation, to
  be recorded as item 6 describes, not a property of the case.
- **Writing into the shared directory is unsafe.** A generated `TOSCA.meta` beside one case is
  seen by its neighbours, collides when cases run in parallel, and could delete a `TOSCA.meta` a
  directory holds on purpose.
- **Nothing anticipates deployment.** [validation](validation.md) defines Levels 2 and 3, a
  representation model and real deployments, and a case that deploys needs inputs, cleanup and an
  archive of its own. The current structure has nowhere to say any of that.
- **The pytest files are boilerplate.** Each of the 422 repeats the same wrapper lookup and differs
  in one number, the expected return code, which the file name already implies.
- **A third of the cases are the specification's own examples.** 149 of the 422 are its snippets,
  named `s<number>.yaml` after the example they reproduce. An example illustrates a construct in
  the text, and is often a fragment that cannot stand alone; a conformance case states one
  expectation about a processor. Asking whether the specification's examples are valid TOSCA is a
  question about the specification, already open as
  [tosca-specs#56](https://github.com/oasis-tcs/tosca-specs/issues/56), *Validate all TOSCA
  examples*, and a processor that rejects a fragment the text never meant to be complete is not
  thereby non-conformant.

The suite for one orchestrator, Ubicity's, solves this by making every case a directory: a CSAR
with a `main.yaml`, its inputs and a `TOSCA.meta`. That is right for cases that deploy, and more
than a specification snippet needs; applied wholesale to 422 cases in 237 directories it would be
expensive and would hide the snippets' relation to the specification.

## The proposal

### 0. The specification's examples leave the suite

The `s<number>.yaml` cases, and their `s<number>a.yaml` variants, move out of `tosca_2_0/` to a
collection of their own beside the specification work, where validating them serves
tosca-specs#56: whether each example is complete and valid, reported as a finding about the text
rather than a verdict on a processor. Where an example was the only case covering a section, the
coverage is restored by a case written for the purpose, with the expectation stated, and the
[conformance-clauses](conformance-clauses.md) counts are rerun. The suite that remains, 273 cases,
is the one the rest of this proposal restructures. Of those, 103 declare a service template and 2 a
profile; the other 168 declare definitions only, so the `snippet` kind below is still needed.

**Separate the case from the context it runs in. A case says what it is and what it expects; one
runner builds its context and asks the processor the right question.**

### 1. One parametrized test

A `conftest.py` under `tests/` discovers the cases and runs each through one parametrized test, in
place of a generated pytest file per case. A case is a TOSCA file, or a directory holding a CSAR's
contents, as now. Its expected result moves from the pytest file into the case's description
(item 2). A case that needs custom logic, such as building a CSAR on the fly, keeps a pytest file
of its own, and the runner leaves it alone.

### 2. Each case says what it is, inferred where it can be

Every case has a **kind**:

| Kind | What it is | How the runner treats it |
|---|---|---|
| `snippet` | definitions only, neither `profile:` nor `service_template` | a definitions file, with its declared support files |
| `profile` | declares a `profile:` name | a CSAR whose entry definitions are the profile |
| `service` | declares a `service_template` | a CSAR whose entry definitions are the service template |
| `csar` | a directory or archive with its own `TOSCA.meta` | as given |

and an **expected result** per level. Both are inferred by default: the kind from the file's
content, and the Level 1 result from the naming convention [framework](framework.md) already
uses, a name ending `-inv` or containing `invalid` being expected to fail. Most cases therefore
need nothing added. Only the exceptions carry a short description beside the case:

```yaml
# function-definitions-python.case.yaml
kind: snippet
support: [scripts/my.py]
expect:
  level1: accept
markers: [clause2, C2.2]
```

### 3. The runner builds the context, never in the shared directory

For each case the runner creates a temporary directory, copies the case and the support files it
names into it, and for a `profile` or `service` writes the `TOSCA.meta` there. The shared
directories are only read, so cases run in parallel safely (`pytest -n auto`), and a profile or
service is validated as the CSAR a user would actually hand to an orchestrator.

### 4. Levels as steps a case opts into

Level 1, accept or reject, runs for every case. Levels 2 and 3 run only for cases that declare
them:

```yaml
# operation-definition-outputs.case.yaml
kind: service
expect:
  level1: accept
  level2: { outputs: { port: 8080 } }
  level3: deploy
inputs: operation-definition-outputs.inputs.yaml
```

A case that deploys becomes a directory of its own, as in Ubicity's suite, when it needs inputs or
artifacts that are its alone; a snippet stays a single file. The cost of a directory is paid only
where the case needs one.

### 5. A wider wrapper contract

The wrapper gains operations, each keeping today's return codes: `version` (#416), `validate`,
`outputs`, `deploy` and `delete`. A processor implements the operations it supports, and the
runner reports a level whose operation is missing as skipped rather than failed, so a validator
such as `tosca-core` and an orchestrator run the same suite.

### 6. Known deviations, per processor, in one file

```yaml
# expectations/tosca-core.yaml
functions/functions.yaml:
  level1: reject
  reason: refuses a definitions-only file as entry definitions, which the specification allows
  issue: "#nnn"
```

The runner turns each entry into an expected failure with its reason, rather than an edited test
or a skipped one. This is how "the suite passes on every implementation, or the differences are
explained" becomes something a run demonstrates, and where the open test-case issues from the
2026-05-28 run would go once triaged.

### 7. Support files in one place

`tests/support/` holds the scripts, placeholder artifacts and imported files that cases name, and
the external profiles a processor needs (#327), passed to it as a catalog. Placeholders stop being
scattered beside the cases that use them.

### 8. Profiles as cases of their own

The community profiles under `profiles/` become `profile` cases (#417), limited to TOSCA 2.0 and
reported apart from `tosca_2_0/`, since a failure there may be the profile's rather than the
processor's.

### 9. Markers from the same description

The clause, statement and level markers proposed in [conformance-clauses](conformance-clauses.md)
are read from the same description, inferred from the case's directory where the clause mapping
gives one, so `pytest -m clause2` and a per-statement report need nothing further.

## Migration

1. **Move the specification's examples out** (item 0), noting the sections left without a case
   and writing cases for them.
2. **Add the `conftest.py` and runner**, inferring every case's kind and Level 1 result, while the
   existing pytest files keep running. Compare the two sets of results.
3. **Delete the generated pytest files** whose result the runner reproduces; keep the custom ones.
4. **Add descriptions only where a case differs from its default**: support files, a
   non-inferable result, a marker.
5. **Move known deviations into the expectations files.**
6. **Add Levels 2 and 3 case by case**, starting with the cases that are already service
   templates.

Nothing in this order leaves the suite unable to run.

## Open questions

- **Where the specification's examples go**: a directory of their own in this repository,
  reported apart from the suite, or the TC's repository with tosca-specs#56.
- **The description's form**: a sidecar file per case, as above, or one table per directory.
- **Whether a snippet's support files are copied or file checks are switched off** when a case
  declares none.
- **How Level 3 cleans up** after a deployment that fails part way, on a processor the suite does
  not control.
- **Whether the runner lives in this repository or is packaged**, so other suites can run the
  cases.

## Decision sought

Adopt items 0 to 9 and the migration order, with Paul Jordan, who maintains the
suite, deciding the open questions as the runner is built.

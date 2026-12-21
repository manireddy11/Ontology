# OntoForge

A lightweight, domain-independent ontology engineering toolkit for local RDF graphs. No API keys or external services required.

## Quick start

Python 3.10+ is required.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
ontoforge -i examples/enterprise.ttl stats
ontoforge -i examples/enterprise.ttl validate
ontoforge -i examples/enterprise.ttl infer -o inferred.ttl
ontoforge -i examples/enterprise.ttl query examples/employees.rq --infer
```

The synthetic enterprise example defines employees, engineers, departments and projects. Asha is explicitly an engineer; inference derives that she is also an employee and person. Department and project types follow from property ranges. The query returns Asha after inference.

## Features

- Load local Turtle and N-Triples files; repeat `-i` to merge graphs.
- Inspect triple, declared class and object property counts.
- Materialize transitive subclass/subproperty, type inheritance, property inheritance, domain and resource-range implications.
- Check disjoint-class membership and object/datatype property value kinds after inference.
- Export inferred graphs as Turtle; run SELECT and ASK queries with JSON results.

## Python API

```python
from ontoforge import load, infer, validate

graph = load(['examples/enterprise.ttl'])
print(infer(graph))
print(validate(graph))
```

## Limitations and security

This is a small subset of RDFS reasoning and explicit OWL consistency checks, not a complete OWL reasoner or SHACL validator. It does not enforce cardinality or datatype ranges, resolve imports, or guarantee overall ontology consistency. RDFS domain/range statements infer types rather than act as validation constraints. Only trusted local inputs and SPARQL queries should be used: RDFLib SPARQL can access external resources through SERVICE or dataset clauses. Do not expose the CLI to untrusted users. In-memory materialization is intended for small graphs.

Exit codes: 0 success, 1 validation violations, 2 usage or processing error.

## Development

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Contributions are welcome: add tests for behavior changes, document new features and keep sample data synthetic. Planned extensions include SHACL validation, graph visualization and a complete standards-compliant reasoning backend.

MIT licensed. Project name is provisional; no package registry publication is claimed.

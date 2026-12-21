"""Local RDF loading, limited RDFS inference and explicit consistency checks."""
from pathlib import Path
from rdflib import Graph, RDF, RDFS, OWL, URIRef, BNode, Literal


def load(paths):
    graph = Graph()
    for path in paths:
        path = Path(path)
        # Turtle and N-Triples avoid external JSON-LD context retrieval.
        fmt = {'.ttl': 'turtle', '.nt': 'nt'}.get(path.suffix.lower())
        if fmt is None:
            raise ValueError(f'Unsupported format: {path.suffix}')
        graph.parse(data=path.read_text(encoding='utf-8'), format=fmt, publicID=path.resolve().as_uri())
    return graph


def infer(graph):
    """Materialize a subset of RDFS rules; return number of added triples."""
    initial = len(graph)
    while True:
        before = len(graph)
        additions = set()
        for relation in (RDFS.subClassOf, RDFS.subPropertyOf):
            for a, b in graph.subject_objects(relation):
                for c in graph.objects(b, relation):
                    additions.add((a, relation, c))
        for s, p, o in list(graph):
            for parent in graph.objects(p, RDFS.subPropertyOf):
                if isinstance(parent, URIRef):
                    additions.add((s, parent, o))
            for domain in graph.objects(p, RDFS.domain):
                additions.add((s, RDF.type, domain))
            if isinstance(o, (URIRef, BNode)):
                for range_ in graph.objects(p, RDFS.range):
                    additions.add((o, RDF.type, range_))
            if p == RDF.type:
                for parent in graph.objects(o, RDFS.subClassOf):
                    additions.add((s, RDF.type, parent))
        for triple in additions:
            graph.add(triple)
        if len(graph) == before:
            return len(graph) - initial


def validate(graph):
    """Check explicit disjoint-class conflicts and literal/object mismatches."""
    errors = set()
    for a, b in graph.subject_objects(OWL.disjointWith):
        for entity in set(graph.subjects(RDF.type, a)) & set(graph.subjects(RDF.type, b)):
            errors.add(f'{entity}: belongs to disjoint classes {a} and {b}')
    for prop in graph.subjects(RDF.type, OWL.ObjectProperty):
        for subject, obj in graph.subject_objects(prop):
            if isinstance(obj, Literal):
                errors.add(f'{subject}: object property {prop} has literal value')
    for prop in graph.subjects(RDF.type, OWL.DatatypeProperty):
        for subject, obj in graph.subject_objects(prop):
            if not isinstance(obj, Literal):
                errors.add(f'{subject}: datatype property {prop} has resource value')
    return sorted(errors)

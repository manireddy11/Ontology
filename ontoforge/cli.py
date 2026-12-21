"""Command line entry point. Use only trusted local SPARQL queries."""
import argparse
import json
import sys
from pathlib import Path
from rdflib import RDF, OWL, RDFS
from .engine import load, infer, validate


def main(argv=None):
    parser = argparse.ArgumentParser(prog='ontoforge')
    parser.add_argument('--input', '-i', action='append', required=True, help='Local .ttl or .nt file; repeat to merge')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('stats')
    sub.add_parser('validate')
    reason = sub.add_parser('infer')
    reason.add_argument('--output', '-o', required=True)
    query = sub.add_parser('query')
    query.add_argument('file', help='Trusted local SPARQL SELECT or ASK query')
    query.add_argument('--infer', action='store_true')
    args = parser.parse_args(argv)
    try:
        graph = load(args.input)
        if args.command == 'stats':
            print(json.dumps({'triples': len(graph), 'classes': len(set(graph.subjects(RDF.type, OWL.Class)) | set(graph.subjects(RDF.type, RDFS.Class))), 'object_properties': len(set(graph.subjects(RDF.type, OWL.ObjectProperty)))}, indent=2))
        elif args.command == 'validate':
            infer(graph)
            errors = validate(graph)
            print(json.dumps({'valid': not errors, 'errors': errors}, indent=2))
            return int(bool(errors))
        elif args.command == 'infer':
            added = infer(graph)
            graph.serialize(destination=args.output, format='turtle')
            print(json.dumps({'added_triples': added, 'total_triples': len(graph)}))
        else:
            if args.infer:
                infer(graph)
            result = graph.query(Path(args.file).read_text(encoding='utf-8'))
            if result.type not in ('SELECT', 'ASK'):
                raise ValueError('Only SELECT and ASK results are supported')
            print(result.serialize(format='json').decode('utf-8'))
        return 0
    except Exception as exc:
        print(f'ontoforge: {exc}', file=sys.stderr)
        return 2

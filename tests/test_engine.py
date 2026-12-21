import unittest
import tempfile
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from ontoforge import load, infer, validate
from ontoforge.cli import main
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json

EX = Namespace('https://example.org/ontoforge/enterprise#')
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'examples/enterprise.ttl'

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.g = load([DATA])
    def test_subclass(self):
        self.assertGreater(infer(self.g), 0)
        self.assertIn((EX.Asha, RDF.type, EX.Person), self.g)
    def test_range(self):
        infer(self.g)
        self.assertIn((EX.Platform, RDF.type, EX.Department), self.g)
    def test_idempotent(self):
        infer(self.g)
        self.assertEqual(infer(self.g), 0)
    def test_valid(self):
        infer(self.g)
        self.assertEqual(validate(self.g), [])
    def test_disjoint(self):
        self.g.add((EX.Asha, RDF.type, EX.Department))
        infer(self.g)
        self.assertTrue(any('disjoint' in e for e in validate(self.g)))
    def test_object_literal(self):
        self.g.add((EX.Asha, EX.worksIn, Literal('invalid')))
        self.assertTrue(any('literal' in e for e in validate(self.g)))
    def test_datatype_resource(self):
        self.g.add((EX.Asha, EX.name, EX.Platform))
        self.assertTrue(any('resource' in e for e in validate(self.g)))
    def test_subproperty(self):
        self.g.add((EX.worksIn, RDFS.subPropertyOf, EX.relatedTo))
        infer(self.g)
        self.assertIn((EX.Asha, EX.relatedTo, EX.Platform), self.g)
    def test_query(self):
        infer(self.g)
        self.assertEqual(len(list(self.g.query((ROOT/'examples/employees.rq').read_text()))), 1)
    def test_cli_stats(self):
        out = StringIO()
        with redirect_stdout(out):
            self.assertEqual(main(['-i',str(DATA),'stats']),0)
        self.assertGreater(json.loads(out.getvalue())['triples'],0)
    def test_cli_export(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(StringIO()):
            p = Path(d)/'out.ttl'
            self.assertEqual(main(['-i',str(DATA),'infer','-o',str(p)]),0)
            self.assertIn((EX.Asha,RDF.type,EX.Person),load([p]))
    def test_unsupported(self):
        with self.assertRaises(ValueError): load(['bad.jsonld'])
    def test_cli_missing(self):
        with redirect_stderr(StringIO()):
            self.assertEqual(main(['-i','missing.ttl','stats']),2)
    def test_invalid_exit(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(StringIO()):
            p = Path(d)/'bad.ttl'
            self.g.add((EX.Asha,RDF.type,EX.Department))
            self.g.serialize(destination=p,format='turtle')
            self.assertEqual(main(['-i',str(p),'validate']),1)

"""Stdlib-only behavioral tests; GenVM boundary is mocked, not live consensus."""
import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest

class UserError(Exception):
    pass

class Return:
    def __init__(self, calldata):
        self.calldata = calldata

class Contract:
    def __new__(cls, *args):
        obj = super().__new__(cls)
        for field in cls.__annotations__:
            setattr(obj, field, {})
        return obj

def identity(fn):
    return fn

class VM:
    UserError = UserError
    Return = Return
    def __init__(self):
        self.last_validator = None
    def run_nondet_unsafe(self, leader, validator):
        self.last_validator = validator
        value = leader()
        if not validator(Return(value)):
            raise UserError("Simulated consensus disagreement")
        return value

mock = types.ModuleType("genlayer")
mock.TreeMap = dict
mock.gl = types.SimpleNamespace(Contract=Contract,
    public=types.SimpleNamespace(write=identity, view=identity),
    message=types.SimpleNamespace(sender_address="alice"), vm=VM(),
    nondet=types.SimpleNamespace(exec_prompt=None))
sys.modules["genlayer"] = mock
spec = importlib.util.spec_from_file_location("obligation_trace",
    Path(__file__).resolve().parents[1] / "contracts/obligation_trace.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

OLD = "Customer must notify Provider within 30 days.\nProvider must encrypt records."
NEW = "Customer must notify Provider within 10 days.\nProvider must encrypt records."
PRESENT = {"status": "PRESENT", "clauses": [1], "parties": ["Customer"]}
ABSENT = {"status": "ABSENT", "clauses": [], "parties": []}
UNCERTAIN = {"status": "UNCERTAIN", "clauses": [], "parties": []}

def finding(old=PRESENT, new=PRESENT, facets=None):
    return {"old": old, "new": new, "facets": facets or []}

def parse(text):
    return json.loads(text)

class LogicTests(unittest.TestCase):
    def normal(self, result):
        return m.normalize_finding(result, m.clauses(OLD), m.clauses(NEW))
    def test_hash(self):
        self.assertEqual(m.digest("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    def test_added(self):
        self.assertEqual(self.normal(finding(ABSENT))["outcome"], "OBLIGATION_ADDED")
    def test_removed(self):
        self.assertEqual(self.normal(finding(new=ABSENT))["outcome"], "OBLIGATION_REMOVED")
    def test_modified(self):
        self.assertEqual(self.normal(finding(facets=["DEADLINE"]))["outcome"], "OBLIGATION_MODIFIED")
    def test_unchanged(self):
        self.assertEqual(self.normal(finding())["outcome"], "SEMANTICALLY_UNCHANGED")
    def test_uncertain(self):
        self.assertEqual(self.normal(finding(UNCERTAIN))["outcome"], "INSUFFICIENT_EVIDENCE")
    def test_both_absent(self):
        self.assertEqual(self.normal(finding(ABSENT, ABSENT))["outcome"], "INSUFFICIENT_EVIDENCE")
    def test_reject_unknown_line(self):
        with self.assertRaises(UserError):
            self.normal(finding(dict(PRESENT, clauses=[90])))
    def test_reject_boolean_line(self):
        with self.assertRaises(UserError):
            self.normal(finding(dict(PRESENT, clauses=[True])))
    def test_reject_duplicate_line(self):
        with self.assertRaises(UserError):
            self.normal(finding(dict(PRESENT, clauses=[1, 1])))
    def test_reject_fabricated_party(self):
        with self.assertRaises(UserError):
            self.normal(finding(dict(PRESENT, parties=["Government"])))
    def test_reject_present_without_evidence(self):
        with self.assertRaises(UserError):
            self.normal(finding(dict(PRESENT, clauses=[])))
    def test_reject_facet_on_absence(self):
        with self.assertRaises(UserError):
            self.normal(finding(ABSENT, facets=["ACTION"]))
    def test_reject_unknown_facet(self):
        with self.assertRaises(UserError):
            self.normal(finding(facets=["OTHER"]))
    def test_reject_duplicate_facet(self):
        with self.assertRaises(UserError):
            self.normal(finding(facets=["ACTION","ACTION"]))
    def test_reject_extra_field(self):
        with self.assertRaises(UserError):
            self.normal(dict(finding(), outcome="OBLIGATION_ADDED"))
    def test_canonical_order(self):
        first = self.normal(finding(facets=["ACTION", "DEADLINE"]))
        second = self.normal(finding(facets=["DEADLINE", "ACTION"]))
        self.assertEqual(m.canonical(first), m.canonical(second))
    def test_blank_lines_keep_number(self):
        self.assertEqual(m.clauses("First\n\nThird"), {"1": "First", "3": "Third"})

class StateTests(unittest.TestCase):
    def setUp(self):
        mock.gl.message.sender_address = "alice"
        mock.gl.nondet.exec_prompt = lambda *a, **k: finding(facets=["DEADLINE"])
        self.c = m.ObligationTrace()
        self.p = self.c.register_policy("Demo terms")
        self.old = self.c.register_version(self.p, "", OLD, m.digest(OLD), "demo/version-1")
        self.new = self.c.register_version(self.p, self.old, NEW, m.digest(NEW), "demo/version-2")
        self.t = self.c.register_topic(self.p, "Customer notification deadline")
    def assess(self):
        return self.c.assess(self.t, self.old, self.new)
    def test_version_metadata(self):
        self.assertEqual(parse(self.c.get_version(self.new))["sha256"], m.digest(NEW))
        self.assertEqual(parse(self.c.get_policy(self.p))["head"], self.new)
    def test_deterministic_ids(self):
        self.assertEqual(self.c.derive_policy_id("alice","Demo terms"), self.p)
        self.assertEqual(self.c.derive_version_id(self.p,self.old,m.digest(NEW)),self.new)
        self.assertEqual(self.c.derive_topic_id(self.p,"Customer notification deadline"),self.t)
    def test_duplicate_policy(self):
        with self.assertRaises(UserError):
            self.c.register_policy("Demo terms")
    def test_hash_mismatch(self):
        with self.assertRaises(UserError):
            self.c.register_version(self.p,self.new,"text",m.digest(NEW),"third")
    def test_stale_head(self):
        with self.assertRaises(UserError):
            self.c.register_version(self.p,self.old,"text",m.digest("text"),"third")
    def test_document_limit(self):
        text = "x"*12001
        with self.assertRaises(UserError):
            self.c.register_version(self.p,self.new,text,m.digest(text),"third")
    def test_line_limit(self):
        text = "\n".join(["x"]*81)
        with self.assertRaises(UserError):
            self.c.register_version(self.p,self.new,text,m.digest(text),"third")
    def test_non_owner(self):
        mock.gl.message.sender_address = "bob"
        with self.assertRaises(UserError):
            self.c.register_topic(self.p,"New topic")
        with self.assertRaises(UserError):
            self.c.register_version(self.p,self.new,"text",m.digest("text"),"third")
    def test_duplicate_topic(self):
        with self.assertRaises(UserError):
            self.c.register_topic(self.p,"Customer notification deadline")
    def test_assessment_evidence(self):
        a = self.assess()
        r = parse(self.c.get_assessment(a))
        self.assertEqual(r["finding"]["facets"], ["DEADLINE"])
        self.assertEqual(r["finding"]["old"]["evidence"][0]["quote"], OLD.splitlines()[0])
        self.assertEqual(r["finding"]["new"]["evidence"][0]["quote"], NEW.splitlines()[0])
        self.assertEqual(self.c.get_latest(self.t,self.old,self.new),a)
    def test_duplicate_assessment(self):
        self.assess()
        with self.assertRaises(UserError):
            self.assess()
    def test_wrong_order(self):
        with self.assertRaises(UserError):
            self.c.assess(self.t,self.new,self.old)
    def test_cross_policy(self):
        p2 = self.c.register_policy("Other")
        t2 = self.c.register_topic(p2,"Same topic")
        with self.assertRaises(UserError):
            self.c.assess(t2,self.old,self.new)
    def test_disagreement_no_state_write(self):
        responses = iter([finding(facets=["DEADLINE"]),finding()])
        mock.gl.nondet.exec_prompt = lambda *a,**kw: next(responses)
        with self.assertRaises(UserError):
            self.assess()
        self.assertEqual(self.c.get_latest(self.t,self.old,self.new),"")
        self.assertEqual(len(self.c.assessments),0)
    def test_validator_rejects_bad_leader(self):
        self.assess()
        v = mock.gl.vm.last_validator
        self.assertFalse(v(UserError("bad")))
        self.assertFalse(v(Return("{}")))
        self.assertFalse(v(Return("not JSON")))
    def test_reassessment_immutable(self):
        a = self.assess()
        prior = self.c.get_assessment(a)
        mock.gl.message.sender_address = "bob"
        b = self.c.reassess(a,"Review deadline exception")
        self.assertEqual(self.c.get_assessment(a),prior)
        self.assertEqual(parse(self.c.get_assessment(b))["previous"],a)
        self.assertEqual(parse(self.c.get_assessment(b))["round"],1)
        self.assertEqual(self.c.get_latest(self.t,self.old,self.new),b)
        with self.assertRaises(UserError):
            self.c.reassess(b,"Repeat")
    def test_stale_challenge(self):
        a = self.assess()
        self.c.reassess(a,"Check deadline")
        mock.gl.message.sender_address = "bob"
        with self.assertRaises(UserError):
            self.c.reassess(a,"Old assessment")
    def test_round_limit(self):
        a = self.assess()
        for user in ("bob","charlie","dana"):
            mock.gl.message.sender_address = user
            a = self.c.reassess(a,"Review")
        mock.gl.message.sender_address = "eve"
        with self.assertRaises(UserError):
            self.c.reassess(a,"Review again")

if __name__ == "__main__":
    unittest.main()

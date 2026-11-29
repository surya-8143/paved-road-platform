"""The live recovery probe must never touch foreign workloads or leave a failed probe paused."""
import contextlib
import io
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from deploy_free_plan import drift_probe

class AWSFailure(Exception):
    def __init__(self,code): self.response={"Error":{"Code":code}}

class Lambda:
    def __init__(self,code="TooManyRequestsException",owned=True):
        self.code=code; self.owned=owned; self.current=2; self.changes=[]
    def get_function_configuration(self,**kw): return {"FunctionArn":"fixture-arn"}
    def list_tags(self,**kw): return {"Tags":{"Project":"paved-road" if self.owned else "foreign","Service":"demo"}}
    def get_function_concurrency(self,**kw): return {"ReservedConcurrentExecutions":self.current}
    def put_function_concurrency(self,**kw):
        self.current=kw["ReservedConcurrentExecutions"]; self.changes.append(self.current)
    def invoke(self,**kw):
        if self.code: raise AWSFailure(self.code)
        return {"StatusCode":200}

class Session:
    def __init__(self,client): self.instance=client
    def client(self,name): return self.instance

class CloudRecovery(unittest.TestCase):
    def execute(self,client):
        fake=types.ModuleType("botocore.exceptions")
        fake.ClientError=AWSFailure
        with patch.dict(sys.modules,{"botocore.exceptions":fake}), patch("deploy_free_plan.write_json"), contextlib.redirect_stdout(io.StringIO()):
            drift_probe(Session(client),"demo",Path("unused.json"))

    def test_foreign_workload_is_never_modified(self):
        client=Lambda(owned=False)
        with self.assertRaises(ValueError): self.execute(client)
        self.assertEqual(client.changes,[])

    def test_unexpected_errors_and_accepted_invocations_restore_original_limit(self):
        for code in ("AccessDeniedException",None):
            client=Lambda(code=code)
            with self.assertRaises((AWSFailure,ValueError)): self.execute(client)
            self.assertEqual(client.changes,[0,2])

    def test_confirmed_throttle_leaves_documented_drift_for_saved_plan_repair(self):
        client=Lambda()
        self.execute(client)
        self.assertEqual(client.changes,[0])

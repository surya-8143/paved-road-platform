"""Lambda-only health verification still binds signatures, source identity and package bytes."""
import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("verify_release",Path(__file__).resolve().parents[1]/"scripts/verify_release.py")
verifier=importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)

class ReleaseVerification(unittest.TestCase):
    def fixture(self,root):
        (root/"lambda").mkdir()
        (root/"lambda/lambda.zip").write_bytes(b"test archive bytes")
        (root/"lambda/sbom.cdx.json").write_bytes(b"{}")
        release={"schema":1,"commit":"a"*40,"signer":"https://github.com/surya-8143/paved-road-platform/.github/workflows/build-scan-sign.yml@"+"b"*40,
                 "image":"ghcr.io/surya-8143/paved-road-demo-service@sha256:"+"c"*64,
                 "lambda_sha256":hashlib.sha256((root/"lambda/lambda.zip").read_bytes()).hexdigest(),
                 "lambda_sbom_sha256":hashlib.sha256(b"{}").hexdigest()}
        (root/"release.json").write_text(json.dumps(release))
        return ["verify_release.py",str(root),"--repository","surya-8143/paved-road-demo-service","--commit","a"*40,"--workflow-sha","b"*40,"--lambda-only"]

    def test_lambda_only_verifies_both_signatures_without_registry_calls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); args=self.fixture(root)
            with patch.object(sys,"argv",args),patch.object(verifier.subprocess,"run") as run,patch.object(verifier,"registry_manifest") as registry,contextlib.redirect_stdout(io.StringIO()):
                verifier.main()
                self.assertEqual(run.call_count,2)
                self.assertTrue(all(c.args[0][:2]==["cosign","verify-blob"] for c in run.call_args_list))
                registry.assert_not_called()

    def test_lambda_only_still_rejects_tampering_and_invalid_signatures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); args=self.fixture(root)
            (root/"lambda/lambda.zip").write_bytes(b"changed")
            with patch.object(sys,"argv",args),patch.object(verifier.subprocess,"run"),self.assertRaisesRegex(ValueError,"SHA256 mismatch"):
                verifier.main()
            with patch.object(sys,"argv",args),patch.object(verifier.subprocess,"run",side_effect=subprocess.CalledProcessError(1,"cosign")),self.assertRaises(subprocess.CalledProcessError):
                verifier.main()

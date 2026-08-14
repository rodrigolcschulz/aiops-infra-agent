import json
import tempfile
import unittest
from pathlib import Path
import subprocess

from src.agents.sre import SREAgent
from src.tools.kubernetes import KubernetesReadOnlyClient
from src.tools.runbooks import RunbookStore


class SREDiagnosisTests(unittest.TestCase):
    def test_diagnose_collects_evidence_and_proposes_dry_run(self) -> None:
        pod = {
            "status": {
                "phase": "Running",
                "containerStatuses": [
                    {"state": {"waiting": {"reason": "CrashLoopBackOff"}}}
                ],
            }
        }

        def runner(command, **kwargs):
            if command[1:3] == ["get", "pod"]:
                output = json.dumps(pod)
            elif command[1:3] == ["get", "events"]:
                output = json.dumps({"items": [{"reason": "BackOff"}]})
            else:
                output = "connection refused"
            return subprocess.CompletedProcess(command, 0, output, "")

        with tempfile.TemporaryDirectory() as directory:
            runbook_path = Path(directory) / "runbook_checkout-api.md"
            runbook_path.write_text("Restart the deployment after validation.", encoding="utf-8")
            incident = SREAgent().diagnose(
                namespace="aiops-demo",
                pod="checkout-api-123",
                service="checkout-api",
                kubernetes=KubernetesReadOnlyClient(runner=runner),
                runbooks=RunbookStore(Path(directory)),
            )

        self.assertEqual(incident.severity, "high")
        self.assertEqual(len(incident.evidence), 4)
        self.assertIn("CrashLoopBackOff", incident.symptoms[1])
        self.assertEqual(incident.recommended_actions[0].mode, "dry_run")
        self.assertTrue(incident.recommended_actions[0].approval_required)

    def test_runbook_rejects_path_traversal_name(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                RunbookStore(Path(directory)).get("../secrets")


if __name__ == "__main__":
    unittest.main()

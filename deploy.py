"""
Deployment & Post-Deploy Smoke Test Script (deploy.py)
------------------------------------------------------
1. Deploys app.py and deployment metadata to DEPLOY_DIR (default: ./deployed_app).
2. Starts the deployed copy on a local test port and verifies GET /health == 200 UP.
"""

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def deploy_artifacts(deploy_dir: Path) -> Path:
    deploy_dir.mkdir(parents=True, exist_ok=True)
    src_app = Path(__file__).resolve().parent / "app.py"
    dst_app = deploy_dir / "app.py"
    shutil.copy2(src_app, dst_app)

    metadata = {
        "service": "python-jenkins-demo",
        "build_number": os.environ.get("BUILD_NUMBER", "local"),
        "git_commit": os.environ.get("GIT_COMMIT", "local"),
        "deploy_env": os.environ.get("DEPLOY_ENV", "staging"),
        "deployed_at_utc": datetime.now(timezone.utc).isoformat(),
        "deployed_file": str(dst_app),
    }
    (deploy_dir / "deploy-info.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"[DEPLOY] Copied {src_app.name} -> {dst_app}")
    print(f"[DEPLOY] Wrote deployment metadata -> {deploy_dir / 'deploy-info.json'}")
    return dst_app


def smoke_test_deployed_app(deployed_app: Path, port: int = 5055) -> None:
    env = os.environ.copy()
    env["HOST"] = "127.0.0.1"
    env["PORT"] = str(port)
    env["DEPLOY_ENV"] = env.get("DEPLOY_ENV", "staging")

    proc = subprocess.Popen(
        [sys.executable, str(deployed_app)],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        health_url = f"http://127.0.0.1:{port}/health"
        last_err = None
        for _ in range(20):
            if proc.poll() is not None:
                out, err = proc.communicate(timeout=2)
                raise RuntimeError(f"Deployed app exited early (code {proc.returncode}): {out} {err}")
            try:
                with urllib.request.urlopen(health_url, timeout=2) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                    if resp.status == 200 and payload.get("status") == "UP":
                        print(f"[SMOKE TEST PASSED] {health_url} -> {json.dumps(payload)}")
                        return
            except Exception as exc:
                last_err = exc
                time.sleep(0.25)
        raise RuntimeError(f"Smoke test failed against {health_url}: {last_err}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main() -> int:
    deploy_dir = Path(os.environ.get("DEPLOY_DIR", "deployed_app")).resolve()
    smoke_port = int(os.environ.get("SMOKE_PORT", "5055"))
    deployed_app = deploy_artifacts(deploy_dir)
    smoke_test_deployed_app(deployed_app, port=smoke_port)
    print("[DEPLOY] Deployment and smoke test completed successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())

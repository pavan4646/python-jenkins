# Python Jenkins CI/CD Test & Deployment Demo

Zero-dependency Python 3 web service with automated unit/HTTP tests, JUnit XML reporting, deployment script, and a ready-to-run `Jenkinsfile`.

## Files
- `app.py` — Python HTTP web service (`/`, `/health`, `/api/calc?a=10&b=5`, default port `5050` so it never conflicts with Jenkins on `8080`)
- `test_app.py` — Automated unit + live HTTP endpoint tests (`unittest`)
- `run_tests.py` — Test runner that writes `test-results.xml` for Jenkins
- `deploy.py` — Copies build artifacts to `deployed_app/`, writes `deploy-info.json`, and runs an automated `/health` smoke test
- `Jenkinsfile` — 4-stage Declarative Jenkins Pipeline (Environment Check → Build/Syntax → Tests → Deploy & Smoke Test)

## Run Locally
```powershell
py run_tests.py
py deploy.py
py app.py
```
Then open `http://localhost:5050` (and `http://localhost:5050/health`).

## Setup in Jenkins (`http://localhost:8080`)
1. Push this repo to GitHub (`git add . && git commit -m "Add Python app, tests and Jenkinsfile" && git push -u origin main`).
2. Open **`http://localhost:8080`** → click **New Item** → enter name `python-jenkins-deploy` → choose **Pipeline** → **OK**.
3. Under **Pipeline**:
   - **Definition**: `Pipeline script from SCM`
   - **SCM**: `Git`
   - **Repository URL**: `https://github.com/pavan4646/python-jenkins.git`
   - **Branch Specifier**: `*/main`
   - **Script Path**: `Jenkinsfile`
4. Click **Save** → **Build Now**.

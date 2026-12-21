# Build, test and release a Flask wheel

The [completed application](reference-app/) contains the source, tests, packaging files, Dockerfile and workflow. Keep it separate from the new `flask-docker-ci-demo` folder you create in notebook 1. To check the completed application directly, run the following from this folder with Docker running.

```bash
docker build -t flask-ci-reference ./reference-app
docker run --rm flask-ci-reference python -m pytest -v
```

Expect all ten tests to pass.

## 1. Prepare Ubuntu

Build your own Python 3.12 service on Ubuntu 24.04. Keep these notebooks outside your repository. Copy this folder into your home directory, then open a terminal there.

```bash
sudo apt update
sudo apt install python3.12-venv git gh curl
python3.12 -m venv .venv-tools
.venv-tools/bin/python -m pip install notebook
.venv-tools/bin/jupyter notebook
```

Install [Docker Engine for Ubuntu](https://docs.docker.com/engine/install/ubuntu/) and run `docker version` to verify the server. Run `docker pull python:3.12-slim`.

## 2. Complete the notebooks in order

Write the application and tests yourself without AI assistance. Compare your code with the reference cells. Run terminal commands inside flask-docker-ci-demo after creating it.

1. [Initialize Git and connect GitHub](01_github_setup.ipynb)
2. [Write Flask, pytest and Docker files](02_flask_docker_setup.ipynb)
3. [Configure GitHub Actions](03_github_actions.ipynb)
4. [Push six changes, debug failures and release a wheel](04_ci_success_and_failure.ipynb)

The folder flask-docker-ci-demo contains app.py, routes.py, calculator.py, tests/, requirements.txt, requirements-dev.txt, Dockerfile, .dockerignore, .gitignore, .github/workflows/ci.yml, README.md, setup.py and pyproject.toml by the end.

## 3. Verify the finished repository

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -v
.venv/bin/python app.py
# Stop Flask before using the same port in Docker
docker build -t flask-ci-demo .
docker run --rm flask-ci-demo python -m pytest -v
docker run --rm -p 5000:5000 flask-ci-demo
```

In another terminal run curl with a quoted URL for each path.

```bash
curl "http://localhost:5000/"
curl "http://localhost:5000/health"
curl "http://localhost:5000/add?a=10&b=5"
curl "http://localhost:5000/subtract?a=10&b=5"
curl "http://localhost:5000/divide?a=10&b=2"
curl -i "http://localhost:5000/divide?a=10&b=0"
```

Each push triggers a fresh build. Add this status badge to your README after replacing the owner.

```markdown
![Flask Docker CI](https://github.com/YOUR_GITHUB_USERNAME/flask-docker-ci-demo/actions/workflows/ci.yml/badge.svg?branch=main)
```

```mermaid
flowchart TD
    A[Edit] --> B[Commit] --> C[Push] --> D[GitHub Actions]
    D --> E[Ubuntu runner] --> F[Docker build] --> G[Run pytest]
    G --> H{Passed?}
    H -->|Yes| I[CI success]
    H -->|No| J[Read failed logs] --> K[Fix code] --> B
```

## 4. Record each result as you work through notebook 4

1. Confirm your GitHub username and private repository. Explain why `git check-ignore -v logs/app.log .env` reports both paths.
2. Compare curl results with Flask client tests. Stop the server and repeat pytest inside Docker.
3. Match each push to its run using `git rev-parse HEAD`. Wait for each result before the next push.
4. Identify which tests exercise addition before and after writing the four new cases.
5. Save both failed logs. Record the assertion, expected value, actual value and offending line. Explain how the logs distinguish an image build failure from an HTTP response failure.
6. Verify both fixes and all ten passing tests. Install the wheel in a clean environment, verify the release asset and save the release URL with the six run links.

| Stage | SHA | Expected | Actual | URL |
|---|---|---|---|---|
| Initial | | PASS | | |
| Addition | | PASS | | |
| Subtraction defect | | FAIL | | |
| Subtraction fix | | PASS | | |
| Division defect | | FAIL | | |
| Division fix | | PASS | | |

## 5. Inspect history and repeat the exercise

```bash
git log --oneline --decorate
git tag --list 'stage-*'
git show stage-03-subtraction-fail:calculator.py
git diff stage-05-division-fail stage-06-division-fix -- routes.py
git worktree add --detach ../inspect-stage stage-03-subtraction-fail
```

Build and test from the separate worktree to replay the defect without moving main. To repeat all pushes, copy only the notebooks to a fresh folder and choose a new empty remote name in notebook 1.

## 6. Resolve common errors

- Check %pwd after restarting a kernel and return to the project before writing files.
- If Docker access fails, check daemon permissions. Stop any previous server occupying port 5000.
- For an unexpected pass, check git status, rebuild the image and run `.venv/bin/python -m pytest --collect-only`.
- For a missing run, check git remote -v, workflow path, indentation, Actions availability and pushed SHA.
- Resolve checkout or dependency errors before diagnosing a failed test.
- If imports fail, check py_modules and repeat the clean wheel installation outside the source folder.

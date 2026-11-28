# GitHub Workflow

## Branch model

- `main` is the protected production branch and accepts only reviewed release pull requests.
- `develop` is the protected integration branch for reviewed development work.
- `feature/<short-description>` branches start from `develop`, remain narrowly scoped, and merge back through a pull request.
- `fix/<short-description>` branches start from `develop` for isolated defect fixes.

Never force-push shared branches. Require a current review, passing required checks, linear/approved merge policy, and resolved conversations before merge. Branch protection, required reviewers/CODEOWNERS, signed-commit policy, and release tagging are repository settings still to be configured by an administrator.

## CI definition

`.github/workflows/ci.yml` runs on pull requests to `develop`/`main` and pushes to those branches. It runs:

- web dependency installation, ESLint, TypeScript type checking, Prettier validation, and production build;
- API locked dependency sync, Ruff lint/format checks, and pytest;
- Playwright tests with a CI-installed Chromium browser;
- npm production dependency audit and GitHub's pull-request dependency review.

The security audit is intentionally enforcing: it is not suppressed for known findings. At the time of this document, the repository's existing npm dependency audit findings need remediation before that job can be considered green. Dependency Review runs only for pull requests because it evaluates the proposed dependency diff. Action permissions are read-only by default, with the narrow pull-request permission required for Dependency Review. No workflow receives deployment or application secrets, including on pull requests.

The workflow pins reviewed immutable action commits for `checkout`, `setup-node`, `setup-uv`, and `dependency-review-action`, with the reviewed release noted inline. It also uses locked npm/uv dependencies. Maintainers must review and deliberately update action SHAs, then enable GitHub secret scanning/code scanning where the account plan supports them.

## Pull request and deployment procedure

Each pull request describes scope, validation, migration impact, security/privacy impact, and documentation changes. CI must use lockfiles (`npm ci`, `uv sync --locked`) and no production secrets. Changes involving authorization, billing, audit, uploads, storage, or migrations require an architecture/security review. A green `develop` release candidate is promoted to `main` via a separate reviewed pull request, then deployed according to `DEPLOYMENT.md`.

GitHub Actions does not push code, create releases, alter production data, or deploy automatically from an unreviewed branch. Deployment jobs may be added after protected GitHub Environments, approvals, scoped credentials, and rollback procedures exist.

The repository includes `.github/pull_request_template.md` and `CONTRIBUTING.md` to make validation, migration, security, and rollout impact explicit during review.

## Maintenance

Dependabot configuration proposes grouped, reviewable npm and Python dependency updates. Review lockfile changes, compatibility, security advisories, and test results before merge. Secret scanning, code scanning, protection rules, and environment approvals must be enabled in GitHub settings; their availability depends on the repository plan and administrator configuration.

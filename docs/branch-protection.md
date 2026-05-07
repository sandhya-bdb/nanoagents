# Branch Protection Setup

This document is for **org admins / maintainers** setting up the repository for the first time.

---

## What we protect

| Branch | Goal |
|---|---|
| `main` | Only receives squash-merges from `dev` via reviewed PRs. No direct pushes, no force-pushes, no deletion. |
| `dev` | CI must pass before any PR can merge into it. |

---

## Step 1 — Push the repo to GitHub

```bash
git remote add origin https://github.com/codebasics-community/nanoagents.git
git push -u origin main
git checkout -b dev
git push -u origin dev
```

Set `dev` as the **default branch** in GitHub:  
`Repo settings → General → Default branch → Switch to dev`

---

## Step 2 — Import the main-branch ruleset

GitHub Rulesets are more powerful than classic branch protection rules and work at the org level.

1. Go to `Repo settings → Rules → Rulesets`.
2. Click **New ruleset → Import a ruleset**.
3. Upload `.github/rulesets/main-protection.json`.
4. Click **Create**.

**What the ruleset enforces on `main`:**

| Rule | Effect |
|---|---|
| Deletion blocked | No one can delete `main`, not even admins |
| No force-push | History is append-only |
| Required linear history | Squash or rebase merges only — no merge commits |
| PR required | Direct pushes blocked for everyone |
| 1 approving review required | At least one team member must approve |
| Code owner review required | Approver must be in `CODEOWNERS` |
| Stale reviews dismissed | Approval resets if new commits are pushed |
| All threads resolved | No unresolved review comments at merge time |
| CI must pass (all 3 Python versions) | `Lint & Test (3.11/3.12/3.13)` must be green |

> **Admin bypass**: By default, GitHub Rulesets do **not** automatically exempt admins.  
> If you need an emergency direct push, temporarily set the ruleset to `Evaluate` mode, push, then re-enable `Active`.

---

## Step 3 — Grant repository access to the maintainer

`CODEOWNERS` references `@tnahddisttud` directly (no team required for a single maintainer).

1. Go to `Repo settings → Collaborators and teams`.
2. Add `tnahddisttud` with **Maintain** access.

When more maintainers join, add them to `CODEOWNERS` alongside `@tnahddisttud` or migrate to a GitHub team.

---

## Step 4 — Protect `dev` with a classic branch protection rule

`dev` doesn't need the full ruleset — just CI gating:

1. `Repo settings → Branches → Add branch protection rule`.
2. Branch name pattern: `dev`.
3. Enable:
   - ✅ Require a pull request before merging (0 approvals — fast inner loop)
   - ✅ Require status checks to pass before merging
     - Add: `Lint & Test (3.11)`, `Lint & Test (3.12)`, `Lint & Test (3.13)`
   - ✅ Require branches to be up to date before merging
   - ✅ Do not allow bypassing the above settings

---

## Verification

After setup, verify with this checklist:

```
[ ] Direct push to main is rejected (test with: git push origin HEAD:main)
[ ] Direct push to dev is rejected
[ ] A PR from feat/* → dev shows CI checks as required
[ ] A PR from dev → main shows both CI + code owner review as required
[ ] main branch cannot be deleted from the GitHub UI
```

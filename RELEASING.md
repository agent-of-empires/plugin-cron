# Releasing

Before enabling releases, a repository administrator must:

1. Configure the `release` environment with required maintainer reviewers,
   prevent self-review, and disable administrator bypass. Store
   `AOE_FEATURED_PR_TOKEN` only as a secret in that environment, if used.
2. Activate a tag ruleset covering `refs/tags/v*` without exclusions. Restrict
   updates and deletions, allow creation, and do not give any actor bypass.
   This protects the tag from creation through publication; a final tag check
   alone cannot make the publish request conditional on an existing tag's SHA.
3. Set the squash merge commit subject default to the PR title, or copy the
   exact linted PR title into the squash subject at merge time. This also
   applies to one-commit PRs.
4. Set the repository Actions variable `RELEASE_POLICY_READY=true` after
   checking the protections. Unset it before relaxing either protection.
   The workflow checks visible rules; GitHub may hide bypass settings from
   the workflow token, so the variable records the administrator's check.

Release Please opens a PR with the next version and changelog. If GitHub
requests approval to run the bot's checks, select **Approve workflows to run**
on the latest commit. Review the versions and changelog and merge after CI passes.

The merge tags the release commit and creates a draft. The `release` environment
applies before publication. GitHub Actions checks that exact commit, then
uploads the release assets and publishes. If checks or upload fail, retry the
unpublished draft with `gh workflow run release.yml --ref main -f tag=vX.Y.Z`.
Do not move release tags.

The workflow keeps existing assets only if their names and digests match.
If it finds unexpected or invalid assets, a maintainer must inspect the draft
before retrying. Older stable drafts can publish without taking over Latest.

If Release Please fails before creating a draft, fix the failure and rerun
**Release Please** from `main` (`gh workflow run release-please.yml --ref main`).
Use `release.yml` only after a draft exists. If a tag exists but the draft
cannot be recovered, leave the tag unchanged and ask a maintainer to recover
the draft for that exact commit.

If workflow files changed after the draft was cut, the built-in token cannot
publish it. Leave the draft and its assets unchanged. A release maintainer must:

1. Confirm the draft and its tag identify the same commit on protected `main`.
2. Re-run the release checks against that exact commit in a read-only job. Verify
   the expected asset names and SHA-256 digests against those build outputs.
3. After the required approval, publish the existing draft in GitHub with an
   identity authorized to update releases for that commit. Do not move the tag
   or mark an older release as Latest.

The post-release job uses the `release` environment secret
`AOE_FEATURED_PR_TOKEN` to open a PR in Agent of Empires pinning this version
in `plugins/featured.toml`. If the secret is unset, pin the release by hand
only after checking the published tag still resolves to the commit in the
release notes. Installation requires an AoE build that includes the merged pin.

Require **Validate prospective release versions** on the release PR. The check
compares the proposed release title against `Cargo.toml`, `Cargo.lock`,
`aoe-plugin.toml`, and the Release Please manifest. The preparation workflow
checks the merged version again before Release Please can create a tag.
The release includes a source archive, its SHA-256 and the tested commit.

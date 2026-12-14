# Deploying to Cloudflare

Deployment runs from GitHub Actions (`.github/workflows/deploy.yml`). Nothing is deployed from a
laptop.

| Environment | Trigger | Gateway | Engine | URL |
| --- | --- | --- | --- | --- |
| staging | every push to `main` | `calcbasis-gateway-staging` | `calcbasis-engine-staging` | `https://staging-mcp.calcbasis.com/mcp` |
| production | manual: Actions → Deploy → Run workflow → `production` | `calcbasis-gateway` | `calcbasis-engine` | `https://mcp.calcbasis.com/mcp` |

The engine Worker has no public URL. Only the gateway can call it, through a Service Binding.

## One-time setup

The workflow needs two repository secrets. Until they exist it skips the deployment with a warning.

### 1. Create a Cloudflare API token

1. Open the Cloudflare dashboard → profile icon → **My Profile** → **API Tokens** → **Create Token**.
2. Choose the **Edit Cloudflare Workers** template.
3. Narrow it down:
   - **Account Resources**: Include → the account that owns `calcbasis.com`.
   - **Zone Resources**: Include → Specific zone → `calcbasis.com`.
4. **Continue to summary** → **Create Token**, then copy the token. It is shown only once.

If the first deployment fails while attaching the custom domain with a permission error, edit the
token and add **Zone → DNS → Edit** for `calcbasis.com`.

### 2. Find the account ID

Cloudflare dashboard → **Workers & Pages** → the **Account ID** is shown in the right-hand column.

### 3. Add both as GitHub secrets

Repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**:

| Name | Value |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` | the token from step 1 |
| `CLOUDFLARE_ACCOUNT_ID` | the account ID from step 2 |

Never put the token in an issue, a chat or a file in the repository.

## What a deployment does

1. Runs the unit tests and all verification cases. A failure stops the deployment.
2. Copies the engine packages into the Python Worker (`scripts/bundle_engine.py`).
3. Deploys the engine, then the gateway. Cloudflare creates the DNS record and certificate for the
   custom domain on the first deployment.
4. Runs the MCP smoke test against the deployed URL and writes latency numbers to the run summary.

## Connecting a client

```bash
claude mcp add --transport http calcbasis https://staging-mcp.calcbasis.com/mcp
```

## Running the Workers locally

```bash
python3 scripts/bundle_engine.py
(cd workers/engine && npm ci && uv sync && uv run pywrangler sync)
(cd workers/gateway && npm ci && npx wrangler dev -c wrangler.jsonc -c ../engine/wrangler.jsonc)
node scripts/mcp_smoke.mjs http://127.0.0.1:8787
```

## Letting the gateway file problem reports

The `report_issue` tool turns a report from an agent into a public issue in this repository (see
[reporting-problems.md](reporting-problems.md)). Without a token the tool still answers: it returns a link to
the pre-filled issue form, and the user submits it. To let the gateway file the issue itself:

1. Create a fine-grained personal access token on GitHub: profile picture, **Settings**, **Developer
   settings**, **Personal access tokens**, **Fine-grained tokens**, **Generate new token**.
   - Resource owner: the organization that owns the repository.
   - Repository access: **Only select repositories**, and pick this repository alone.
   - Permissions: **Repository permissions**, **Issues**: **Read and write**. Nothing else (GitHub adds
     read access to metadata by itself).
   - Issues filed with the token appear under the account that created it. A separate bot account keeps
     them apart from a person's own issues.
2. Add it as the repository secret `ISSUE_REPORTS_GITHUB_TOKEN` (**Settings**, **Secrets and variables**,
   **Actions**). Do not paste it anywhere else.
3. The next deployment copies it into the gateway as the Worker secret `GITHUB_ISSUES_TOKEN`.

Limits that keep the tracker usable: three reports a minute from one address (the `REPORT_LIMITER` binding in
`workers/gateway/wrangler.jsonc`), 40 issues in any 24 hours over all callers and no second issue for a report
that is already open (`workers/gateway/src/report.ts`), and length limits on every field
(`calcbasis/issue_report.py`). Past a limit the caller gets the link instead.

## Loading a pack from outside this repository

The engine can load packs that are not part of this repository (for example a closed-tier pack kept in a
private repository). Nothing in this repository imports such a pack by name.

- Locally and in the stdio server, a pack is found through the `calcbasis.packs` entry point group once it
  is installed in the same environment.
- For the Python Worker, pass the pack's package directory to the bundling script before deploying:
  `python3 scripts/bundle_engine.py --extra-src /path/to/src/some_pack`. The directory is copied next to the
  open packages and listed in `workers/engine/src/extra_packs.py`, which the Worker imports at start-up.
  Do not commit the copied directory or the changed `extra_packs.py`.
- A calculation registered by such a pack takes the place of the catalog-only ("planned") entry with the
  same id, whichever pack is imported first. From then on it is listed, described and run like any other.

The deploy workflow includes the closed-tier pack by default: on every push to main, and on a manual run
unless "closed_pack" is unticked ("closed_pack_ref" selects the branch, tag or commit of the private repository,
`main` by default). It needs the repository secret `CALCBASIS_PRO_READ_TOKEN`: a fine-grained personal access
token limited to the private repository with read-only "Contents" permission. Without the secret (for example
in a fork) the open packs are deployed alone and the run says so. The verification cases of the closed-tier
pack run in its own repository, not here.

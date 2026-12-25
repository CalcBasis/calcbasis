# Deploying to Cloudflare

Deployment runs from GitHub Actions (`.github/workflows/deploy.yml`). Nothing is deployed from a
laptop.

| Trigger | Gateway | Engine | URL |
| --- | --- | --- | --- |
| every push to `main` (or by hand: Actions → Deploy → Run workflow) | `calcbasis-gateway` | `calcbasis-engine` | `https://mcp.calcbasis.com/mcp` |

There is one deployment and no staging copy. A change is tested before it merges (CI runs the gateway
and the Python engine locally in `workerd`, with the MCP smoke test and the limits test), and the
workflow checks the live service after it deploys. If a deployment turns out bad, roll back in the
Cloudflare dashboard (see [operations.md](operations.md#when-something-goes-wrong)).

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
   The script also writes `calculation_index.py`: the Worker registers the calculations from that list and
   imports the module of a calculation when it is first described or run. Importing all of them at start-up
   made the memory snapshot of the Worker too large for Cloudflare (`Invalid typed array length`, code 10021).
   Data that only the catalog and the website need (descriptions, LaTeX, change history) is left out of the copy.
   The modules of the calculations go into the files of `packed_modules`, some twenty compressed modules to a
   file, because Cloudflare refuses an upload of more than 5,000 files (`multipart: message too large`, code 10021).
3. Measures the memory the engine needs at start-up, the size of the upload and the number of files
   (`scripts/engine_size.mjs`) and writes them to the run summary. It warns when one of them gets close to the limit of Cloudflare and stops the
   deployment when it is over. CI measures the same for every pull request, without the closed-source pack.
4. Deploys the engine, then the gateway. Cloudflare creates the DNS record and certificate for the
   custom domain on the first deployment.
5. Runs the MCP smoke test against the deployed URL and writes latency numbers to the run summary.
   These checks send a secret that the workflow sets anew on every deployment (`SELFTEST_KEY`), so that
   they do not use up the daily allowance of the runner's address; they are recorded with the client
   name `selftest`.

The limits of the public beta, the usage statistics and what to do in an incident are in
[operations.md](operations.md).

## Connecting a client

```bash
claude mcp add --transport http calcbasis https://mcp.calcbasis.com/mcp
```

## Running the Workers locally

```bash
uv run python scripts/bundle_engine.py
(cd workers/engine && npm ci && uv sync && uv run pywrangler sync)
(cd workers/gateway && npm ci && npx wrangler dev -c wrangler.jsonc -c ../engine/wrangler.jsonc)
node scripts/mcp_smoke.mjs http://127.0.0.1:8787
```

## Letting the gateway file problem reports

The `report_issue` tool turns a report from an agent into a public issue in this repository (see
[reporting-problems.md](reporting-problems.md)). Without credentials the tool still answers: it returns a link
to the pre-filled issue form, and the user submits it. To let the gateway file the issue itself, give it a
GitHub App. Issues then appear under the App's bot name, not under a person's account, and the gateway only
ever holds a token that lasts one hour and can do nothing but read and write issues.

1. Create a private repository for the contacts that reporters choose to leave, named `report-contacts`, in
   the organization. Nothing else goes there. (A different name needs `CONTACT_REPOSITORY` changed in
   `workers/gateway/wrangler.jsonc`.)
2. Create the App: organization **Settings**, **Developer settings**, **GitHub Apps**, **New GitHub App**.
   - **GitHub App name**: for example `CalcBasis Reports`. Issues will show as `calcbasis-reports[bot]`.
   - **Homepage URL**: the project site.
   - **Webhook**: untick **Active**.
   - **Permissions**, **Repository permissions**, **Issues**: **Read and write**. Nothing else (GitHub adds
     read access to metadata by itself).
   - **Where can this GitHub App be installed?**: **Only on this account**.
   - **Create GitHub App**.
3. On the App's page, note the **App ID**, then under **Private keys** press **Generate a private key**. A
   `.pem` file is downloaded.
4. **Install App** (left menu), choose the organization, **Only select repositories**, and pick this
   repository and `report-contacts`. **Install**.
5. Add two repository secrets here (**Settings**, **Secrets and variables**, **Actions**):
   `ISSUE_REPORTS_APP_ID` with the App ID, and `ISSUE_REPORTS_APP_PRIVATE_KEY` with the whole text of the
   `.pem` file. Do not paste the key anywhere else, and delete the downloaded file afterwards.
6. Run the **Deploy** workflow with **file_test_report** ticked. It copies the secrets into the gateway, files
   one test issue and checks that the contact reached the private repository. Close the test issue.

A fine-grained personal access token (this repository only, **Issues: Read and write**) in the secret
`ISSUE_REPORTS_GITHUB_TOKEN` works as a fallback when no App is configured. Issues then appear under the
account that created the token.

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
  `uv run python scripts/bundle_engine.py --extra-src /path/to/src/some_pack`. The directory is copied next to the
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

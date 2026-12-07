# AEM admin changes, one call at a time

<p align="center"><img src="story.svg" alt="You ask to add a publisher to acme-site; the skill writes a GET, SET, GET plan into EXECUTION.md, runs one GET and stops, shows a WHY, WHAT and HOW review and waits for your yes before the POST, verifies with a second GET and logs every request and response; the guarded plugin adds a hook that lets GET requests run and asks before any curl write to the Admin API." width="100%"></p>

**`hlx-admin-api-executor`** · Runs AEM Edge Delivery Services Admin API work (`admin.hlx.page`, `api.aem.live`) one request at a time, with your review before every write and every request and response logged in `EXECUTION.md`. For admin changes where a mistake is costly, not for bulk automation.

## The story

| | Beat | What happens |
|---|---|---|
| 01 | Plan | You name the goal and the org, site and ref. It writes `EXECUTION.md` with every step as TODO (objective, endpoint, the full curl command, acceptance criteria) plus a `.env-setup.sh`, suggests GET, SET, GET, and shows you the plan before any call. Given an existing `EXECUTION.md`, it resumes and appends steps instead. |
| 02 | One call | It runs one request, saves the response under `execution-files/` with its step number, records the HTTP status in the log, and waits for you before the next step. |
| 03 | Approve | Every POST, PUT or DELETE gets a Change Review first: WHY, WHAT (before and after, taken from the GET) and HOW, with the payload in a file and the full curl shown. It runs only on your explicit yes. A failed write is reported and investigated, and the fix goes through a new review, never an automatic retry. |
| 04 | Log | A GET after the SET proves the change persisted, and each step is marked completed in `EXECUTION.md` with its status and findings. It knows the API's traps, such as a POST to an access config replacing the whole config, which is why it GETs and merges first. |
| 05 | Hook | In the skill, these rules are instructions the model follows. The `hlx-admin-api-executor-guarded` plugin (Claude Code only) adds a PreToolUse hook: any `curl` write (POST, PUT, DELETE, PATCH, or a request body or upload) to `admin.hlx.page`, `api.aem.live` or `${BASE_URL}` stops and asks you first, while GET requests run untouched. If the hook cannot read the command, it lets it through. |

## Say this

- "Plan and execute this admin operation step by step on admin.hlx.page"
- "Preview and publish this page, one request at a time"
- "Add a publisher to the access config, GET, SET, GET"
- "Resume this EXECUTION.md and add a step"
- "/hlx-admin-api-executor", or "/hlx-admin-api-executor-guarded:hlx-admin-api-executor" with the guarded plugin

## Install

```bash
npx skills add jackzhaojin/ai-builder-kit --skill hlx-admin-api-executor     # any agent
claude plugin marketplace add jackzhaojin/ai-builder-kit                   # Claude Code, once
claude plugin install hlx-admin-api-executor@ai-builder-kit
```

For the hook as well, install the guarded plugin instead. It bundles the same skill with the PreToolUse hook, and it works in Claude Code only:

```bash
claude plugin install hlx-admin-api-executor-guarded@ai-builder-kit
```

## Needs

`curl` and `jq`, plus an Admin API token: the `auth_token` cookie from `https://admin.hlx.page/login/{ORG}/{SITE}/{REF}` (kept in a gitignored `local-only/auth-token.sh`), a site token, or on sites authored in Document Authoring an Adobe IMS token. The guarded plugin's hook also uses `jq`.

## Read more

- [SKILL.md](../../../skills/hlx-admin-api-executor/SKILL.md), the instructions the agent follows
- [Endpoint reference](../../../skills/hlx-admin-api-executor/references/endpoints.md), every Admin API call it knows
- [The guarded plugin](../../../plugins/hlx-admin-api-executor-guarded/README.md), what the hook catches and how to use it without the plugin
- [All skills in motion](../README.md)

# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- Triage state is recorded as a `Status:` line near the top of each issue file (see `triage-labels.md` for the role strings)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading

## Ticket status

Unclaimed tickets carry one of the five triage roles from `triage-labels.md` (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). Once `/implement` claims a ticket, the `Status:` line records lifecycle instead:

| Status        | Meaning                                                          |
| ------------- | ---------------------------------------------------------------- |
| `in-progress` | Claimed by a session; read the Comments before redoing any work  |
| `implemented` | Committed on the ticket's `Branch:`, awaiting review and merge   |
| `done`        | Merged into the integration branch (`dev`)                       |

Triage roles other than `ready-for-agent` are open but not agent-ready, so they never enter the frontier.

`Depends on:` lists the ticket numbers that block this one; `Blocked by:` is accepted as an alias. Only `done` satisfies a dependency.

## Resuming work (the frontier)

Used by `/implement` when it is given no ticket reference.

1. Read every `.scratch/*/issues/*.md`.
2. **Open** = `ready-for-agent` or `in-progress`. **Unblocked** = every `Depends on:` ticket is `done`.
3. **Frontier** = open and unblocked, lowest number first.
4. Claim before touching code: set `Status: in-progress`.
5. Finish a ticket by setting `Status: implemented` plus a `## Comments` entry naming the branch and commit.
6. Set `Status: done` only once the branch is merged — confirm with `git merge-base --is-ancestor <branch> dev` — and tick the acceptance criteria in the same edit.

An empty frontier that still has `implemented` tickets means the repo is waiting on a merge, not on an agent.

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a file with one **child** file per ticket.

- **Map**: `.scratch/<effort>/map.md` (the Notes / Decisions-so-far / Fog body).
- **Child ticket**: `.scratch/<effort>/issues/NN-<slug>.md`, numbered from `01`, with the question in the body. A `Type:` line records the ticket type (`research`/`prototype`/`grilling`/`task`); a `Status:` line records `claimed`/`resolved`.
- **Blocking**: a `Blocked by: NN, NN` line near the top. A ticket is unblocked when every file it lists is `resolved`.
- **Frontier**: scan `.scratch/<effort>/issues/` for files that are open, unblocked, and unclaimed; first by number wins.
- **Claim**: set `Status: claimed` and save before any work.
- **Resolve**: append the answer under an `## Answer` heading, set `Status: resolved`, then add a context pointer (gist + link) under the `## Decisions so far` heading in `map.md`.

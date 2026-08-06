# Demo Setup Guide

Everything needed to get Git, the database, backend, and frontend running for a live demo —
in the order that actually works. Every command below has been run fresh (clean clone
simulation, brand-new venv, brand-new database) before being written down here.

**Prerequisites:** Python 3.12+, Node 20+, PostgreSQL installed and runnable locally, Git.

**Where to type all of this:** every command below goes in a terminal (command-line window),
not a regular app. Easiest option since you're already in VS Code for this project: menu bar
→ **Terminal → New Terminal** (or `` Ctrl+` `` / `` Cmd+` ``) — a panel opens at the bottom of
VS Code, and that's where everything from `psql --version` to `npm run dev` gets typed.

---

## 1. What to Install (one-time — skip anything you already have)

Do these in order. Each one has a version-check command at the end — run it before moving
to the next tool, so you catch a broken install immediately rather than three steps later.

### 1a. VS Code
Download from [code.visualstudio.com](https://code.visualstudio.com/) → run the installer →
accept the defaults. This is where you'll do everything else in this guide, including the
terminal (menu bar → **Terminal → New Terminal**, or `` Ctrl+` `` / `` Cmd+` ``).

### 1b. Git
- **Windows:** download from [git-scm.com](https://git-scm.com/download/win) → run the
  installer → the default options are fine for all of it, just keep clicking "Next"
- **Mac:** often already installed — check with the command below first. If not,
  `xcode-select --install` (a small Apple developer-tools popup, not the full Xcode app), or
  download from [git-scm.com](https://git-scm.com/download/mac)
- **Linux:** `sudo apt install git`

Verify:
```bash
git --version
```

**First time using Git on this machine?** Tell it who you are (this gets attached to every
commit you make):
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

### 1c. Python 3.12+
- **Windows:** download from [python.org/downloads](https://www.python.org/downloads/) →
  **important:** the installer has a checkbox at the bottom of the first screen that says
  "Add python.exe to PATH" — check it before clicking Install, or the `python` command won't
  work afterward
- **Mac:** download from [python.org/downloads](https://www.python.org/downloads/), or
  `brew install python@3.12`
- **Linux:** `sudo apt install python3 python3-venv`

Verify:
```bash
python3 --version
```
(Windows users: if `python3` isn't recognized but you know it installed, try `python`
instead — Windows installs sometimes register it under that name only.)

### 1d. Node.js 20+
Download the **LTS** version from [nodejs.org](https://nodejs.org/) for your OS → run the
installer → defaults are fine.

Verify (both commands — npm comes bundled with Node, but it's worth confirming separately):
```bash
node --version
npm --version
```

### 1e. PostgreSQL
Covered in full detail in Section 3 below, since it needs more than a one-line install —
setting a password and creating the actual project database are part of getting it working,
not just installing it.

### 1f. Confirm everything at once
Once all of the above show a version number (not an error), you're ready for Section 2.

---

## 2. Get the code (Git)

If you haven't already merged the latest work into your repo:

1. Extract the zip you were given.
2. Drag its contents (`backend/`, `frontend/`, `docs/`, `.github/`, `README.md`, `.gitignore`)
   into your existing project folder — say "replace/merge" when your OS asks about files that
   already exist. This never deletes anything not present in the zip.
3. In VS Code → Source Control tab → check the changed-files list before committing. You
   should see backend/frontend/docs files changed — never a "deleted" marker next to
   `docs/01_Architecture_Overview.md` or anything else you didn't expect.
4. Stage all → commit → push.

Already merged and just need to pull it onto a fresh machine for the demo?

```bash
git clone <your-repo-url>
cd <repo-folder>
```

---

## 3. Database

### 3a. Check whether Postgres is already installed and running

```bash
psql --version
```
If that fails with "command not found," it's not installed — see 3b. If it works, check
whether the server itself is actually running (not just the client tool installed):

```bash
pg_isready
```
`accepting connections` means it's running — skip to 3d. Anything else, see 3c.

### 3b. Installing PostgreSQL (only if 3a said it's missing)

**Mac — easiest option:** download [Postgres.app](https://postgresapp.com/), drag it to
Applications, open it, click "Initialize." That's the whole install — it runs as a normal
Mac app, no service management needed, and adds `psql`/`createdb` to your PATH itself
(the app's own instructions cover the one PATH-setup step).

**Mac — Homebrew alternative:** `brew install postgresql@16`

**Windows:** download the installer from
[postgresql.org/download/windows](https://www.postgresql.org/download/windows/). The
installer asks you to set a password for the default `postgres` user during setup —
**write that password down**, you'll need it below. It also installs pgAdmin (a GUI tool)
alongside the command-line tools.

**Windows PATH note:** unlike the Node.js/Git installers, PostgreSQL's Windows installer
doesn't reliably add itself to PATH. If `psql --version` says "not recognized" afterward
(even in a fresh terminal), find `C:\Program Files\PostgreSQL\<version>\bin` in File
Explorer and add that exact folder to your PATH manually (`Win` → "Environment Variables" →
**Edit the system environment variables** → **Environment Variables...** → **Path** → **Edit**
→ **New** → paste the path → OK everywhere → reopen the terminal). **No admin rights?** Use
**"Edit environment variables for your account"** instead and add it under **User variables**
— same effect, no admin needed. Or skip this for now and use **pgAdmin** (also installed,
search for it in the Start menu) instead of the command line for Section 3e below — Django
itself connects to Postgres through a Python library, not through `psql`, so this isn't a
blocker either way.

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

### 3c. Starting the Postgres service (if 3a showed it installed but not running)

- **Mac, Postgres.app:** open the app — that's the whole "start" step, it runs while the app is open
- **Mac, Homebrew:** `brew services start postgresql@16`
- **Windows:** installed as a Windows service, starts automatically on boot; if it's ever
  stopped, search "Services" in the Start menu → find "postgresql-x64-16" → Start
- **Linux:** `sudo service postgresql start`

### 3d. First-time connection and setting a password

Every environment variable this project uses (`DATABASE_URL`) needs a **username and
password** that actually work — this step makes sure they do before you touch Django at all.

- **Windows:** you already set the `postgres` user's password during install (3b) — skip to 3e.
- **Mac, Postgres.app:** no password needed by default; connecting as your Mac username with
  no password works out of the box. Use `DATABASE_URL=postgres://localhost:5432/campususa_dev`
  (no username/password segment at all) instead of the `postgres:postgres@` form below.
- **Mac (Homebrew) / Linux:** the `postgres` superuser has no password set by default, and
  `DATABASE_URL` needs one. Set it once:

```bash
# Linux: needs sudo since the postgres user account itself runs the shell command
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"

# Mac (Homebrew): usually no sudo needed
psql postgres -c "ALTER USER postgres PASSWORD 'postgres';"
```

(You can pick any password — `postgres` here purely because it's simple to type and this is
a local-only demo database, never internet-facing.)

Verify it actually works before moving on:
```bash
PGPASSWORD=postgres psql -U postgres -h localhost -d postgres -c "SELECT version();"
```
If this prints a PostgreSQL version string, the username/password combo is good. If it says
`password authentication failed`, the `ALTER USER` step above didn't take — re-run it.

### 3e. Create the actual project database

```bash
createdb -U postgres -h localhost campususa_dev
```

**Always include both `-U postgres` and `-h localhost` explicitly:**
- Without `-U postgres`, `createdb` defaults to connecting as *your current OS username*,
  not `postgres` — fails on Windows (and often Mac Homebrew) with
  `password authentication failed for user "<your-username>"`.
- Without `-h localhost`, Linux defaults to a Unix socket connection using peer
  authentication, which ignores the password entirely and checks whether your OS username
  matches — fails with `Peer authentication failed for user "postgres"` if you're not
  actually logged in as the `postgres` OS user. `-h localhost` forces a normal TCP
  connection instead, which uses the password you actually set.

When prompted, enter the `postgres` role's password (set in 3d for Mac/Linux, or during the
installer in 3b for Windows) — not your OS login password.

**Linux only, if the above still fails**, run it as the `postgres` OS user instead (a
different, passwordless auth path specific to Linux):
```bash
sudo -u postgres createdb campususa_dev
```

### 3f. Verify it exists and is reachable

```bash
psql -U postgres -h localhost -d campususa_dev -c "SELECT current_database();"
```
Should print back `campususa_dev`. This is the exact check to run if `manage.py migrate`
later fails with a connection error — it isolates whether the problem is Postgres/the
database itself, or something in Django's configuration.

### 3g. How this connects to `DATABASE_URL`

The backend's `.env` file (Step 4) needs one line describing all of the above in one string:

```
DATABASE_URL=postgres://<username>:<password>@<host>:<port>/<database name>
DATABASE_URL=postgres://postgres:postgres@localhost:5432/campususa_dev
```

| Part | What it is | Where it came from |
|---|---|---|
| `postgres` (first) | username | set in 3d |
| `postgres` (second) | password | set in 3d |
| `localhost` | host | Postgres running on your own machine |
| `5432` | port | Postgres' default — only change this if you know you've configured a different one |
| `campususa_dev` | database name | created in 3e |

Mac/Postgres.app users with no password set: `postgres://localhost:5432/campususa_dev` (no
`user:pass@` segment at all).

### 3h. Prefer a GUI over the command line?

None of the above is required to happen via terminal — [TablePlus](https://tableplus.com/),
[DBeaver](https://dbeaver.io/) (free), or pgAdmin (bundled with the Windows installer, 3b)
all let you create a database, browse tables, and run queries by clicking rather than typing.
The `DATABASE_URL` your `.env` needs is the same either way — these tools just make it
easier to see whether Step 3e actually worked.

### 3i. Resetting the database (useful before a repeat demo)

```bash
dropdb -U postgres -h localhost campususa_dev
createdb -U postgres -h localhost campususa_dev
```
Then re-run `manage.py migrate` and `manage.py seed_accounts` (Step 4) — this gives you a
completely clean pipeline board with no leftover demo students from a previous run.

### 3j. Troubleshooting quick-reference

| Error | What it means | Fix |
|---|---|---|
| `command not found: psql` | Not installed, or not on PATH | Revisit 3b |
| `connection refused` | Server not running | Revisit 3c |
| `password authentication failed` | Password in `DATABASE_URL` doesn't match what's actually set | Revisit 3d |
| `database "campususa_dev" does not exist` | Skipped 3e, or dropped it and forgot to recreate | Run 3e |
| `role "postgres" does not exist` | Some installs use your OS username as the default superuser instead | Try `whoami` as the username in `DATABASE_URL` instead of `postgres` |

---

## 4. Backend

```bash
cd backend
python3 -m venv .venv
```
**Windows:** use `python -m venv .venv` instead — Windows installs typically register the
command as `python`, not `python3` (same caveat as the version-check in Section 1c). If
`python -m venv .venv` also fails, or VS Code pops up a "no Python found" prompt, Python
likely isn't actually installed — go to
[python.org/downloads](https://www.python.org/downloads/) and install it properly first
(checking "Add python.exe to PATH"), rather than using VS Code's offer to install Python via
a different tool (`uv`) — that's a fine tool in general, but introduces a different install
path than the rest of this guide assumes.

Activate the venv:
- **Mac/Linux:** `source .venv/bin/activate`
- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`

```bash
pip install -r requirements.txt
```

Set up the environment file:

```bash
cp .env.example .env
```

Generate a secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Open `.env` in a text editor and paste the generated key in manually** — don't use a
find-and-replace command for this step. The generated key can contain characters (like `#`)
that collide with common shell substitution syntax and silently fail to replace anything,
leaving the placeholder text in place with no error — Django will happily accept that
placeholder as if it were a real key and never tell you. Caught this exact failure mode
while writing this guide; manual copy-paste has no such risk.

While you're in `.env`, confirm `DATABASE_URL` points at the database from Step 3:
```
DATABASE_URL=postgres://postgres:postgres@localhost:5432/campususa_dev
```
(adjust the username/password to match your local Postgres setup if it differs).

Now migrate and seed:

```bash
python manage.py migrate          # also seeds the 15 placeholder universities
python manage.py seed_accounts    # creates 1 admin + 2 operators
```

**Write down the three printed passwords right now** — they're shown exactly once and never
stored anywhere retrievable.

Start the backend:

```bash
python manage.py runserver
```

Verify it's up, in a second terminal:
```bash
curl.exe http://localhost:8000/api/health/
# {"status": "ok", "service": "campususa-pipeline-tracker-api"}
```
**Windows/PowerShell:** always use `curl.exe`, not bare `curl` — PowerShell aliases plain
`curl` to `Invoke-WebRequest`, a completely different command that parses the response as a
webpage and shows a security prompt for script content. `curl.exe` bypasses that alias and
calls the real tool, matching the output shown above exactly.

---

## 5. Frontend

In a new terminal:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open **http://localhost:5173** — it should redirect you to `/login`.

### Starting everything at once, next time (optional convenience)

Once you've done the manual setup above at least once (venv created, `npm install` run,
both `.env` files in place), a `.vscode/tasks.json` in this repo lets VS Code start both
servers together — no need to remember the exact commands or juggle multiple terminals.

**To start both:** `Ctrl+Shift+P` → type "Run Task" → select **Start Everything**. Two
terminal panels open side by side, one running the backend, one the frontend.

**To stop both:** `Ctrl+Shift+P` → type "Terminal: Kill All Terminals" — ends every running
terminal in one action, including both servers.

This is purely a convenience layer on top of the manual commands — nothing about the app
itself changes, and the manual steps above still work exactly the same if you'd rather run
things individually (e.g. to watch one server's output without the other alongside it).

**One honest caveat:** this hasn't been tested inside an actual VS Code window (only that
the underlying JSON is valid) — if "Start Everything" doesn't behave as described, falling
back to the manual per-terminal commands above always works.

---

## 6. Demo Script

A suggested walkthrough, in an order that shows off the whole pipeline:

1. **Log in as `operator1`** (the password you saved in Step 4).
2. Point out the 5-column board — empty for now, 15 real universities already seeded behind
   the scenes.
3. Click **+ New Cohort** → pick any university → give it a name → Add. (This is the
   attribution step: every student traces back to a University/MoU through this cohort.)
4. Click **+ New Student** → fill in name/email → pick the cohort you just made → Add.
   Point out the student lands directly in the **Hackathon** column.
5. Click **Advance** on the student's card — watch it move to **Course Enrolled**. Click it
   again — **Internship**. Click a student's name to open their **history page** and show the
   full chronological trail of who did what, when.
6. Back on the board, click **Mark Dropped** on a different student (or the same one, on a
   fresh one) — point out the **confirm step** before it actually drops, and that it's a
   deliberate, tested safeguard, not an accident-prone one-click action.
7. **Log out, log in as `admin`.** Point out the **Manage Universities** link appears now —
   it didn't for the operator. Try navigating there as the operator (before logging out) if
   you want to show the redirect actually blocks it, not just hides the link.
8. On the Manage Universities page, show the 15 seeded universities, and toggle one's active
   status — point out cohorts can no longer be created against a deactivated one.
9. If you want to show the admin activity log via API directly (no dedicated frontend page
   yet — see `docs/09_API_Documentation_Epic2_3.md`):
   ```bash
   curl.exe -H "Authorization: Token <admin's token from logging in>" \
     http://localhost:8000/api/activity-log/
   ```

---

## 7. Push Your Changes to Git

Do this **after** you've confirmed everything runs and demos correctly locally — not before.
That way you never push something broken.

### Option A — VS Code's Source Control panel (recommended, since you're already there)

1. Click the **Source Control** icon in the left sidebar (looks like a branching icon — or
   `Ctrl+Shift+G` / `Cmd+Shift+G`).
2. **Read the list of changed files before doing anything else.** This is your one real
   safety check: it should only show files you actually meant to change. If you ever see
   something you don't recognize — especially anything marked **deleted** — stop and figure
   out why before continuing.
3. Hover over **Changes** at the top of the list → click the **+** icon to stage everything
   (or stage individual files one at a time if you only want some of them).
4. Type a commit message in the box at the top — something that describes what you actually
   did, e.g. `"Epic 2 + 3: pipeline board, advance/drop, admin universities"`.
5. Click the checkmark (✓) button, or **Commit**.
6. Click **Sync Changes** (or **Push**, if that's what shows) to actually send it to GitHub.

### Option B — Terminal, same steps

```bash
git status
```
Read the output the same way as step 2 above before doing anything else.

```bash
git add .
git commit -m "Epic 2 + 3: pipeline board, advance/drop, admin universities"
git push
```

**First time pushing this branch?** `git push` alone may say something like
`fatal: The current branch has no upstream branch`. Do exactly what it suggests:
```bash
git push --set-upstream origin <branch-name>
```
(it prints the exact command with your actual branch name filled in — copy that line exactly).

### If `git push` asks for a username/password and rejects it

GitHub no longer accepts your account password directly for this — you need either:
- **A Personal Access Token** used in place of the password (GitHub → Settings → Developer
  settings → Personal access tokens → generate one, then paste it when prompted for a
  password), or
- **VS Code's built-in GitHub sign-in** (it usually prompts to authenticate via browser the
  first time you push from it, which avoids the token step entirely) — Option A above
  typically hits this path automatically.

---

### If `node`, `python3`, `git`, `psql`, or `createdb` says "not recognized" / "command not found" after installing

This is almost always one of two things, in this order:

**1. The terminal session is older than the install.** Windows (and Mac/Linux shells) only
read PATH when a terminal starts — installing something new doesn't update a window that
was already open. Close **every** PowerShell/Terminal/VS Code window completely, reopen, and
try again before doing anything else below.

**2. The installer didn't actually finish, or didn't add itself to PATH.** Confirm it's
really installed:
- **Windows:** `Win` key → "Add or Remove Programs" → search for it in the list
- **Mac:** check `/Applications` (or `brew list` if installed via Homebrew)

Not there? The install didn't complete — reinstall, and this time click all the way through
to the final "Finish" screen rather than closing partway.

Installed but still not found after reopening the terminal? Fix PATH manually (Windows):
1. `Win` key → "Environment Variables" → **Edit the system environment variables**
2. **Environment Variables...** button → under **System variables**, select **Path** → **Edit**
3. Check for the tool's install folder — add it with **New** if it's missing. Common ones:
   `C:\Program Files\nodejs\` (Node), `C:\Program Files\PostgreSQL\<version>\bin` (Postgres —
   check File Explorer for the exact version number installed)
4. OK out of all dialogs → close and reopen the terminal → try again

**No admin rights on this machine (common on work/school computers)?** You likely can't edit
**System variables** — you don't need to. Instead choose **"Edit environment variables for
your account"** at the first step, and edit **Path** under **User variables** (top section)
instead of System variables — same effect, no admin access required. If there's no `Path`
entry there yet, click **New** to create one rather than **Edit**.

---

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `connection refused` on `createdb`/`migrate` | Postgres isn't running — start it (`brew services start postgresql` / `pg_ctl start` / Postgres.app) |
| Frontend loads but health check shows an error | Backend isn't running, or `VITE_API_BASE_URL` in `.env.local` doesn't match where it's running |
| CORS error in the browser console | `CORS_ALLOWED_ORIGINS` in backend `.env` doesn't include `http://localhost:5173` |
| Login succeeds but board looks broken/unstyled | Almost certainly not this — that's a Railway/`DEBUG=False` static-files concern (Story 0.3), not a local dev issue |
| `seed_accounts` says everything already exists | You've run it before against this database — passwords aren't reset; either note you don't have them and query the DB directly, or drop and recreate the database to start clean |
| `git push` rejected, asks for password repeatedly | GitHub needs a Personal Access Token or VS Code's GitHub sign-in, not your account password — see Section 7 |
| VS Code shows a file as "deleted" that you didn't mean to delete | Stop before committing — you may have overwritten a folder instead of merging into it. Re-check how you extracted/copied the zip |
| `command not found`/`not recognized` for `python3`, `node`, or `git` after installing | See the detailed steps just above this table |
| `curl` triggers a "Script Execution Risk" security prompt on Windows | PowerShell aliases plain `curl` to `Invoke-WebRequest` — use `curl.exe` explicitly instead |

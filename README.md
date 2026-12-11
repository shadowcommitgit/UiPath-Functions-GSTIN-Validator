# UiPath Functions — GSTIN Validator

A deterministic 15-character GSTIN validator, written in plain Python, hosted on UiPath as a
coded Function, and called from an RPA workflow.

Regions are the Leonida map rather than real Indian states — this is a demo, not a production
state list. Swap `STATE_CODES` for the real 01–38 / 97 / 99 set if you want to use it for real.

Built for the UiPath Chennai Community meetup — **Mission 02: Unlock New Abilities**.

Everything here runs on a free UiPath Community account.

---

## What this is

A GSTIN is a 15-character tax registration number. A mistyped one entering an invoice or vendor
workflow does not fail loudly — it surfaces weeks later as rework.

This Function checks a GSTIN *before* it enters a process, and returns a clear verdict:

| Field | Meaning |
|---|---|
| `is_valid` | true or false |
| `state_code` | first 2 digits |
| `state_name` | e.g. Vice City |
| `pan` | characters 3 to 12 |
| `reason` | why it failed; empty when valid |

Rule-based. No LLM, no agent loop, no call to the GST portal.

---

## Prerequisites

| Need | Why |
|---|---|
| Python 3.10 or later | The documented minimum |
| `pip install uipath` | The CLI and SDK — this one package is the whole toolchain |
| A free UiPath Community account | Studio Web + Orchestrator |
| VS Code (or any editor) | The function is plain Python |

**Not needed:** Node.js, the `uip` npm CLI, UiPath Studio desktop, Git.
Node and `uip` belong to the JavaScript/TypeScript function path only.

Check what you have:

```bash
python --version
pip --version
```

---

## Setup

```bash
pip install uipath
uipath --version
uipath auth
```

`uipath auth` opens a browser. Pick your organization, then your tenant.

### Windows PATH gotcha

If pip says *"Defaulting to user installation"*, `uipath.exe` lands in a folder that is not on
your PATH, and `uipath --version` will fail. Find it:

```cmd
where /r "%APPDATA%\Python" uipath.exe
```

Add that `Scripts` folder to your **user** PATH via
*Edit environment variables for your account → Path → Edit → New*, then open a fresh terminal.

Do **not** use `setx PATH ...` — it truncates at 1024 characters and will quietly damage your PATH.

---

## Build

```bash
mkdir GSTINValidator
cd GSTINValidator
uipath new gstin-validator --type function
```

`--type function` matters. Without it the CLI may scaffold a coded *agent* if an agent framework
is installed.

That creates three files:

| File | Purpose |
|---|---|
| `main.py` | Your logic and the Input/Output models |
| `pyproject.toml` | Project metadata and dependencies |
| `uipath.json` | Declares the callable entry points |

Replace `main.py` with the one in this repo. Keep the generated `pyproject.toml` and `uipath.json`.
Add `test_gstin.py` and (optionally) `demo_leonida.py`.

Then:

```bash
uipath init
```

This reads your `Input` / `Output` types and generates:

- `entry-points.json` — the JSON Schema every caller binds against
- `bindings.json` — resource bindings, which you maintain by hand

**Re-run `uipath init` after any change to `Input` or `Output`.**

---

## Test locally

```bash
python test_gstin.py
```

Eight cases, all should pass:

| Case | Input | Expected |
|---|---|---|
| Valid GSTIN | `27AAPFU0939F1ZV` | valid — 27 Vice City, AAPFU0939F |
| Wrong checksum | `27AAPFU0939F1ZA` | invalid — expected V, found A |
| Too short | `27AAPFU0939F1Z` | invalid — 14 characters |
| Lowercase | `27aapfu0939f1zv` | valid after uppercase |
| Bad format | `2XAAPFU0939F1ZV` | invalid — format error |
| Empty | `` | invalid — received 0 characters |
| Whitespace padded | `  27AAPFU0939F1ZV  ` | valid after trim |
| Unknown region | `00AAPFU0939F1ZN` | invalid — region code 00 |

Then run it on the UiPath runtime:

```bash
uipath run main "{\"gstin\": \"27AAPFU0939F1ZV\"}"
```

### Windows quoting gotcha

The docs show Linux syntax with single quotes. On CMD that fails. Use escaped double quotes,
exactly as above.

Expected output:

```
▶ START
● END
output
├── is_valid: True
├── state_code: 27
├── state_name: Vice City
├── pan: AAPFU0939F
└── reason:
✓  Successful execution.
```

---

## Push to Studio Web

In Studio Web, create a solution (creating any project creates the solution around it —
an **RPA Workflow** is a good choice, since you need one as the caller).

Then in that solution: **Explorer → + → Building Blocks → Function**.

> Functions cannot be added from the *Start building* window. They live inside a solution.

On the Function's **Setup** page, copy the project key from *Sync from your IDE into Studio*, and
add it to your `.env`:

```cmd
echo UIPATH_PROJECT_ID=<your-project-id>>> .env
uipath push
```

### Auth gotcha

`uipath auth` writes its credentials into a `.env` **in the folder you run it from**. If you
authenticated from your home directory, your project `.env` has no token and `push` fails with
`BaseUrlMissingError`. Fix: run `uipath auth` again from inside the project folder.

Your `.env` should end up with all of:

```
UIPATH_ACCESS_TOKEN=...
UIPATH_URL=...
UIPATH_TENANT_ID=...
UIPATH_ORGANIZATION_ID=...
UIPATH_PROJECT_ID=...
```

Never commit `.env`.

---

## Call it from a workflow

In the same solution, open `Main.xaml`:

1. Add a **Run Job** activity after the trigger
2. **Process name** → your Function appears under **Defined resources**
3. **Input arguments** → *Click to open data mapping*
4. `gstin` is already there, generated from your `Input` dataclass
5. Toggle **Advanced mode** on, then type a quoted literal: `"27AAPFU0939F1ZV"`
6. Save, then **Debug**

> The plain mapping field is a *variable search*, not a value field. Without Advanced mode it will
> look for a variable with that name and find nothing.

---

## See the result

Orchestrator → **My Workspace** → Executions → **Jobs**.

You will see two jobs: the RPA workflow, and your Function. Open the Function job:

- **Input** — `gstin`
- **Output** — all five fields, typed
- **Runtime type** — Cloud - Serverless
- **Machine size** — Small
- **Trace** tab — the `@traced` helpers as individual spans

---

## Cost

Functions are licensed by execution time.

| Where it runs | Cost |
|---|---|
| Serverless Small (1 GB) | 25 minutes per Platform Unit |
| Your own robot | Set by a machine template setting — units, or your Unattended licence |

Serverless comes in four sizes: Small, Standard, Medium, Large.

Job functions bill in **15-second increments**, each started increment counted in full. This
validator runs in about a second, so one call costs 0.01 PU — roughly 100 runs per Platform Unit.

HTTP functions bill in 100-millisecond increments on serverless robots, and 1-second increments
on your own robots.

On your own robot with UiPath Robot 2026.10, a machine template setting decides whether a run
consumes units or uses an Unattended licence. Community includes one Unattended Robot.

---

## Design notes

**Nothing raises.** A bad GSTIN returns `is_valid=false` with a `reason`, so the job *succeeds*
and the caller branches on the output. Raising is reserved for infrastructure faults that should
genuinely fault the job.

**`@traced` on helpers, not on `main`.** The runtime already wraps the entry point in a span;
decorating it would double up.

**Four checks, cheapest first** — length, then regex, then region, then checksum. Each assumes
the previous passed; the checksum would crash on a three-character string. An empty input is
caught by the length check, so it needs no separate rule.

**Partial output on failure.** A wrong checksum still returns `state_code` and `pan`, so the
caller can show what was read.

**Regions**  19 Grassrivers · 24 Port Gellhorn · 27 Vice City · 29 Mount Kalaga National Park
· 33 Leonida Keys · 36 Ambrosia

**Format-valid is not existence.** There is no GST portal lookup here.

---

## The checksum, explained

The 15th character is calculated from the first 14 — a built-in spelling check.

1. Map each character to a value: `0–9` stay 0–9, `A–Z` become 10–35
2. Multiply by 1 (odd positions) or 2 (even positions), counting from position 1
3. For each product, add the quotient and remainder of division by 36
4. Sum everything
5. Check character = `(36 - (sum mod 36)) mod 36`, mapped back to a character

```python
CHARS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def gstin_checksum(first14: str) -> str:
    total = 0
    for i, ch in enumerate(first14):
        value = CHARS.index(ch) * (1 if i % 2 == 0 else 2)
        total += value // 36 + value % 36
    return CHARS[(36 - total % 36) % 36]
```

---

## Files

| File | What it is |
|---|---|
| `main.py` | The Function — Input/Output models, validation logic, `main` entry point |
| `uipath.json` | Entry point declaration |
| `pyproject.toml` | Metadata and dependencies |
| `test_gstin.py` | Eight local test cases |
| `demo_leonida.py` | Optional themed wrapper for the live demo |

---

## Command reference

```bash
pip install uipath                              # install CLI + SDK
uipath auth                                     # sign in (run from the project folder)
uipath new gstin-validator --type function      # scaffold
uipath init                                     # generate schema + bindings
python test_gstin.py                            # local tests
uipath run main "{\"gstin\": \"27AAPFU0939F1ZV\"}"   # run on the platform runtime
uipath push                                     # sync into a Studio Web solution
uipath pack                                     # build the .nupkg
uipath publish                                  # publish to an Orchestrator feed
```

---

## Docs

- About Functions — `docs.uipath.com/functions/automation-cloud/latest/user-guide/about-functions`
- Licensing — `/functions/automation-cloud/latest/user-guide/licensing`
- Python getting started — `/functions/automation-cloud/latest/user-guide/getting-started`
- Functions in Studio Web — `docs.uipath.com/studio-web/automation-cloud/latest/user-guide/functions`

UiPath Functions became generally available on 26 November 2026 for Python, JavaScript and TypeScript.

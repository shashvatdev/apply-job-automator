<p align="center"><img src="assets/hero.svg" alt="Apply Job Automator" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-6366f1" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Claude_Code-skill-d946ef" alt="Claude Code skill">
  <img src="https://img.shields.io/badge/python-3.9+-06b6d4" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/your_data-stays_out_of_the_repo-10b981" alt="Your data stays out of the repo">
</p>

A [Claude Code](https://claude.com/claude-code) skill that applies to jobs with you. It finds open roles, tailors a one-page resume to each, fills the application form in your own Chrome, and logs everything in an Excel sheet.

**It asks before every submit** unless you turn that off, and it only uses facts you gave it.

## See it work

<p align="center"><img src="assets/demo.svg" alt="Example run, from command to tracker row" width="100%"></p>

<p align="center"><sub>Illustration with made-up data.</sub></p>

## Install

You need Claude Code, Google Chrome with the [Claude in Chrome](https://code.claude.com/docs/en/chrome) extension, and Python 3.9+.

```bash
git clone https://github.com/shashvatdev/apply-job-automator.git
cd apply-job-automator
./install.sh
python3 -m pip install -r skills/job-apply/requirements.txt
```

On Windows, copy the `skills/job-apply` folder to `%USERPROFILE%\.claude\skills\job-apply`.

<details>
<summary>Or install it as a plugin</summary>

```
/plugin marketplace add shashvatdev/apply-job-automator
/plugin install apply-job-automator@apply-job-automator
```

The command is then `/apply-job-automator:job-apply`.
</details>

## Use it

Start Claude Code with Chrome connected (`claude --chrome`), then:

| Type | What happens |
|---|---|
| `/job-apply setup` | Reads your resume, asks what's missing, creates your private job folder. Do this once. |
| `/job-apply` | Finds jobs and works through 10 |
| `/job-apply 5` | The same, for 5 |
| `/job-apply <job link>` | Applies to that job |
| "I got an interview at Acme" | Updates the tracker |

## How it works

```mermaid
flowchart LR
    A[Find open jobs] --> B{Already applied?}
    B -- yes --> A
    B -- no --> C[Tailor resume]
    C --> D[Fill form in Chrome]
    D --> E[Read back every field]
    E --> F{You say yes}
    F --> G[Submit]
    G --> H[(Excel tracker)]
    D -- CAPTCHA, login or unknown answer --> I[Your to-do list]
```

- **Finds real openings.** Searches SmartRecruiters and Workable, and reads Ashby, Lever and Greenhouse boards directly. Closed, senior and already-tracked jobs are dropped.
- **Checks the resume.** It must be one page with readable text and no leftover placeholders. A number that isn't in your master resume or facts is flagged.
- **Knows the forms.** [forms.md](skills/job-apply/references/forms.md) lists the quirks of common application sites, such as a country box that picks the wrong dialling code.
- **Stops duplicates.** "Acme AI Inc." and "ACME AI" count as the same company.

## Settings

Your files live in `~/job-search` (set `JOB_HOME` to move them), outside this repo:

| File | What it holds |
|---|---|
| `facts.md` | Everything Claude may say about you, and what it must not claim |
| `config.json` | Country, keywords, title filters, most years of experience, batch size |
| `resume.html` | Your master resume |
| `tracker.xlsx`, `TODO.md`, `Applications/` | The log, what's waiting for you, and every resume made |

`"submit": "ask"` waits for your yes on each application. `"auto"` submits after the field check. Start with `"ask"`.

## What it won't do

- Invent experience, skills or numbers
- Solve CAPTCHAs, type passwords or ID numbers, or create accounts
- Automate LinkedIn

It leaves those steps to you, with the rest of the form filled in.

## Good to know

- **Check what it writes.** Applications go out under your name, and most can't be edited afterwards.
- **Follow each site's rules.** Some employers and job sites restrict automated or AI-written applications.
- **It uses your Claude plan or API credits.** One long run averaged about $0.55 per application at Claude Opus 5.6 API prices. Short sessions of 10 to 15 cost less, because a long conversation is re-read at every step.
- **Your data goes to Claude** as you work, and to the employers you apply to. The scripts themselves only read public job pages.
- Application sites change. If a form note is out of date, a pull request is welcome.

## Development

```bash
python3 -m unittest discover tests
```

## License

[MIT](LICENSE)

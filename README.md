# Sales Engineering Insights

***English** · [Português (Brasil)](README.pt-BR.md)*

**A local dashboard for Solutions Engineers.** It turns your Salesforce data into a view you can
act on — opportunities, POCs, activities and the deals you took part in — in a single HTML file
that opens in your browser or in its own window, like an application.

Everything runs on **your machine**, with **your SSO login**. No server, no database, nothing is
published and no data leaves your computer.

```
Salesforce ──(Salesforce CLI, your SSO)──▶ local script ──▶ HTML dashboard ──▶ browser or app
```

> ### This repository is the installation only
> Queries, business rules and data live in the **internal kit**, distributed through company
> channels. There is no SOQL, field name, data, screenshot or credential here.
> See [SECURITY.md](SECURITY.md).

---

## Contents

- [What the dashboard shows](#what-the-dashboard-shows)
- [Prerequisites](#prerequisites)
- [Install in 4 steps](#install-in-4-steps)
- [Desktop app](#desktop-app)
- [Put it on your desktop](#put-it-on-your-desktop)
- [Updating](#updating)
- [Troubleshooting](#troubleshooting)
- [Privacy](#privacy)
- [Files in this repository](#files-in-this-repository)

---

## What the dashboard shows

The dashboard (`se_insights.html`) shows **your own book**, in any region, across six tabs:

| Tab | What you get |
|---|---|
| **Today** | what needs you now, ranked by risk and value |
| **Insights** | open items with the suggested action for each |
| **Executive view** | size of your pipeline, technical coverage and the effect of POCs |
| **Opportunities** | health, stage ageing and technical coverage per deal |
| **POCs** | deadlines, deliverables and tenant state |
| **Activity** | what you logged, when, and whether it is linked to an opportunity |

It is available in **English, Portuguese and Spanish**, and follows your browser's **light or
dark** theme.

**What counts as your book:** open opportunities where you are on the Opportunity Team or are
Lead, 2nd or 3rd SE of a POC; your POCs; your events; and deals closed this fiscal year that you
took part in.

---

## Prerequisites

| Item | What for | If missing |
|---|---|---|
| **Python 3.9+** | runs the scripts | the installer handles it |
| **Salesforce CLI** | queries Salesforce with your SSO | the installer handles it |
| **Salesforce access** with SSO | the data you already see | ask your team |
| **Internal kit** (zip from the team) | the dashboard and the refresh script | ask the SE team |
| Edge or Chrome | opens in an app window | optional; falls back to the default browser |

The "Salesforce CLI" app must be allowed for your profile. If sign-in is blocked, talk to your
Salesforce admin.

---

## Install in 4 steps

### 1. Get this repository

```bash
git clone https://github.com/andreyrafael85/sales-engineering-insights.git
cd sales-engineering-insights
```

No Git? Use **Code › Download ZIP** and unzip it into a folder of yours.

### 2. Create your `config.json`

```bash
cp config.example.json config.json      # Windows: copy config.example.json config.json
```

```json
{
  "instanceUrl": "https://YOUR-ORG.my.salesforce.com",
  "alias": "myorg",
  "maxAgeHours": 12
}
```

This file is never committed: it stays on your machine.

### 3. Run the installer for your system

| System | Command |
|---|---|
| **Windows** | double-click `install_windows.bat` |
| **macOS** | double-click `install_macos.command` |
| **Linux** | `bash install_linux.sh` |

It checks Python, installs the Salesforce CLI if needed and opens the browser for SSO sign-in.
On a machine with no desktop, add `--device` to sign in with a code.

### 4. Drop the internal kit into this folder

Ask the SE team for the zip and unzip it **here**, next to `README.md`. Then confirm:

```bash
python verify.py          # Windows: py -3 verify.py
```

The expected output ends with **"Tudo pronto"**. `verify.py` only checks tools and sign-in: it
runs no queries.

> **Already have the internal kit?** It is self-contained and needs no `config.json`: open its
> folder and run `SEI_Desktop.bat` (Windows), `SEI_Desktop.command` (macOS) or `SEI_Desktop.sh`
> (Linux) straight away. The steps above are for installing from this repository.

---

## Desktop app

| System | How |
|---|---|
| **Windows** | `SEI_Desktop.bat` |
| **macOS** | `SEI_Desktop.command` |
| **Linux** | `./SEI_Desktop.sh` |

The dashboard opens in **its own window**, without tabs or an address bar, using Edge or Chrome
in app mode with a separate profile. Data older than 12 hours is refreshed before opening.

**The "Refresh data" button works.** The app serves the dashboard from a small web server bound
to `127.0.0.1`, reachable only with a token generated at start-up, so the button can run the
refresh on this machine and reload the page when it finishes. Nothing is exposed to the network
and nothing keeps running after you close the window.

| Option | What it does |
|---|---|
| `--refresh` | refresh before opening |
| `--no-refresh` | open straight away |
| `--max-age 4` | stale after 4 hours |
| `--browser edge` | `chrome`, `edge`, `chromium` or `default` |
| `--no-server` | open the file directly; the button then shows instructions instead |

Extra options are forwarded to the kit's refresh script, for example `--workers 6`, `--check`
or `--login`.

More in [DESKTOP_APP.md](DESKTOP_APP.md).

---

## Put it on your desktop

Assuming Python and the Salesforce CLI are already installed:

| System | How | Result |
|---|---|---|
| **Windows** | double-click `create_desktop_shortcut_windows.bat` | a shortcut with its own icon on your Desktop |
| **macOS** | double-click `create_desktop_app_macos.command` | a real `.app` in `~/Applications`, ready for Launchpad and the Dock |
| **Linux** | see [DESKTOP_APP.md](DESKTOP_APP.md) | a `.desktop` entry in the menu |

From then on, one click opens the app, and the **Refresh data** button inside it updates the
data without touching the terminal.

---

## Prefer not to install anything?

There is also a **Claude skill** that builds the same dashboard inside a conversation, reading
Salesforce through your own connector. No Python, no Salesforce CLI, nothing on your machine:
you ask, Claude returns the HTML.

It lives in the internal field asset library, not here, because it carries the queries and the
business rules. Ask the SE team for `sei-report.skill`, click **Save skill**, then say
*"Generate my SEI report"* in any chat.

| | Claude skill | Local kit (this repo) |
|---|---|---|
| Setup | one click | ~10 minutes, once |
| Speed | a few minutes | about 1 minute |
| Uses Claude usage | yes | no |
| Works offline | no | yes, with the last data |
| Desktop icon and live refresh button | no | yes |

---

## Updating

- **Internal kit** (dashboard and rules): ask the team for the new version and unzip over it.
  History and local data are kept.
- **This repository:** `git pull`, or download the ZIP again and replace the files.

---

## Troubleshooting

| Message | What to do |
|---|---|
| `Crie o config.json…` | step 2 above |
| `Salesforce CLI ("sf") not found` | run the installer and **open a new terminal** |
| "Salesforce CLI" app blocked at sign-in | ask your Salesforce admin to allow it for your profile |
| `Dashboard not found` | the internal kit is not in the folder yet (step 4) |
| Incomplete Salesforce access | the script writes a report in the folder; send it to your admin |
| Opened in a tab, not a window | install Edge or Chrome, or use `--browser default` |
| `python` is not recognized (Windows) | reinstall Python ticking **Add Python to PATH**, or use `py -3` |
| The dashboard font looks different | the brand font loads from the internet; offline it falls back to the system font |

More in [INSTALL.md](INSTALL.md). Step-by-step Windows test: [WINDOWS_TEST.pt-BR.md](WINDOWS_TEST.pt-BR.md).

---

## Privacy

The dashboard holds the data **your** Salesforce access allows you to see, and its header shows
your name as the person who refreshed it. These scripts store no token: the session lives in the
Salesforce CLI's own storage on your machine.

Share the generated HTML only with people allowed to see that information, and **never** share
the raw data folders (`sei_raw/`) or publish the dashboard anywhere.

---

## Files in this repository

| File | What for |
|---|---|
| `install_windows.bat` + `install_windows.ps1` | Windows setup |
| `install_macos.command` | macOS setup |
| `install_linux.sh` | Linux setup (no sudo) |
| `verify.py` | checks Python, Salesforce CLI, sign-in and the kit |
| `sei_desktop.py` | serves the dashboard locally, opens the app window, runs the refresh |
| `SEI_Desktop.bat` / `.command` / `.sh` | app launchers per system |
| `create_desktop_shortcut_windows.bat` + `.ps1` | Desktop shortcut on Windows |
| `create_desktop_app_macos.command` | `.app` bundle on macOS |
| `icon.ico`, `icon.icns`, `icon.png` | the app icon per platform |
| `config.example.json` | template for `config.json` (never committed) |
| `INSTALL.md`, `DESKTOP_APP.md` | detailed guides |
| `README.pt-BR.md`, `WINDOWS_TEST.pt-BR.md` | Portuguese versions |
| `SECURITY.md`, `NOTICE.md` | what never belongs here, and usage rules |

Internal tool supporting the Sales Engineering team.

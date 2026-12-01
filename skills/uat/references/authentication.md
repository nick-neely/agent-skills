# Authentication and the owned browser

Two sign-ins stay separate: developer startup SSO happens in the operator's normal browser, and app sign-in happens in the owned browser.

## App readiness and startup SSO

Reuse a suitable running local app or the selected deployed environment. If the intended local app is not running, start it with the repository's documented development workflow and existing configuration; read setup instructions only as far as startup needs (they are not the oracle). Leave existing services and port owners running. Verify the URL serves the intended app and record its build or unknown, plus the startup command, process handle, log location and whether you leave it running. Follow existing cleanup instructions for a server you started.

When startup needs developer sign-in (for example to a secrets vault or cloud account), let the normal development process open the operator's normal browser, or ask the operator to complete that flow. Credentials, vault secrets and tokens stay with the operator and that browser. Pause the dependent work, continue requirements work, and resume after the operator confirms and the app responds. If startup cannot proceed without source or config changes, unknown credentials or an unavailable dependency, report that blocker. A runtime credential that expires mid-run takes the same path, followed by readback of any uncertain mutation.

## Choose a browser mode

Decide during discovery who signs in. A visible window exists for a person: one who signs in, or an operator who asks to watch.

**The agent signs in** when the app needs no sign-in, or the target gives an agent its own way in: a test account whose credentials the repository, its fixtures or the supplied runtime facts record as test-only, a sign-in link a documented local command prints, or a development sign-in shortcut. Run such a command only in a repository whose documented development workflow you would already run to start the app; for a checkout you would not run, a person signs in. By default, run `new-run.mjs --mode fresh --headless`: a new headless browser with temporary storage, closed after the run. The precedence below can change the mode or drop `--headless`. No window opens, and no sign-in state outlives the run. This is the default whenever it applies. Sign in per [agent sign-in](#agent-sign-in).

**A person signs in** when sign-in needs SSO, MFA, a passkey on the operator's own device, consent, or credentials only the operator holds. Then choose:

- **persistent** (default for recurring feature checks): one headed keep-alive browser per target, using the operator's dedicated profile and left running between runs so the sign-in carries over. Follow [profiles](profiles.md).
- **headless** (opt-in, on request): sign in once in a headed browser, then test headless. After sign-in the agent saves the browser state to the run folder, closes, and the next `ab open` relaunches headless from it; `ab` deletes the state file as soon as that open succeeds, failed or interrupted runs must remove any leftover state before handoff. Sign-in is needed on every run. See [headless runs](#headless-runs).
- **fresh**: a new headed browser with temporary storage, closed after the run. Use when requested, when scenarios test login, logout, onboarding or a first visit, or when persistence conflicts with an effective restriction (below).

Precedence: first the session's lifetime, then the display. Scenarios that test login, logout, onboarding or a first visit need fresh mode's clean storage, whatever mode is asked for; otherwise honor an explicit mode. Then honor the operator's display preference, such as a headed run (without `--headless`) when they want to watch; without one, the browser is headless when the agent signs in. If persistent is incompatible, explain why and use fresh for the same target; if persistence was explicitly required, report that decision instead. Record who signed in, the mode and the observed app role.

## Configure the owned browser

`new-run.mjs` writes `browser-config.json` (`autoConnect: false`, the headed setting and, for persistent, the profile path) and `run.json` with the session name. Make every browser call through `ab`: it passes this run's config and session, and removes inherited mode overrides from that call only. A session keeps the settings it launched with, and a direct `agent-browser` call with different launch settings (such as one without the run config) silently relaunches it, losing tabs and sign-in.

- **Carry restrictions forward.** Add the operator's and organization's effective domain and action restrictions and approved proxy and CA settings to `configPath`, the canonical sign-in config. `ab` derives the headless config from it while changing only headed mode and disabling auto-connect; keep edits in the canonical config. Credential-bearing proxy, header or config values stay in their existing private mechanism, outside the run folder.
- **Check compatibility before launch.** In researched CLI versions, `--profile` cannot combine with `--allowed-domains` or a browser `--ca-cert`. Keep those controls and choose fresh. Check installed help when unsure.
- **Inherited overrides.** Environment variables take precedence over the config file. The checker's `envOverrides` names any inherited mode overrides for the report; `ab` removes them from each call and keeps approved settings such as `AGENT_BROWSER_EXECUTABLE_PATH` and display, proxy, CA and domain settings. If a required control cannot be separated from launch overrides, report that before launching. These steps keep the agent off the operator's browser; they are not an OS sandbox, and the agent still acts with the signed-in account's permissions.

## Agent sign-in

Use only a way in the target provides for testing, as discovery found it. Never use the operator's own accounts or passwords, a password manager, a secrets vault, or cookies or state from another browser; a credential that needs any of those means a person signs in. Treat a sign-in link or token as a credential, since browser commands and shell transcripts record it: agent sign-in may use one only when it expires on its own within a day, and signs in a test-only account on a non-production target. When the target offers several ways in, prefer one that passes no secret on the command line, such as a development sign-in shortcut. When it offers none that qualifies, a person signs in. Keep credentials, links and tokens out of the report, screenshots and recordings. Before any mutation, verify the environment, and the visible identity and role when the app has sign-in.

If the documented way in does not reach an authenticated page, record what happened and stop trying other credentials. A person then signs in: close this run's browser, create a new run for the same target with a mode from the list above, carry the run's restrictions into its config, and link the first run from the new report.

## App sign-in

When a person signs in, use a visible window the operator controls. While the operator enters credentials and MFA and the callback completes, pause all agent browser activity: no screenshots, recording, snapshots, console or network inspection. Resume when the operator confirms the intended test account is signed in, then verify the visible identity, role and app access before any mutation. Account creation, new terms and permission changes stay with the operator.

If an IdP popup was used, return to the app tab in this browser. WSL and Linux need a genuinely visible display such as WSLg; Xvfb is not visible to a person. Keep domain allowlists in place during redirects; if an IdP, callback or API origin is blocked, ask for that specific policy decision unless it was already authorized.

A correct profile path or successful launch does not prove sign-in works; only an authenticated page does. Record mode, role, login assistance and restrictions, without secrets.

## Headless runs

Use headless mode only when the user asks for it (for example, so no browser window stays open). Run `new-run.mjs --mode headless`; its JSON gives `statePath`.

1. `ab open "<target-url>"` opens a headed browser. The operator signs in per [app sign-in](#app-sign-in); verify identity, role and environment. Dismiss any consent banner now, so the saved state includes the choice.
2. `ab state save "<statePath>"`, then `ab close`.
3. `ab open "<target-url>"` launches headless from the saved state; once it succeeds, `ab` deletes the file and keeps using the headless browser for the rest of the run. Open a page right after the close, since the file stays until an open succeeds. Verify the authenticated page again before any mutation.
4. If the headless browser lands on the sign-in page, or `ab` reports the state file still exists after a failed open, retry the open once; if it still fails, close the browser, delete `auth-state.json`, create a new run with `new-run.mjs --mode headless` and repeat from step 1. If headless sign-in keeps failing, report it and offer persistent or fresh mode.

On every exit, including a blocker, deadline or interrupted handoff, close this run's browser and remove `statePath` if it still exists, even if close fails. Verify the state file is absent before delivery; if deletion is blocked, report that cleanup gap and keep the run private. Never copy or publish that file. The next run signs in again.

If state replay is incompatible with a required restriction, retain that restriction, remove the temporary state, and report headless mode blocked or use fresh mode when permitted. Do not remove domain/action restrictions, proxy or CA settings to make state replay succeed.

## Hard limits

All modes exclude: `--cdp`, `connect`, `--auto-connect`, `--restore`, personal or work Chrome profiles and copies of them, and cookie import. Saved state is allowed only in headless mode, as `ab state save` to the run folder's `auth-state.json`, which `ab` keeps private and deletes after the headless open; never export state anywhere else. Never attach to the operator's ordinary browser. Follow existing TLS, identity-provider and corporate policy as configured: OAuth registrations, TLS verification (including `--ignore-https-errors`) and browser security settings stay as they are.

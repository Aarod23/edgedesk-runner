# Edge Desk Mac research runner (built 2026-12-20)

Hands-free research batches on Adrian's Mac. Private repo **Aarod23/edgedesk-runner** (Adrian creates it; GitHub won't let
Claude create repos). A cron line on the Mac (`runner.py --twice`, every minute = a check every 30 seconds; replaced the
launchd agent, which never started when set up over SSH) checks the repo's `main` branch with one `git ls-remote`, runs each
new job once, and pushes results back. Research only.

## Submit a job (any thread or the nightly routine)
Attach the repo with add_repo (owner Aarod23, repo edgedesk-runner, access push), then push to `main`:

    jobs/<job-id>/run.sh      required; run as `bash run.sh` with the job folder (a copy) as the working directory
    jobs/<job-id>/job.json    optional: {"title": "...", "timeout_min": 120}   (default 120, max 480)
    jobs/<job-id>/...         any other files the job needs (scripts, small inputs)

- job-id: letters, digits, `._-`, max 80, unique forever (a finished id never runs again; use a new id to rerun).
  Convention: `YYYYMMDD-HHMM-short-name`, e.g. `20261220-1700-night-retest`.
- Environment: `$PY` = ~/EdgeDesk/.venv/bin/python, `$OUT` = write outputs here (copied back), `$CACHE` = shared download
  cache kept between jobs (put HistData zips etc. here), `$EDGEDESK` = ~/EdgeDesk (read-only), `$TMPDIR`, `$JOB_ID`.
- Jobs may READ ~/EdgeDesk data (quantlab/data, earlier batches' work/zips, logs). They can't write anywhere in the home folder
  except their job folder, `$OUT`, `$TMPDIR` and `$CACHE` (macOS sandbox; the write fails). They can't read keys.json, any
  *.env / *secret* / *credential* / *.pem / *.key / *signin* / *login* / *passw* / *token* / *cookie* file under ~/EdgeDesk, ~/.ssh, the keychain, ~/.aws, gh config, .netrc.
  Network is open (free data downloads). Jobs must not kill processes, place orders, sign in anywhere or touch the engine;
  engine changes still go to Adrian by hand with his yes.
- Runs only outside 9:25 AM-4:05 PM ET Monday-Friday. A job still running at 9:25 AM is stopped and rerun after 4:05 PM
  (max 3 tries). One job at a time, in name order, at nice 15.

## Read results
`results/<job-id>/status.json` (state: done / failed / timeout / rejected / requeued / sandbox_failed / market_open /
stopped_by_hand; `final`, exit_code, minutes, skipped files), `log.txt` (stdout+stderr, cut to 5 MB), `out/` (plain files only,
40 MB per file, 90 MB per job; links are skipped).
Usually there within a minute of the job ending. Read with `git pull` or
`gh api repos/Aarod23/edgedesk-runner/contents/results/<id>/status.json --jq .content | base64 -d`.

Is it alive? `gh api 'repos/Aarod23/edgedesk-runner/contents/heartbeat.txt?ref=heartbeat' --jq .content | base64 -d`
(pushed every 10 minutes and on every state change: idle / running <id> / waiting for 4:05 PM ET / paused / error / disabled).

## Controls
- Pause from here: push a file named `PAUSE` at the repo root (delete it to resume). On the Mac: `touch ~/EdgeDesk/runner/PAUSE`.
- Stop the running job on the Mac: `touch ~/EdgeDesk/runner/STOP_JOB`.
- The runner never updates itself from the repo. To change runner.py, rebuild setup_runner.sh
  (`cat setup_head.sh runner.py setup_tail.sh > setup_runner.sh`) and Adrian reruns it.
- If the sandbox self-check ever fails before a job, the runner writes state/DISABLED and stops until setup is rerun.
- Undo everything on the Mac: `bash ~/EdgeDesk/runner/uninstall.sh`, then delete the deploy key (and repo if wanted) on GitHub.

## Setup (Adrian, once, from the Windows PC in PowerShell)
    scp -i $HOME\.ssh\mac_admin_ed25519 $HOME\Downloads\setup_runner.sh arod@100.109.13.54:~/
    ssh -i $HOME\.ssh\mac_admin_ed25519 arod@100.109.13.54 "bash ~/setup_runner.sh"
It prints a PUBLIC key line; that goes in as a deploy key with write access on the repo (Claude can add it if pasted).

## Live test 2026-12-20 12:28 ET (job 20261220-0001-hello, run by hand)
Done in 5 s: Python 3.12.16 + numpy 2.5.5; keys.json, ~/.ssh, ~/EdgeDesk/scripts and home writes blocked; $OUT, $CACHE,
internet allowed. Results pushed to the repo.

## Automatic pickup checked 2026-12-20 12:36 ET
After the cron fix (runner 1.1), job 20261220-0002-auto-check was pushed at 12:36:28 ET and ran by itself at 12:36:35
(done in 5 s, results back at 12:36:40). Cron line: `* * * * * ~/EdgeDesk/.venv/bin/python ~/EdgeDesk/runner/runner.py --twice`;
the Mac's other cron line is kept (backup in state/crontab.before-runner).

## Tested here (Linux, test mode without the macOS sandbox, local bare repo)
Queues during market hours and runs after 4:05 PM ET; done / failed / rejected statuses; symlink and hard-link outputs skipped;
job stopped at the open is requeued and rerun; a job pushed while results are being pushed (rebase); state file lost ->
finished jobs are not rerun; heartbeat branch; --twice. Not testable here: macOS sandbox-exec and cron (setup self-tests the sandbox
on the Mac and refuses to turn on if it doesn't block what it should).

---
name: why
description: Find out why this Mac went to sleep and stopped a download, build, backup or AI agent, using the Mac's own power log. Use when the user asks why their Mac slept, when it slept or woke, whether it stayed awake overnight or with the lid closed, or why a long job stopped while they were away. macOS only. Reads only, changes nothing.
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/sleepcheck") Bash("${CLAUDE_SKILL_DIR}/scripts/sleepcheck" *)
---

# Why did my Mac sleep?

Run the checker. It only reads.

```bash
"${CLAUDE_SKILL_DIR}/scripts/sleepcheck"
```

If it prints `NOT A MAC`, Claude is running somewhere else, such as claude.ai or a cloud session, and cannot see the user's Mac. Say so, and ask them to run `pmset -g log | grep -E " (Sleep|Wake|DarkWake) " | tail -50` in Terminal on the Mac and paste the result, or to ask again in Claude Code on that Mac. Read a pasted log with the table below.

With no options it covers last night (18:00 yesterday to noon today). If the user names another time, use `--hours 6`, or `--from "2026-12-20 01:00" --to "2026-12-20 09:00"` in the Mac's local time.

## Answer

Reply in the user's language, in plain words, in this order:

1. **When and why**, in one sentence: "Your Mac went to sleep at 05:51 because nobody was using it."
   If there are several sleeps, lead with the one that fits the job that stopped. Skip sleeps of a few seconds.
2. **The clue, if there is one.** `let go before` names programs that stopped keeping the Mac awake shortly before. That is timing, not proof: say "about five minutes after X let go", not "because of X".
3. **One fix** that fits the cause (below). Not a list of everything.

How to read the rest:
- `background wakes`: the screen was off and the Mac was partly running. Short ones are normal upkeep. In long ones a job may have gone on.
- `power then`: the power at the moment it fell asleep, not before. For the hours it kept running, use the `power` line under `STILL RUNNING`.
- `STILL RUNNING WITH THE SCREEN OFF`: it did not sleep then, even with the lid closed.
- `RESULT no sleep found`: say so. The job stopped for another reason, such as the network, an error, or a prompt waiting for an answer. Offer to look at that instead.
- `NOTE the log only goes back to`: say which hours are unknown. Do not guess.
- A cause with no plain explanation: quote it. Apple publishes no list of these words, so do not invent a meaning.

## Fixes

| Cause | Suggest |
|---|---|
| Nobody was using it (Idle Sleep) | Start the job with `caffeinate -i`, for example `caffeinate -i npm run build`. For a job that is already running: `caffeinate -i -w <process number>`. It ends by itself. |
| Lid closed, plugged in | `caffeinate -s` in a Terminal window before closing the lid. It counts only while plugged in. Or connect a display, keyboard and mouse. |
| Lid closed, on battery | `caffeinate` cannot stop this one. Leave the lid open, or plug in. The other ways are below. |
| Battery nearly empty | Plug in for long jobs. |
| Heat limit | Give it air and a hard surface. Do not suggest ways to keep a hot Mac awake. |
| Someone chose Sleep | Nothing to fix. |

Only when the user needs the lid closed on battery, name both ways and their catch:
- `sudo pmset -a disablesleep 1`, and `sudo pmset -a disablesleep 0` afterwards. It stays on until they set it back, so a forgotten Mac can run until the battery is empty.
- An app that turns it on and puts it back afterwards.

A closed Mac that keeps working gets warm and uses more battery. A Mac managed by a company may not allow either way.

If `NOW` says `disablesleep on`, add one short line: this Mac will not sleep until that is set back. If an app turned it on, switch it off in that app. If the user typed it, `sudo pmset -a disablesleep 0`.

## Limits

- Never run `sudo`, `pmset` with anything other than `-g`, or `caffeinate` for the user from this skill. Show the command and let them decide.
- Do not install or open any app.

# mac-sleep-check

Your Mac was supposed to finish a download, a build or an AI task overnight, and it didn't. Ask Claude Code:

> Why did my Mac sleep last night?

It answers with the time, the reason (nobody was using it, the lid was closed, the battery ran out), which program stopped keeping the Mac awake just before, and one fix that fits.

## Install

In Claude Code:

```
/plugin install mac-sleep-check --marketplace gianting/mac-sleep-check
```

On a version before 2.1.275, use two lines: `/plugin marketplace add gianting/mac-sleep-check`, then `/plugin install mac-sleep-check@mac-sleep-tools`.

Then ask your question, or type `/mac-sleep-check:why`. Claude may ask once before it runs the script.

## What it does on your Mac

- Reads the power log that macOS already keeps (`pmset -g log`), the current sleep settings and the last start-up time.
- Changes nothing. It never asks for your password.
- Gives Claude times, battery level and names of programs. No file names, web addresses or window titles.

It needs macOS and Claude Code. You can also run the script by itself: `plugins/mac-sleep-check/skills/why/scripts/sleepcheck --hours 6`.

## Good to know

The log usually covers the last several days, not more. Apple publishes no list of the words in it, so the plain explanations are how we read them after comparing the log with what we did to a Mac.

Most of the time the fix is free: put `caffeinate -i` in front of your command. For a closed lid on battery, one of the options Claude may name is [Sleepless Mac](https://oneboypro.com/sleepless/), an app by the author of this plugin.

## Tests

`python3 tests/run.py` feeds made-up logs to the script and checks the words that come out. It touches nothing on the Mac.

## Licence

MIT

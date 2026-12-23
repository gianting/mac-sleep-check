#!/usr/bin/env python3
"""python3 tests/run.py : made-up logs in, expected words out. Touches nothing on this Mac."""
import os, subprocess, sys, tempfile
X = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../plugins/mac-sleep-check/skills/why/scripts/sleepcheck')
def ev(t, kind, text, tz='+0800'): return f'{t} {tz} {kind:<20}\t{text}'
def sleep(t, why, p='AC', c=80, to='Sleep', tz='+0800'): return ev(t, 'Sleep', f"Entering {to} state due to '{why}':TCPKeepAlive=active Using {p} (Charge:{c}%) 30 secs", tz)
def dark(t, tz='+0800'): return ev(t, 'DarkWake', 'DarkWake from Deep Idle [CDNP] : due to rtc/Maintenance Using AC (Charge:80%) 45 secs', tz)
def wake(t, tz='+0800'): return ev(t, 'Wake', 'DarkWake to FullWake from Deep Idle [CDNVA] : due to UserActivity Assertion Using AC (Charge:80%)', tz)
def plug(t, p, c=80): return ev(t, 'Assertions', f'Summary- [System: PrevIdle kDisp] Using {p}(Charge: {c})')
def gone(t, who, act='Released', kind='PreventUserIdleSystemSleep', held='02:00:00'): return ev(t, 'Assertions', f'PID 77({who}) {act} {kind} "/secret/file.txt" {held}  id:0x0x1 [System: PrevIdle]')
A = ev('2026-12-01 00:00:00', 'Assertions', 'Summary- [System: PrevIdle] Using AC(Charge: 80)')
W = ['--from', '2026-12-10 18:00', '--to', '2026-12-11 12:00']
CASES = [
 ('idle sleep names what let go', [A, gone('2026-12-11 01:50:00', 'ffmpeg'), sleep('2026-12-11 02:00:00', 'Idle Sleep'), wake('2026-12-11 08:00:00')], W,
  ['1 time', '2026-12-11 02:00:00', 'nobody was using the Mac', 'plugged in, battery 80%', 'after 6 h 00 min', 'ffmpeg stopped keeping it awake at 01:50:00 (had held 2 h 00 min)'], ['secret', 'background wake']),
 ('lid closed on battery', [A, sleep('2026-12-10 23:00:00', 'Clamshell Sleep', 'Batt', 55), wake('2026-12-11 07:00:00')], W, ['the lid was closed', 'on battery, battery 55%'], []),
 ('first cause wins over upkeep', [A, sleep('2026-12-11 02:00:00', 'Idle Sleep'), dark('2026-12-11 03:00:00'), sleep('2026-12-11 03:01:00', 'Maintenance Sleep'), dark('2026-12-11 04:00:00'), sleep('2026-12-11 04:01:00', 'Maintenance Sleep'), wake('2026-12-11 08:00:00')], W,
  ['1 time', 'Idle Sleep', '2 background wakes', '2 min in total'], ['Maintenance']),
 ('opening the lid is not a background wake', [A, sleep('2026-12-11 02:00:00', 'Idle Sleep'), dark('2026-12-11 08:00:00'), wake('2026-12-11 08:00:05')], W, ['after 6 h 00 min'], ['background wake']),
 ('lid closed but kept running', [A, sleep('2026-12-10 23:00:00', 'Clamshell Sleep', to='DarkWake'), wake('2026-12-11 07:00:00')], W, ['no sleep found', 'STILL RUNNING', '8 h 00 min'], ['SLEEP 1']),
 ('dark first, then upkeep: keeps the real cause', [A, sleep('2026-12-11 01:00:00', 'Idle Sleep', to='DarkWake'), sleep('2026-12-11 01:00:30', 'Sleep Service Back to Sleep'), wake('2026-12-11 07:00:00')], W, ['cause         Idle Sleep'], ['Service']),
 ('empty battery, then a restart', [A, sleep('2026-12-11 04:00:00', 'Low Power Sleep', 'Batt', 2), ev('2026-12-11 09:00:00', 'Start', 'powerd process is started')], W, ['battery was nearly empty', 'the Mac started up again'], []),
 ('unknown cause is quoted', [A, sleep('2026-12-11 04:00:00', 'Banana Sleep'), wake('2026-12-11 05:00:00')], W, ['Banana Sleep (no plain explanation known'], []),
 ('heat', [A, sleep('2026-12-11 04:00:00', 'Thermal Emergency Sleep'), wake('2026-12-11 05:00:00')], W, ['heat limit'], ['cable']),
 ('heat later in the same sleep has its time', [A, sleep('2026-12-11 02:00:00', 'Idle Sleep'), dark('2026-12-11 02:01:00'), sleep('2026-12-11 02:01:20', 'Thermal Emergency Sleep'), wake('2026-12-11 08:00:00')], W, ['cause         Idle Sleep', 'heat limit, at 02:01:20'], []),
 ('plugged in all night, asleep when unplugged', [A, sleep('2026-12-10 23:00:00', 'Clamshell Sleep', to='DarkWake', c=100), plug('2026-12-11 08:50:18', 'Batt', 100), gone('2026-12-11 08:50:10', 'ChatGPT', kind='NoIdleSleepAssertion'), sleep('2026-12-11 08:50:18', 'Clamshell Sleep', 'Batt', 100), plug('2026-12-11 08:50:34', 'AC', 100), wake('2026-12-11 08:50:34')], W,
  ['power then    on battery, battery 100%; the power cable was pulled at 08:50:18', 'power         plugged in all the time', '9 h 50 min'], ['ChatGPT']),
 ('unplugged while it ran', [A, sleep('2026-12-10 23:00:00', 'Clamshell Sleep', to='DarkWake'), plug('2026-12-11 01:00:00', 'Batt'), plug('2026-12-11 02:30:00', 'AC'), wake('2026-12-11 07:00:00')], W, ['plugged in at first; on battery from 01:00:00; plugged in from 02:30:00'], ['cable']),
 ('on battery for hours is not a pulled cable', [A, plug('2026-12-10 20:00:00', 'Batt'), sleep('2026-12-10 23:00:00', 'Idle Sleep', 'Batt', 55), wake('2026-12-11 07:00:00')], W, ['on battery, battery 55%\n'], ['cable']),
 ('closed lid: caffeinate -s counts', [A, gone('2026-12-10 22:59:50', 'caffeinate', kind='PreventSystemSleep'), sleep('2026-12-10 23:00:00', 'Clamshell Sleep'), wake('2026-12-11 07:00:00')], W, ['caffeinate stopped keeping it awake'], []),
 ('no sleep', [A, wake('2026-12-10 09:00:00')], W, ['no sleep found'], ['SLEEP 1']),
 ('still asleep at the end', [A, sleep('2026-12-11 04:00:00', 'Idle Sleep')], W, ['not within the hours checked'], []),
 ('log starts too late', [sleep('2026-12-11 04:00:00', 'Idle Sleep'), wake('2026-12-11 05:00:00')], W, ['only goes back to 2026-12-11 04:00:00', '1 time'], []),
 ('hours before the log', [ev('2026-12-20 00:00:00', 'Assertions', 'x')], W, ['RESULT unknown'], ['no sleep found']),
 ('empty log', [], W, ['could not be read'], ['RESULT']),
 ('sleep outside the hours', [A, sleep('2026-12-09 04:00:00', 'Idle Sleep'), wake('2026-12-09 05:00:00')], W, ['no sleep found'], []),
 ('log written in another time zone', [A, sleep('2026-12-10 13:00:00', 'Idle Sleep', tz='-0500'), wake('2026-12-10 14:00:00', '-0500')], W, ['2026-12-11 02:00:00', 'after 1 h 00 min'], []),
 ('system programs are left out', [A, gone('2026-12-11 01:59:00', 'coreaudiod'), gone('2026-12-11 01:59:30', 'Google Chrome', 'ClientDied', 'NoIdleSleepAssertion'), sleep('2026-12-11 02:00:00', 'Idle Sleep'), wake('2026-12-11 08:00:00')], W, ['Google Chrome'], ['coreaudiod']),
 ('default hours, asked in the morning', [A, sleep('2026-12-11 02:00:00', 'Idle Sleep'), wake('2026-12-11 08:00:00')], [], ['2026-12-10 18:00:00 to 2026-12-11 09:30:00', '1 time'], []),
 ('many sleeps are shortened', [A] + [x for i in range(12) for x in (sleep(f'2026-12-11 {i % 12:02}:00:00', 'Idle Sleep'), wake(f'2026-12-11 {i % 12:02}:{10 + i}:00'))], W, ['12 times', 'Only the 10 longest', 'SLEEP 12'], ['SLEEP 1\n', 'SLEEP 2\n']),
]
bad = 0
for name, log, args, want, never in CASES:
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write('PM ASL data store\n' + '\n'.join(log) + '\n'); f.flush()
        r = subprocess.run([X, '--log', f.name, *args], capture_output=True, text=True, env={'TZ': 'Asia/Taipei', 'SLEEPCHECK_NOW': '2026-12-11 09:30', 'PATH': '/usr/bin:/bin'})
    miss = [w for w in want if w not in r.stdout] + ['NOT ' + n for n in never if n in r.stdout] + ([r.stderr.strip()] if r.stderr or r.returncode else [])
    bad += bool(miss); print('FAIL' if miss else 'ok  ', name, miss or '')
    if miss: print(r.stdout)
for args in (['--from', 'yesterday'], ['--bogus'], ['--from', '2026-12-11 10:00', '--to', '2026-12-11 09:00'], ['--log', '/nope']):
    r = subprocess.run([X, *args], capture_output=True, text=True); ok = r.returncode != 0 and r.stderr; bad += not ok; print('ok  ' if ok else 'FAIL', 'refuses', args)
r = subprocess.run(['/usr/bin/perl', '-e', 'BEGIN { $^O = "linux" } my $f = shift; do $f; die $@ if $@', X], capture_output=True, text=True); ok = r.stdout.startswith('NOT A MAC') and 'RESULT' not in r.stdout; bad += not ok; print('ok  ' if ok else 'FAIL', 'says so when this is not a Mac')
print('all passed' if not bad else f'{bad} failed'); sys.exit(bool(bad))

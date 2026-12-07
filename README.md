# spacex-launch-tracker

A command-line tracker for upcoming SpaceX launches, live countdowns, and per-vehicle success rates, built on the free [Launch Library 2](https://thespacedevs.com/llapi) API.

No API key, no dependencies, just Python 3.8+.

## Usage

```bash
# Next 10 SpaceX launches with countdowns
python3 spacex_tracker.py

# Only Starship flights
python3 spacex_tracker.py --vehicle Starship

# Success rate by vehicle family over the last 100 launches
python3 spacex_tracker.py --stats

# JSON output for piping into other tools
python3 spacex_tracker.py --json
```

## Example output

```
Launch                                    NET (UTC)           Countdown       Pad                         Status
--------------------------------------------------------------------------------------------------------------------
Falcon 9 Block 5 | NROL-53                2026-12-10 14:01    T-2d 14h 09m    Space Launch Complex 4E     Go
Falcon 9 Block 5 | USSF-321               2026-12-13 00:20    T-5d 00h 28m    Space Launch Complex 4E     Go
```

## How it works

- `/launch/upcoming/?lsp__id=121` filters the Launch Library to SpaceX as the launch service provider.
- Countdowns are computed against the launch NET ("no earlier than") time in UTC.
- `--stats` walks recent launches and buckets them by vehicle family (Falcon 9, Falcon Heavy, Starship) to compute success rates.

## Ideas for extensions

- A `--watch` mode that polls and alerts when a Starship test flight is 1 hour out
- Export to iCal so launches land on your calendar

# Linnegatan Barrier Checker

A small Python script that tells me whether the railway barrier at Linnegatan is probably up or down, using live train data from Trafikverket (the Swedish Transport Administration).

## Why I built this

I live right next to the railway, and I have two ways to get to work. The route along the tracks, past the level crossing at Linnegatan, is by far the best one. It's shorter and quicker, but only if the barrier is up. If a train is passing, I end up standing there waiting, and then the other route would have been faster.

So instead of guessing every morning, I wrote a script that checks the live train traffic and tells me whether the barrier is likely down right now, when the last train passed and when the next one is coming. That way I know which way to go before I leave the house.

## How it works

1. The script sends a request to **Trafikverket's open API** for all train announcements (arrivals and departures) at Halmstad Central (`Hd`).
2. It filters out the trains that actually pass the Linnegatan crossing, meaning trains departing towards, or arriving from, the stations in `NORTHBOUND`.
3. For each train it uses the most accurate time available:
   - actual time (`TimeAtLocation`), otherwise
   - estimated time (`EstimatedTimeAtLocation`), otherwise
   - scheduled time (`AdvertisedTimeAtLocation`)
4. If any train passes within **±3 minutes** of the current time, the barrier is assumed to be down.
5. Cancelled trains are ignored.

## Example output

```
========================================
The barrier at Linnegatan is PROBABLY UP right now

Last passage: train 1043 (Avgang) 12.4 min ago
Next passage: train 1046 (Ankomst) in 7.8 min
========================================
```

## Getting started

### 1. Get an API key

Register for a free account at [Trafikverket's open data portal](https://data.trafikverket.se/) and create an API key.

### 2. Install dependencies

Requires Python 3.7 or later.

```bash
pip install requests
```

### 3. Set your API key as an environment variable

The key is read from an environment variable so it never ends up in the code or on GitHub.

**Windows (PowerShell):**
```powershell
setx TRAFIKVERKET_API_KEY "your-api-key-here"
```
Then open a new terminal window.

**macOS / Linux:**
```bash
export TRAFIKVERKET_API_KEY="your-api-key-here"
```

### 4. Run the script

```bash
python barrier_status.py
```

## Configuration

At the top of the script you can adjust:

| Setting | Description |
|---|---|
| `NORTHBOUND` | Station signatures for trains that pass the crossing |
| `WINDOW_MINUTES` | How many minutes before and after a train passes the barrier is assumed to be down (default: 3) |

## Limitations

- This is an **estimate**, not a sensor. The script doesn't know the real state of the barrier, only when trains are expected to pass.
- The 3-minute window is a rough guess at how long the barrier stays down.
- Freight trains and other traffic not in the passenger timetable may not show up.

## Ideas for the future

- Run it automatically every morning and send a notification to my phone
- Recommend which route to take based on the next train
- Fine-tune the time window by timing the barrier in real life

## Author

- Gustaf ([@Gusnor9718](https://github.com/Gusnor9718))

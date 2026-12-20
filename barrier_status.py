import os
import requests
from datetime import datetime, timezone

API_KEY = os.environ["TRAFIKVERKET_API_KEY"]
URL = "https://api.trafikinfo.trafikverket.se/v2/data.json"

# Station signatures for trains that pass the Linnegatan crossing
NORTHBOUND = {"G", "N", "Jö", "Fur"}

# Minutes before/after a train passes during which the barrier is assumed to be down
WINDOW_MINUTES = 3

xml_request = f"""
<REQUEST>
<LOGIN authenticationkey="{API_KEY}" />
<QUERY objecttype="TrainAnnouncement" schemaversion="1.9" orderby="AdvertisedTimeAtLocation">
<FILTER>
<EQ name="LocationSignature" value="Hd" />
</FILTER>
<INCLUDE>ActivityType</INCLUDE>
<INCLUDE>AdvertisedTrainIdent</INCLUDE>
<INCLUDE>AdvertisedTimeAtLocation</INCLUDE>
<INCLUDE>EstimatedTimeAtLocation</INCLUDE>
<INCLUDE>TimeAtLocation</INCLUDE>
<INCLUDE>Canceled</INCLUDE>
<INCLUDE>FromLocation</INCLUDE>
<INCLUDE>ToLocation</INCLUDE>
</QUERY>
</REQUEST>
"""


def parse_time(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00"))


def passes_linnegatan(announcement):
    """Return True if the train passes the Linnegatan crossing (i.e. goes north)."""
    activity = announcement.get("ActivityType")
    from_locations = {x["LocationName"] for x in announcement.get("FromLocation", [])}
    to_locations = {x["LocationName"] for x in announcement.get("ToLocation", [])}

    # "Avgang" (departure) and "Ankomst" (arrival) are the values used by the API
    if activity == "Avgang" and to_locations & NORTHBOUND:
        return True
    if activity == "Ankomst" and from_locations & NORTHBOUND:
        return True
    return False


headers = {"Content-Type": "text/xml"}
response = requests.post(URL, data=xml_request.encode("utf-8"), headers=headers, timeout=10)
response.raise_for_status()
data = response.json()

now = datetime.now(timezone.utc)

try:
    announcements = data["RESPONSE"]["RESULT"][0].get("TrainAnnouncement", [])
except (KeyError, IndexError):
    announcements = []

last_passage = None  # most recent passage (in the past, negative diff)
next_passage = None  # next passage (in the future, positive diff)
barrier_down = False

for a in announcements:
    if a.get("Canceled") or not passes_linnegatan(a):
        continue

    time_str = (
        a.get("TimeAtLocation")
        or a.get("EstimatedTimeAtLocation")
        or a.get("AdvertisedTimeAtLocation")
    )
    if not time_str:
        continue

    passage_time = parse_time(time_str)
    diff = (passage_time - now).total_seconds() / 60

    if diff < 0 and (last_passage is None or diff > last_passage[1]):
        last_passage = (a, diff)
    if diff >= 0 and (next_passage is None or diff < next_passage[1]):
        next_passage = (a, diff)

    if abs(diff) <= WINDOW_MINUTES:
        barrier_down = True

print("=" * 40)
if barrier_down:
    print("The barrier at Linnegatan is PROBABLY DOWN right now")
else:
    print("The barrier at Linnegatan is PROBABLY UP right now")

if last_passage:
    a, d = last_passage
    print(f"\nLast passage: train {a['AdvertisedTrainIdent']} ({a['ActivityType']}) {abs(d):.1f} min ago")
if next_passage:
    a, d = next_passage
    print(f"Next passage: train {a['AdvertisedTrainIdent']} ({a['ActivityType']}) in {d:.1f} min")
print("=" * 40)
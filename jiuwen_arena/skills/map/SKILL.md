---
name: map
description: "Guide to the OpenStreetMap site (port 3000): searching places, directions and travel times by car, bike or foot, distances, place details such as phone numbers, and how to write the answer (units, time and distance formats, route order) or which search page to end on. Load it for any task that starts on the map."
---

# The map (OpenStreetMap, port 3000)

## Directions, travel times and distances
- To get a travel time or distance between places, use the site's own Directions page (the arrow icon next to the search box, or /directions). Type the places' names into the From and To boxes, as the task names them (for example "Pittsburgh" and "Philadelphia"), pick the mode (Car, Bicycle or Foot), and press Go. Do not put coordinates in those boxes and do not pick points near the places: read the time and distance the page shows for the named places. Do not use routing services from other websites.
- The page shows time as H:MM (for example "Time: 5:47") and distance in km or m. Read those numbers; do not compute your own.
- When a task describes places indirectly (a team's home, a city's nickname, a historic event), work out the place, then route between the **cities** themselves, not a stadium, arena or other building in them. For example, "home of the 1980 Super Bowl champions to home of the 1991 Super Bowl champions" is From "Pittsburgh" To "New York". Only type a building when the task names or describes a specific building.
- **Showing a route:** when the task asks to show a route, path or directions, leave the Directions page showing that route and answer in one sentence naming both ends with the building and the city, such as "The route from Gates and Hillman Centers, Pittsburgh to Independence Hall, Philadelphia", plus any travel time the task asks for. Do not answer just "Done".

## Place names on this site
Some places are named differently on this map than in the tasks. Type the site's name:
- "SCS CMU" (CMU's School of Computer Science) is "Gates and Hillman Centers", Pittsburgh.
- "Carnegie Science Museum" or "Pittsburgh science museum" is "Carnegie Science Center", Pittsburgh.
- "Carnegie Music Hall" in New York (NYC) is "Carnegie Hall", New York. It is a different place from "Carnegie Music Hall" in Pittsburgh, which keeps that name.

## Writing the answer
- **Durations:** give minutes with the unit, never a bare number. Under an hour write "Nmin", such as "13min" or "49 min". From one hour up write "Xh Ymin", such as "5h 47min" (convert the page's "5:47"). For a total over several legs, add the legs and give the total the same way.
- **Comparing modes:** when asked to compare walking and driving (or other modes), answer just "driving: Xmin, walking: Yh Zmin", one entry per mode, each in the duration format above.
- **Distances:** from 1 km up, give kilometers to one decimal place, with no space before km, such as "1.4km". Under 1 km, give whole meters as the page shows them, such as "557m" (not "0.6km"). Never a bare number.
- **Route order:** when asked for the best order to visit places, answer in one sentence: "The order is A, B, C", using the place names as the task writes them.
- **Phone numbers:** write the number without the country code and with no spaces, dashes or brackets, such as "4125785000" (not "+1 412 578 5000").

## Finding places around somewhere
- The two rules below are only for tasks worded "Find the <kind> around <place>" that ask no question. If the task asks you to tell, show or say something, see "Questions about nearby places" further down instead.
- When a task asks to find a kind of place around somewhere (parking, hotels, restaurants, bars around a place), search the site with the query "<kind> near <place>", in plural where it has one: "parking near carnegie mellon university", "hotels near carnegie mellon university", "restaurants near CMU ArtPark Lab", "bars near Carnegie Music Hall". For CMU or the CMU main campus, write the place as "carnegie mellon university", in lowercase. For other places, write the place name as the task gives it.
- Stay on that search's results page and finish there: submit "Done" without opening any result or answering anything else. The task is graded on that results page's address, so finish there even if it lists no results.

## Questions about nearby places
- Tasks such as "Tell me the closest restaurant(s) to ...", "Where is the nearest gas station from ...", "Where is the nearest pharmacy I can walk to within 20 minutes" or "Show me the walking distance from nearby hotels ... that take at most 5 minutes" are questions: they need a real answer, never "Done", even if a search page is open at the end.
- Find candidates by name searches (see the next section), compare them on the Directions page, and answer:
  - "Tell me the closest ...": just the place's name as the site writes it, such as "The Exchange"; list several names separated by commas if the task says "(s)" or several are equally close.
  - "Where is the nearest ...": the name and its address as the search result shows it, such as "Sunoco, North Craig Street, North Oakland, Pittsburgh", plus any distance or time the task asks for.
  - If no place meets the task's condition (for example no hotel within the stated walking time), answer "N/A".

## Phone numbers, websites, operators and opening hours
- A place's own page (/node/..., /way/...) does not work on this site, and the search results list does not show these details. Get them from the site's search service instead: open `/nominatim/search?q=<place name>&format=json&extratags=1` (for example `/nominatim/search?q=Western%20Pennsylvania%20Hospital&format=json&extratags=1`) and read the result's "extratags": "phone", "website", "operator" and "opening_hours".
- Check that the result's display_name is the place the task means (right name and town). If the place name finds nothing, simplify it or add the town.
- Copy the value as it is written there (apart from the phone number format above). Do not look for these details anywhere else.

## When a search finds nothing
- This site's search does not understand "near" or "around" phrases: a query such as "Hilton near Pittsburgh Airport" finds nothing. To look up a place, search its name or kind alone ("Hilton", "Hilton Pittsburgh Airport", "CVS", "supermarket") and pick the result in the right area, or use the Directions page.
- Search is not limited to the area on screen: a bare kind such as "supermarket" or "CVS" returns places anywhere in the region. To find the nearest one to a place, add the town or neighbourhood: "supermarket Moon Township", "CVS Oakland Pittsburgh", "Hilton Pittsburgh Airport". Then compare the candidates with the Directions page and keep the shortest route.
- A place's own page (/node/..., /way/..., /relation/...) may say it cannot be found. Use the search result's text for its address, and the search service above for its other details.
- Apart from that search service, do not study how the site works internally and do not call its other hidden addresses; if one query finds nothing, try a simpler one.

# roosterstats
Rooster is Dutch. Has nothing to do with roosters (the bird).

## Context
Urennorm: 3700 uur (VMBO) over 4 jaar. Dit zijn KLOK uren, geen LES uren.

[BRON](https://www.rijksoverheid.nl/onderwerpen/schooltijden-en-onderwijstijd/overzicht-aantal-uren-onderwijstijd)

## How to download source data
- Login (as a parent) to Magister Web
- Open "Agenda"
- Open your browser's Developer Tools (depends on browser) so that you get a network inspector
- Click on a certain date range in the "Agenda"
- Open the (just made) request in your network inspector
- Tweak the URL parameters to:
  - status=0
  - van=[insert your desired start date]
  - tot=[insert your desired end date]
- Make sure to use a range of max. 1 year to avoid running into response size limits
- Re-send the request
- Save the response as a .json file

Repeat this as much as you like until you have all dates you would like stats on.
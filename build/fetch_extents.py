"""Ask Nominatim for each landmark's real outline, so scoring can use the whole
feature instead of a single point. Saves raw results; nothing is judged here."""
import json, time, urllib.parse, urllib.request, os, sys

SRC = sys.argv[1]
OUT = 'extents_raw.json'
UA = {'User-Agent': 'pinpoint-build/1.0 (static geography game, one-off build)'}

# Where the plain name is ambiguous, or where the entry is really about a
# feature much larger than the town it was geocoded to.
QUERY = {
    'Great Barrier Reef': 'Great Barrier Reef',
    'Galapagos Islands': 'Galápagos, Ecuador',
    'Okavango Delta': 'Okavango Delta, Botswana',
    'Atacama Desert': 'Atacama Desert',
    'Serengeti': 'Serengeti National Park, Tanzania',
    'Svalbard Longyearbyen': 'Spitsbergen, Svalbard',
    'Socotra': 'Socotra, Yemen',
    'Christmas Island': 'Christmas Island, Australia',
    'Male': 'Malé, Maldives',
    'Amazon Meeting of Waters': 'Encontro das Águas, Manaus',
    'Patagonia Torres del Paine': 'Torres del Paine National Park, Chile',
    'Moai of Easter Island': 'Easter Island, Chile',
    'Nuku Hiva': 'Nuku Hiva, French Polynesia',
    'Bora Bora': 'Bora-Bora, French Polynesia',
    'Dead Sea': 'Dead Sea',
    'Lake Baikal': 'Lake Baikal, Russia',
    'Ha Long Bay': 'Hạ Long Bay, Vietnam',
    'Cappadocia': 'Cappadocia, Turkey',
    'Zanzibar Stone Town': 'Stone Town, Zanzibar',
    'Great Wall at Badaling': 'Badaling Great Wall, Beijing',
    'Mount Everest': 'Mount Everest',
    'Victoria Falls': 'Victoria Falls',
    'Niagara Falls': 'Niagara Falls, Ontario',
    'Iguazu Falls': 'Iguazu Falls',
    'Angel Falls': 'Salto Ángel, Venezuela',
    'Grand Canyon': 'Grand Canyon National Park, Arizona',
    'Yellowstone': 'Yellowstone National Park',
    'Banff': 'Banff National Park, Canada',
    'Salar de Uyuni': 'Salar de Uyuni, Bolivia',
    'Wadi Rum': 'Wadi Rum, Jordan',
    'Sossusvlei': 'Sossusvlei, Namibia',
    'Ngorongoro Crater': 'Ngorongoro Crater, Tanzania',
    'Milford Sound': 'Milford Sound, New Zealand',
    'Geirangerfjord': 'Geirangerfjorden, Norway',
    'Mesa Verde': 'Mesa Verde National Park, Colorado',
    'Santorini': 'Santorini, Greece',
    'Table Mountain': 'Table Mountain National Park, Cape Town',
    'Port Lockroy': 'Port Lockroy, Antarctica',
    'Nuuk': 'Nuuk, Greenland',
    'Timbuktu': 'Timbuktu, Mali',
    'Varanasi': 'Varanasi, India',
    'Marrakesh': 'Marrakesh, Morocco',
    'Hampi': 'Hampi, Karnataka',
    'Bagan': 'Bagan, Myanmar',
    'Tikal': 'Tikal National Park, Guatemala',
    'Pompeii': 'Pompeii archaeological site, Italy',
    'Carthage': 'Carthage, Tunisia',
    'Leptis Magna': 'Leptis Magna, Libya',
    'Persepolis': 'Persepolis, Iran',
    'Petra': 'Petra, Jordan',
    'Machu Picchu': 'Machu Picchu, Peru',
    'Great Zimbabwe': 'Great Zimbabwe National Monument',
    'Meroe pyramids': 'Meroë, Sudan',
    'Chichen Itza': 'Chichén Itzá, Mexico',
    'Mount Kilimanjaro': 'Kilimanjaro, Tanzania',
    'Mount Fuji': 'Mount Fuji, Japan',
    'Mount Kailash': 'Mount Kailash, Tibet',
    'Mount Sinai': 'Mount Sinai, Egypt',
    'Matterhorn': 'Matterhorn',
    'Uluru': 'Uluru, Northern Territory',
    'Pamukkale': 'Pamukkale, Turkey',
    'Lalibela rock-hewn churches': 'Lalibela, Ethiopia',
    'Chefchaouen': 'Chefchaouen, Morocco',
    'Cartagena walled city': 'Cartagena, Bolívar, Colombia',
    'Dubrovnik Old Town': 'Dubrovnik Old Town, Croatia',
    'Giant\u2019s Causeway': "Giant's Causeway, Northern Ireland",
    "Giant's Causeway": "Giant's Causeway, Northern Ireland",
}

places = json.load(open(SRC))
marks = [p for p in places if p['k'] == 'landmark']
done = json.load(open(OUT)) if os.path.exists(OUT) else {}
for i, p in enumerate(marks, 1):
    if p['n'] in done:
        continue
    q = QUERY.get(p['n'], f"{p['n']}, {p['c']}")
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({
        'q': q, 'format': 'json', 'limit': 1, 'accept-language': 'en',
        'polygon_geojson': 1, 'polygon_threshold': 0.002})
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
        done[p['n']] = {'q': q, 'hit': r[0] if r else None}
    except Exception as e:
        done[p['n']] = {'q': q, 'hit': None, 'err': str(e)}
    print(f"{i:>3}/{len(marks)} {p['n'][:34]:<34} "
          f"{(done[p['n']]['hit'] or {}).get('geojson', {}).get('type', 'NONE')}", flush=True)
    json.dump(done, open(OUT, 'w'))
    time.sleep(1.1)
print('saved', len(done))

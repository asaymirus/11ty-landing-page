import re
import json

def parse_boats(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split into boat blocks
    # Using specific class that wraps the link seems robust based on grep
    boat_blocks = content.split('<div class="list_a">')

    boats = []

    # Skip the first split part as it's header stuff
    for block in boat_blocks[1:]:
        boat = {}

        # ID
        id_match = re.search(r'href="/public/(\d+)"', block)
        if id_match:
            boat['id'] = id_match.group(1)

        # Name
        name_match = re.search(r'class="vname">([^<]+)</div>', block)
        if name_match:
            boat['name'] = name_match.group(1).strip()

        # Last Update
        away_match = re.search(r'class="away">([^<]+)</div>', block)
        if away_match:
            boat['last_update'] = away_match.group(1).strip()

        # Operator
        op_match = re.search(r'class="v_info1">([^<]+)</div>', block)
        if op_match:
            boat['operator'] = op_match.group(1).strip()

        # Location / Speed
        # There might be multiple "left fence" if looking broadly, but usually one main one in the dash_line
        loc_match = re.search(r'class="left fence">([^<]+)</div>', block)
        if loc_match:
            val = loc_match.group(1).strip()
            if 'knots' in val:
                boat['speed'] = val
            else:
                boat['location'] = val

        # Contact
        contact_match = re.search(r'href="tel:([\d\-\+]+)"', block)
        if contact_match:
            boat['contact'] = contact_match.group(1)

        # Type
        # Type is in <a class="box">TEXT</a>
        # We need to make sure we don't match the contact box which might have class="box" but usually wrapped in href.
        # But even if we match the contact box text, it might be the number.
        # Let's find all <a class="box"> matches and pick the one that is not a number.

        box_matches = re.findall(r'<a[^>]*class="box"[^>]*>([^<]+)</a>', block)
        # Note: the regex above matches content inside <a>...</a>.
        # If the contact is <a ...><img .../>123456</a>, the content is <img.../>123456.
        # My regex ([^<]+) won't match if there is an image tag inside.
        # Ideally, the "Type" box has no image and is just text.
        # "Fishing Dhoni"

        # Let's try to match strictly <a class="box">TEXT</a>
        type_match = re.search(r'<a class="box">([^<]+)</a>', block)
        if type_match:
             boat['type'] = type_match.group(1).strip()

        if 'id' in boat:
            boats.append(boat)

    return boats

data = parse_boats('public_list.html')
print(f"Found {len(data)} boats.")
with open('boats_data.json', 'w') as f:
    json.dump(data, f, indent=2)

# Print first 3 to verify
for b in data[:3]:
    print(b)

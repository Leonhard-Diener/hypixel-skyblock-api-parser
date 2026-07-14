import nbtlib
import io
import base64
import re
import json
#from Gemstone import Gemstone
from Gemstone import parse_gemstones
import gzip

def ItemData(auctions):
    items = []
    for auction in auctions:

        # check if auction is bin
        if auction['bin'] == True:

            # decode nbt data
            out = nbtlib.File.parse(fileobj = io.BytesIO(gzip.decompress(base64.b64decode(auction['item_bytes'])))) 

            # get item name and price
            name = str(out['i'][0]['tag']['display']['Name'])
            price = auction['price']

            # Lore
            unfiltred_lore = out['i'][0]['tag']['display']['Lore']
            cleaned_strings = [
            str(s).replace("TAG_String: ", "").strip() for s in unfiltred_lore
            ]
            lore = " ".join(cleaned_strings)

            # Gemstones
            #unlocked, gemstone, quality = Gemstone(lore)
            unlocked, gemstone, qualities = parse_gemstones(lore)


            # pet level, tier and held item
            Level = re.search(r'\[Lvl (\d+)\]', name)
            if Level:
                outPet = json.loads(str(out['i'][0]['tag']['ExtraAttributes']['petInfo']))
                petInfo = {
                    "level": Level.group(1),
                    "tier": outPet.get("tier", None),
                    "heldItem": outPet.get("heldItem", None),
                    "CandyUsed": outPet.get("candyUsed", None)
                }
            else:
                petInfo = None
            

            # recombulated
            recombulated = False
            try:
                if out['i'][0]['tag']['ExtraAttributes']['rarity_upgrades']:
                    recombulated = True
            except KeyError:
                pass

            # stars
            stars = {}
            if re.search(r'✪✪✪✪✪', name):
                stars['stars'] = 5
            elif re.search(r'✪✪✪✪', name):
                stars['stars'] = 4
            elif re.search(r'✪✪✪', name):
                stars['stars'] = 3
            elif re.search(r'✪✪', name):
                stars['stars'] = 2
            elif re.search(r'✪', name):
                stars['stars'] = 1
            else:
                stars['stars'] = 0

            # master stars
            if re.search(r'➊', name):
                stars['master_stars'] = 1
            elif re.search(r'➋', name):
                stars['master_stars'] = 2
            elif re.search(r'➌', name):
                stars['master_stars'] = 3
            elif re.search(r'➍', name):
                stars['master_stars'] = 4
            elif re.search(r'➎', name):
                stars['master_stars'] = 5
            else:
                stars['master_stars'] = 0

            # enchantments
            enchant_levels = []
            enchantments = []

            try:
                enchant = out['i'][0]['tag']['ExtraAttributes']['enchantments']
                for key, value in enchant.items():
                    enchantments.append(key)
                    enchant_levels.append(value)
            except KeyError:
                pass

            # hot potato books
            try:
                if out['i'][0]['tag']['ExtraAttributes']['hot_potato_count']:
                    potato_level = out['i'][0]['tag']['ExtraAttributes']['hot_potato_count']
            except(KeyError):
                potato_level = 0

            dictionary = {
            "name": name,
            "pet_info": petInfo,
            "price": price,
            "ItemLore": lore,
            "unlocked": unlocked,
            "gemstone": gemstone,
            "quality": qualities,
            "enchant_levels": enchant_levels,
            "enchantments": enchantments,
            "recombulated": recombulated,
            "potato_level": potato_level,
            "stars": stars['stars'],
            "master_stars": stars['master_stars'],
            "bytes": auction['item_bytes']
            # item upgrades (e.g. Kills on Final Destination or Fig axe) (probably in Lore or maybe in ExtraAttributes !! Lore is better)
            }

            items.append(dictionary)
    return items
        
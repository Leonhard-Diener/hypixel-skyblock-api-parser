# Hypixel SkyBlock Auction Parser

A Python tool that continuously polls the [Hypixel SkyBlock Ended Auctions API](https://api.hypixel.net/v2/skyblock/auctions_ended), decodes the raw NBT item data, and extracts structured item attributes for every Buy-It-Now sale.

---

## Features

- Polls the API automatically and only processes data when a new update is available
- Decodes gzip-compressed, Base64-encoded NBT item data using `nbtlib`
- Extracts the following attributes per item:

| Field | Description |
|---|---|
| `name` | Display name including star symbols |
| `price` | Sale price in coins |
| `ItemLore` | Full cleaned item lore |
| `stars` | Normal star count (0–5, via ✪) |
| `master_stars` | Master star count (0–5, via ➊–➎) |
| `enchantments` | List of enchantment names |
| `enchant_levels` | Corresponding enchantment levels |
| `recombulated` | Whether the item has been recombobulated |
| `potato_level` | Number of Hot Potato Books applied |
| `gemstone` | Gemstone type(s) found in lore |
| `unlocked` | Unlocked gemstone slots |
| `quality` | Gemstone quality/qualities |
| `pet_info` | Level, tier, held item, and candy used (pets only) |
| `bytes` | Raw Base64 item bytes for further processing |

---

## Project Structure

```
.
├── main.py        # Polling loop — fetches and triggers processing
├── ItemData.py    # NBT decoder and item attribute extractor
├── Gemstone.py    # Gemstone parser (parse_gemstones)
└── README.md
```

---

## Requirements

- Python 3.8+
- [`nbtlib`](https://pypi.org/project/nbtlib/)
- [`requests`](https://pypi.org/project/requests/)

Install dependencies:

```bash
pip install nbtlib requests
```

---

## Usage

```bash
python main.py
```

The script runs indefinitely. It checks for a new `lastUpdated` timestamp every 10 seconds and processes the full auction batch whenever fresh data is available. After processing, it waits 60 seconds before checking again (matching the API's ~60-second update cycle).

---

## How It Works

1. `main.py` requests `https://api.hypixel.net/v2/skyblock/auctions_ended` and compares the `lastUpdated` timestamp against the previous run.
2. On a new timestamp, `ItemData()` is called with the raw auction list.
3. Each auction is filtered to Buy-It-Now (`bin: true`) sales only.
4. The `item_bytes` field is Base64-decoded → gzip-decompressed → parsed as an NBT file.
5. Attributes are read directly from the NBT tree (`tag/display`, `tag/ExtraAttributes`) and from the item lore via regex.
6. A dictionary per item is returned for downstream use (storage, analysis, alerting, etc.).

---

## Notes

- Only **ended BIN auctions** are parsed; auction-style listings are skipped.
- Pet detection is regex-based (`[Lvl N]` in the display name); `petInfo` is `null` for non-pets.
- Star counts are detected by Unicode symbols in the item name (✪ for normal, ➊–➎ for master stars).
- `Gemstone.py` must expose a `parse_gemstones(lore: str)` function returning `(unlocked, gemstone, qualities)`.
- The `bytes` field is retained in output so items can be fully re-parsed later without hitting the API again.

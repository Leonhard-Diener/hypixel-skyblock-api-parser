import re
from typing import NamedTuple

# --- Konstanten für die Slot-Zustände (statt Magic Strings '8', '7') ---
LOCKED = '8'
UNLOCKED_EMPTY = '7'

# --- Gemstone-Symbole ---
SYMBOLS = '❤|❈|☘|✎|⸕|✧|❁|❂|☠|α|⚔'
SYMBOLS_SPECIAL = '⚔|☤|✦|❂'

SYMBOLS_SET = set(SYMBOLS.split('|'))
SYMBOLS_SPECIAL_SET = set(SYMBOLS_SPECIAL.split('|'))

# --- Gemstones: name -> (code, symbol) ---
GEMSTONES = {
    'ruby': ('c', '❤'),
    'amethyst': ('5', '❈'),
    'jade': ('a', '☘'),
    'sapphire': ('b', '✎'),
    'amber': ('6', '⸕'),
    'topaz': ('e', '✧'),
    'jasper': ('d', '❁'),
    'opal': ('f', '❂'),
    'onyx': ('8', '☠'),
    'aquamarine': ('3', 'α'),
    'citrine': ('4', '☘'),
    'peridot': ('2', '☘'),
}

# --- Qualities: name -> code ---
QUALITIES = {
    'rough': 'f',
    'flawed': 'a',
    'fine': '9',
    'flawless': '5',
    'perfect': '6',
}

# Reverse-Lookups für O(1)-Zugriff statt enumerate() + list(keys())[i]
CODE_TO_GEM = {code: name for name, (code, _symbol) in GEMSTONES.items()}
QUALITY_CODE_TO_NAME = {code: name for name, code in QUALITIES.items()}

# Regex zum Extrahieren der Gemstone-Slots aus dem ItemLore-Text.
# Gruppen: (quality_before, state, symbol, quality_after)
SLOT_PATTERN = re.compile(r'§(\w)\[§(\w)(' + SYMBOLS + r')§(\w)\]')


class Slot(NamedTuple):
    """Ein einzelner geparster Gemstone-Slot aus dem ItemLore-Text."""
    quality_before: str
    state: str
    symbol: str
    quality_after: str


def _is_locked(slot: Slot) -> bool:
    """Slot ist komplett gesperrt (kein Gemstone einsetzbar)."""
    return (
        slot.quality_before == LOCKED
        and slot.state == LOCKED
        and slot.symbol in SYMBOLS_SET
        and slot.quality_after == LOCKED
    )


def _is_unlocked_empty(slot: Slot) -> bool:
    """Slot ist freigeschaltet, aber (noch) ohne eingesetzten Gemstone."""
    return (
        slot.quality_before == LOCKED
        and slot.state == UNLOCKED_EMPTY
        and slot.symbol in SYMBOLS_SET
        and slot.quality_after == LOCKED
    )


def _match_gemstone(slot: Slot, match_symbol: bool) -> tuple[str, str] | None:
    """
    Prüft, welcher Gemstone (und welche Quality) in diesem Slot steckt.

    match_symbol=True  -> Code UND Symbol müssen zum selben Gemstone passen.
    match_symbol=False -> nur der Code muss passen (für "special" Gemstones,
                           deren Symbol nicht eindeutig einem Gemstone-Namen
                           zugeordnet werden kann).

    Gibt (gemstone_name, quality_name) zurück, oder None wenn nichts passt.
    Quality ist nur gesetzt, wenn quality_before == quality_after und der
    Code einer bekannten Quality entspricht.
    """
    gem_name = CODE_TO_GEM.get(slot.state)
    if gem_name is None:
        return None

    if match_symbol and GEMSTONES[gem_name][1] != slot.symbol:
        return None

    quality_name = None
    if slot.quality_before == slot.quality_after:
        quality_name = QUALITY_CODE_TO_NAME.get(slot.quality_before)

    return gem_name, quality_name


def parse_gemstones(item_lore: str) -> tuple[int, list[str], list[str | None]]:
    """
    Parst Gemstone-Slots aus einem ItemLore-Text.

    Returns:
        unlocked_count: Anzahl freigeschalteter, aber leerer Slots.
        gemstones: Liste der erkannten Gemstone-Namen (ein Eintrag pro Slot
                    mit Gemstone, index-synchron zu `qualities`).
        qualities: Liste der zugehörigen Qualities (None, falls keine
                    eindeutige Quality erkannt wurde).
    """
    unlocked_count = 0
    gemstones: list[str] = []
    qualities: list[str | None] = []

    for raw_match in SLOT_PATTERN.findall(item_lore):
        slot = Slot(*raw_match)

        if _is_locked(slot):
            continue  # gesperrter Slot -> überspringen

        if _is_unlocked_empty(slot):
            unlocked_count += 1
            continue

        result = _match_gemstone(slot, match_symbol=True)

        # "special" Gemstones: Symbol allein reicht, Code-Match wird
        # zusätzlich ohne Symbol-Abgleich versucht.
        if result is None and slot.symbol in SYMBOLS_SPECIAL_SET:
            result = _match_gemstone(slot, match_symbol=False)

        if result is not None:
            gem_name, quality_name = result
            gemstones.append(gem_name)
            qualities.append(quality_name)

    return unlocked_count, gemstones, qualities
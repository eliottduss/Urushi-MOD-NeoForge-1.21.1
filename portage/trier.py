"""Trie les blocs et objets d'Urushi entre ce que le portage garde et ce qu'il retire.

Lit le registre src/main/java/com/iwaliner/urushi/ItemAndBlockRegister.java et écrit portage/tri.csv :
identifiant, famille, classe Java créée, décision. Les décisions sont celles d'Eliott du 3 décembre 2026,
expliquées dans portage/TRI.md.

Usage, depuis la racine du dépôt : python portage/trier.py
"""
import csv
import os
import re
import sys
from collections import Counter

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRE = os.path.join(RACINE, "src/main/java/com/iwaliner/urushi/ItemAndBlockRegister.java")
SORTIE = os.path.join(RACINE, "portage/tri.csv")

# Familles : la première règle qui correspond à l'identifiant l'emporte.
REGLES = [
    ("Dimension Kakuriyo", r"kakuriyo|^yomi|_yomi|yomotsuhegui|lantern_plant|lycoris|quartz_cluster|eulalia|jadeite|chalcopyrite|limonite|_gold_ore|sazare_ishi|rock$|^ghost_.*portal"),
    ("Créatures", r"spawn_egg|kitsunebi|sakura_head|additional_heart"),
    ("Magie", r"element|jufu|magatama|amber|sacred_rock|hokora|emitter|_tank(_tier\d)?$|mirror|sanbo|marker|filler|spike|puzzle|visualization_goggles|petrified|^ghost_|magonote|shide|igniter|kakuriyo_chronicles"),
    ("Forge du fer et katana", r"hot_iron|quenched|ironsand|crushed_iron|stacked_iron|iron_katana|hammer$"),
    ("Gadgets et automatisme", r"climbing_rope|drawstring_bag|invisible|auto_crafting|hopper|null_block|shiitake_goggles|freezing_display|^coin$|senryoubako|uchiwa|wagasa"),
    ("Eau chaude (onsen)", r"hot_spring"),
    ("Cuisine et cultures", r"crop|rice|dough|noodle|udon|tawara|senbakoki|dirt_furnace|cauldron|oil_extract|fryer|fermentation|kettle|hibachi|shichirin|tea|salt|sushi|^plate$|paddy|shiitake|bamboo_cup|soy|miso|tofu|dango|mochi|yokan|ramen|sake|tokkuri|ochoko|mandarin$|mandarin_slice|egg|shrimp|tsuna|salmon|squid|sweetfish|karaage|yakitori|abura_?age|inari|gyudon|butadon|tkg|sekihan|gomoku|kanten|kansui|vegetable_oil|matcha|pickled|azuki|green_onion|straw|malt|syari|mochocho|hiyayakko|^so$|tuna|^raw_|seasoning|minced|mustard|cheese|fruit|ohagi"),
]
MACHINES_DECO = r"sandpaper|rainwater_tank|silkworm_farm|chiseled_lacquer_log|cocoon|silk_thread"
NATURE = r"sapling|leaves|_log$|_wood$|bark|bamboo|ajisai|morning_glory|potted|silkworm|lacquer|urushi_ball"
# Identifiants que les motifs rangeraient mal.
EXCEPTIONS = {
    "ramen_long_chochin": "Construction",
    "sushi_noren": "Construction",
    "wooden_hokora": "Construction",
    "ghost_lantern": "Construction",
    "pink_ghost_lantern": "Construction",
    "light_purple_ghost_lantern": "Construction",
    "purple_ghost_lantern": "Construction",
    "light_blue_ghost_lantern": "Construction",
    "rainwater_tank": "Machines de la déco",
    "raw_urushi_ball": "Nature et bois",
    "raw_ibushi_kawara": "Construction",
    "bamboo_charcoal": "Nature et bois",
    "mandarin_leaves": "Nature et bois",
}

# Décisions : déco en créatif et en boutique (ni recettes, ni machines, ni ingrédients), plats retirés,
# blocs de déco de Kakuriyo gardés, eau de l'onsen, boutons invisibles et faux murs gardés.
INGREDIENTS = r"kawara$|^tiny_.*_dye$|^([a-z_]+_)?silk$|wood_chip|gold_leaf|_bark$|urushi_ball|bamboo_charcoal|cocoon|silk_thread|^silkworm$|^sandpaper_block$"
DECO_KAKURIYO = r"yomi_stone|^(smooth_)?jadeite_(block|slab|stairs|brick|brick_slab|brick_stairs|pillar)$|eulalia|lycoris|lantern_plant_block|quartz_cluster"
GADGETS_GARDES = r"hot_spring|invisible_|^ghost_(dirt|stone|plaster|sand_coast|wattle_and_daub|concrete)$"


def lire_registre(chemin):
    """Une entrée par déclaration RegistryObject non commentée : (identifiant, classe Java créée)."""
    texte = open(chemin, encoding="utf-8").read()
    texte = re.sub(r"/\*.*?\*/", "", texte, flags=re.S)
    texte = re.sub(r"//[^\n]*", "", texte)
    debut = re.compile(r"public static final RegistryObject<([^=]*)>\s+\w+\s*=\s*[\w.]+\(\s*\"([^\"]+)\"")
    starts = list(debut.finditer(texte))
    for n, m in enumerate(starts):
        typ, ident = m.groups()
        if "CreativeModeTab" in typ:
            continue
        corps = texte[m.end():starts[n + 1].start() if n + 1 < len(starts) else len(texte)]
        classes = [c for c in re.findall(r"new\s+([A-Z]\w*)", corps)
                   if c not in ("Item", "BlockItem") and not c.startswith("BlockBehaviour")]
        yield ident, classes[0] if classes else ("Item" if "Item" in typ else "")


def famille(ident):
    if ident in EXCEPTIONS:
        return EXCEPTIONS[ident]
    for nom, motif in REGLES:
        if re.search(motif, ident):
            return nom
    if re.search(MACHINES_DECO, ident):
        return "Machines de la déco"
    if re.search(NATURE, ident):
        return "Nature et bois"
    return "Construction"


def decision(ident, fam):
    if fam == "Machines de la déco" or re.search(INGREDIENTS, ident):
        return "retiré : sert seulement à fabriquer"
    if fam in ("Construction", "Nature et bois"):
        return "gardé"
    if fam == "Dimension Kakuriyo" and re.search(DECO_KAKURIYO, ident):
        return "gardé : déco de Kakuriyo"
    if re.search(GADGETS_GARDES, ident):
        return "gardé : outil de construction"
    return "retiré"


def main():
    lignes = []
    for ident, classe in lire_registre(REGISTRE):
        fam = famille(ident)
        lignes.append((ident, fam, classe, decision(ident, fam)))
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "famille", "classe", "decision"])
        w.writerows(lignes)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{len(lignes)} entrées")
    for d, n in Counter(l[3] for l in lignes).most_common():
        print(f"{n:5}  {d}")


if __name__ == "__main__":
    main()

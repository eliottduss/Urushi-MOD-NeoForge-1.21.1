"""Retire les ressources (assets et data) du contenu qu'on ne garde pas pour Ukiyo.

Usage, depuis la racine du dépôt : python portage/retirer_ressources.py [--appliquer]
Sans --appliquer, le script dit seulement ce qu'il retirerait.

Ce qu'on garde se déduit du code, déjà nettoyé :
- blocs et objets : les déclarations restantes d'ItemAndBlockRegister ;
- modèles et textures : ce qu'atteignent les états de blocs et les modèles d'objets gardés, plus les textures que le
  code Java nomme lui-même (coussins, interface du meuble, images d'aide) ;
- tags : ceux que le code lit, ceux qu'ils citent, et les tags de Minecraft ou de Forge qui contiennent encore un bloc
  ou un objet du mod ;
- traductions : celles des blocs et objets gardés et celles dont le code cite la clé ;
- arbres : les formes que les pousses font pousser (ConfiguredFeatureRegister).
Tout le reste part : recettes, progrès, dimension Kakuriyo, structures, génération du monde, livre Patchouli,
compatibilité avec des mods que le serveur n'a pas.
"""
import json
import os
import re
import shutil
import sys

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
JAVA = os.path.join(RACINE, "src", "main", "java", "com", "iwaliner", "urushi")
RES = os.path.join(RACINE, "src", "main", "resources")
ASSETS = os.path.join(RES, "assets", "urushi")
DATA = os.path.join(RES, "data")
APPLIQUER = "--appliquer" in sys.argv


def lire(chemin):
    return open(chemin, encoding="utf-8", newline="").read()


def lire_java(chemin):
    """Source Java sans ses commentaires, qui gardent des déclarations abandonnées."""
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", lire(chemin), flags=re.S)


def textes_java():
    for d, _, fs in os.walk(JAVA):
        for f in fs:
            if f.endswith(".java"):
                yield lire_java(os.path.join(d, f))


# --- Ce que le code garde -------------------------------------------------------------------------------------------
registre = lire_java(os.path.join(JAVA, "ItemAndBlockRegister.java"))
blocs, objets = set(), set()
for aide, ident in re.findall(r'\b(B|BW|BP|BNoTab|BN|BLOCKS\.register|ITEMS\.register)\("([a-z0-9_]+)"', registre):
    if aide != "ITEMS.register":
        blocs.add(ident)
    if aide not in ("BN", "BLOCKS.register"):
        objets.add(ident)
java = "\n".join(textes_java())
litteraux = set(re.findall(r'"([^"\\]*)"', java))
particules = set(re.findall(r'register\("([a-z0-9_]+)"', lire_java(os.path.join(JAVA, "ParticleRegister.java"))))
sons = set(re.findall(r'"([a-z0-9_]+)"', lire_java(os.path.join(JAVA, "SoundRegister.java"))))
entites = set(re.findall(r'register\("([a-z0-9_]+)"', lire_java(os.path.join(JAVA, "EntityRegister.java"))))
arbres = set(re.findall(r'registerKey\("([a-z0-9_]+)"\)', lire_java(os.path.join(JAVA, "ConfiguredFeatureRegister.java"))))

a_retirer = []  # chemins (fichiers ou dossiers) relatifs à RES


def retirer(chemin_abs):
    a_retirer.append(os.path.relpath(chemin_abs, RES).replace("\\", "/"))


def ecrire_json(chemin, donnees):
    """Réécrit un JSON en gardant l'indentation et les fins de ligne du fichier d'origine."""
    origine = lire(chemin)
    retrait = re.search(r"\n([ \t]+)\S", origine)
    nl = "\r\n" if "\r\n" in origine else "\n"
    texte = json.dumps(donnees, indent=retrait.group(1) if retrait else 2, ensure_ascii=False)
    fin = nl if origine.endswith("\n") else ""
    open(chemin, "w", encoding="utf-8", newline="").write(texte.replace("\n", nl) + fin)


def fichiers(dossier):
    for d, _, fs in os.walk(dossier):
        for f in fs:
            yield os.path.join(d, f)


# --- data -------------------------------------------------------------------------------------------------------------
for dossier in ["urushi/recipes", "urushi/advancements", "urushi/dimension", "urushi/dimension_type", "urushi/structures",
                "urushi/forge", "urushi/patchouli_books", "urushi/tags/worldgen", "forge/tags/worldgen", "minecraft/recipes",
                "botanypots", "fuelgoeshere", "supplementaries"]:
    if os.path.isdir(os.path.join(DATA, dossier)):
        retirer(os.path.join(DATA, dossier))

worldgen = os.path.join(DATA, "urushi", "worldgen")
for sous in os.listdir(worldgen):
    if sous != "configured_feature":
        retirer(os.path.join(worldgen, sous))
for f in os.listdir(os.path.join(worldgen, "configured_feature")):
    if f[:-5] not in arbres:
        retirer(os.path.join(worldgen, "configured_feature", f))

butins = os.path.join(DATA, "urushi", "loot_tables")
butins_gardes = []
for f in fichiers(butins):
    rel = os.path.relpath(f, butins).replace("\\", "/")
    if rel.startswith("blocks/") and rel[7:-5] in blocs:
        butins_gardes.append(f)
    else:
        retirer(f)

def objets_donnes(noeud):
    texte = json.dumps(noeud)
    return re.findall(r'"name": "urushi:([a-z0-9_]+)"', texte)


# Un tirage qui ne donne que des objets retirés (fruits, objet d'un bloc d'animation qui n'en a pas) disparaît ;
# un butin sans tirage disparaît aussi : le bloc ne lâche alors rien.
butins_reecrits = {}
for f in butins_gardes:
    donnees = json.loads(lire(f))
    tirages = []
    for tirage in donnees.get("pools", []):
        donnes = objets_donnes(tirage)
        absents = [i for i in donnes if i not in objets]
        if absents and len(absents) == len(donnes):
            continue
        if absents:
            sys.exit(f"{os.path.relpath(f, RES)} : un tirage mêle objets gardés et retirés ({absents}), à régler à la main")
        tirages.append(tirage)
    if not tirages:
        retirer(f)
    elif len(tirages) != len(donnees["pools"]):
        donnees["pools"] = tirages
        butins_reecrits[f] = donnees


# Tags : (espace, genre, chemin) -> fichier. Le genre est blocks, items, fluids...
def cle_tag(f):
    rel = os.path.relpath(f, DATA).replace("\\", "/").split("/")
    return rel[0], rel[2], "/".join(rel[3:])[:-5]


tags = {}
for espace in os.listdir(DATA):
    dossier = os.path.join(DATA, espace, "tags")
    if os.path.isdir(dossier):
        for f in fichiers(dossier):
            if "/worldgen/" not in f.replace("\\", "/"):
                tags[cle_tag(f)] = f


def valeur(v):
    return v["id"] if isinstance(v, dict) else v


tags_mod_gardes = {("urushi", "blocks", n) for n in re.findall(r'ResourceLocation\(ModCoreUrushi\.ModID,\s*"([a-z0-9_/]+)"\)', lire_java(os.path.join(JAVA, "TagUrushi.java")))}
contenus = {}
while True:
    avant = set(tags_mod_gardes)
    contenus.clear()
    for (espace, genre, chemin), f in tags.items():
        connus = blocs if genre == "blocks" else objets if genre == "items" else None
        gardees = []
        for v in json.loads(lire(f))["values"]:
            iv = valeur(v)
            if iv.startswith("#"):
                ns, p = iv[1:].split(":", 1)
                if ns == "urushi" and ("urushi", genre, p) not in tags_mod_gardes and espace != "urushi":
                    continue
            elif iv.startswith("urushi:") and connus is not None and iv[7:] not in connus:
                continue
            gardees.append(v)
        du_mod = [v for v in gardees if valeur(v).lstrip("#").startswith("urushi:")]
        if espace == "urushi" and (espace, genre, chemin) not in tags_mod_gardes:
            continue
        if espace != "urushi" and not du_mod:
            continue
        contenus[(espace, genre, chemin)] = gardees
        for v in gardees:
            iv = valeur(v)
            if iv.startswith("#urushi:"):
                tags_mod_gardes.add(("urushi", genre, iv[8:]))
    if tags_mod_gardes == avant:
        break
tags_reecrits = {}
for cle, f in tags.items():
    if cle not in contenus:
        retirer(f)
    else:
        donnees = json.loads(lire(f))
        if donnees["values"] != contenus[cle]:
            donnees["values"] = contenus[cle]
            tags_reecrits[f] = donnees

# --- assets -----------------------------------------------------------------------------------------------------------
for dossier in ["patchouli_books"]:
    retirer(os.path.join(ASSETS, dossier))
retirer(os.path.join(RES, "assets", "minecraft", "font"))  # pictogrammes des éléments de la magie

etats = os.path.join(ASSETS, "blockstates")
a_voir = []
for f in os.listdir(etats):
    if f[:-5] in blocs:
        a_voir.append(os.path.join(etats, f))
    else:
        retirer(os.path.join(etats, f))
for ident in objets:
    a_voir.append(os.path.join(ASSETS, "models", "item", ident + ".json"))
for f in os.listdir(os.path.join(ASSETS, "particles")):
    if f[:-5] in particules:
        a_voir.append(os.path.join(ASSETS, "particles", f))

modeles_vus, textures_vues = set(), set()
for lit in litteraux:
    if lit.startswith("urushi:textures/"):
        textures_vues.add(os.path.normpath(os.path.join(ASSETS, lit[7:])))
for cle in ("connectable_block", "connectable_block_blue", "connectable_block_purple", "roof_45", "roof_225"):
    # Images d'aide affichées par ClientNonBusSetUp, dont le chemin est assemblé dans UrushiUtils.
    assert cle in litteraux, cle
    textures_vues.add(os.path.normpath(os.path.join(ASSETS, "textures", "gui", cle + ".png")))

manquants = []
while a_voir:
    f = os.path.normpath(a_voir.pop())
    if f in modeles_vus:
        continue
    if not os.path.exists(f):
        manquants.append(os.path.relpath(f, RES))
        continue
    modeles_vus.add(f)
    for ref in re.findall(r'"((?:urushi:)?[a-z0-9_]+/[a-z0-9_/.]+)"', lire(f)):
        p = ref[7:] if ref.startswith("urushi:") else ref
        if not ref.startswith("urushi:") and "particles" not in f:
            continue  # sans espace de noms, c'est Minecraft
        modele = os.path.normpath(os.path.join(ASSETS, "models", p + ".json"))
        texture = os.path.normpath(os.path.join(ASSETS, "textures", p + ".png"))
        if os.path.exists(modele):
            a_voir.append(modele)
        if os.path.exists(texture):
            textures_vues.add(texture)
    if "particles" in f:
        for t in json.loads(lire(f)).get("textures", []):
            textures_vues.add(os.path.normpath(os.path.join(ASSETS, "textures", "particle", t.split(":")[-1] + ".png")))

for f in fichiers(os.path.join(ASSETS, "models")):
    if os.path.normpath(f) not in modeles_vus:
        retirer(f)
for f in fichiers(os.path.join(ASSETS, "particles")):
    if os.path.normpath(f) not in modeles_vus:
        retirer(f)
for f in fichiers(os.path.join(ASSETS, "textures")):
    n = os.path.normpath(f)
    if n not in textures_vues and not (n.endswith(".png.mcmeta") and n[:-7] in textures_vues):
        retirer(f)

# Sons
sons_json = json.loads(lire(os.path.join(ASSETS, "sounds.json")))
sons_gardes = {k: v for k, v in sons_json.items() if k in sons}
fichiers_sons = {s.split(":")[-1] for v in sons_gardes.values() for s in v["sounds"]}
for f in os.listdir(os.path.join(ASSETS, "sounds")):
    if f[:-4] not in fichiers_sons:
        retirer(os.path.join(ASSETS, "sounds", f))


# Traductions
def cle_gardee(cle):
    parties = cle.split(".")
    if cle in litteraux:
        return True
    if parties[0] in ("block", "item", "entity", "sounds") and parties[1] == "urushi":
        reste = ".".join(parties[2:])
        return reste in {"block": blocs, "item": objets, "entity": entites, "sounds": sons}[parties[0]]
    if parties[:2] == ["info", "urushi"]:
        return ".".join(parties[2:]) in litteraux
    if parties[0] in ("fluid", "fluid_type") and parties[1] == "urushi":
        return True
    return cle in ("itemGroup.urushi", "itemGroup.urushi_plaster", "itemGroup.urushi_wood")


langues = {}
cles_retirees = set()
for f in os.listdir(os.path.join(ASSETS, "lang")):
    chemin = os.path.join(ASSETS, "lang", f)
    texte = lire(chemin)
    lignes = texte.splitlines(keepends=True)
    gardees = []
    for ligne in lignes:
        m = re.match(r'\s*"((?:[^"\\]|\\.)*)"\s*:', ligne)
        if m and not cle_gardee(m.group(1)):
            cles_retirees.add(m.group(1))
            continue
        gardees.append(ligne)
    # La dernière entrée ne doit pas garder de virgule.
    for i in range(len(gardees) - 1, -1, -1):
        if gardees[i].strip() == "}":
            j = i - 1
            while not gardees[j].strip():
                j -= 1
            gardees[j] = re.sub(r",(\s*)$", r"\1", gardees[j])
            break
    nouveau = "".join(gardees)
    attendu = {k: v for k, v in json.loads(texte).items() if cle_gardee(k)}
    assert json.loads(nouveau) == attendu, f"{f} : une clé tient sur plusieurs lignes"
    langues[chemin] = nouveau

# --- Bilan ------------------------------------------------------------------------------------------------------------
a_retirer = sorted(set(a_retirer))
compte = sum(sum(1 for _ in fichiers(os.path.join(RES, p))) if os.path.isdir(os.path.join(RES, p)) else 1 for p in a_retirer)
print(f"{len(blocs)} blocs et {len(objets)} objets gardés")
print(f"{compte} fichiers de ressources à retirer, {len(tags_reecrits)} tags et {len(butins_reecrits)} butins à réécrire, "
      f"{len(cles_retirees)} clés de traduction à retirer")
print("Tags gardés :", ", ".join(sorted(f"{e}:{g}/{c}" for e, g, c in contenus)))
print("Clés retirées hors blocs et objets :", ", ".join(sorted(k for k in cles_retirees if not k.startswith(("block.", "item.")))))
if manquants:
    print("Modèles introuvables (déjà absents dans l'original) :", ", ".join(sorted(manquants)))

if APPLIQUER:
    for p in a_retirer:
        chemin = os.path.join(RES, p)
        if os.path.isdir(chemin):
            shutil.rmtree(chemin)
        elif os.path.exists(chemin):
            os.remove(chemin)
    for f, donnees in {**tags_reecrits, **butins_reecrits}.items():
        ecrire_json(f, donnees)
    for chemin, texte in langues.items():
        open(chemin, "w", encoding="utf-8", newline="").write(texte)
    sons_txt = json.dumps(sons_gardes, indent=2, ensure_ascii=False) + "\n"
    open(os.path.join(ASSETS, "sounds.json"), "w", encoding="utf-8", newline="\n").write(sons_txt)
    for d, _, _ in os.walk(RES, topdown=False):
        if not os.listdir(d):
            os.rmdir(d)
    print("Appliqué.")

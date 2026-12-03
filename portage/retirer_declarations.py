"""Retire de ItemAndBlockRegister.java les déclarations que portage/tri.csv marque comme retirées.

Une déclaration va de « public static final RegistryObject<...> nom = ...("id" » jusqu'au point-virgule qui la
termine, parenthèses et accolades équilibrées. Les commentaires et les chaînes sont respectés.
Affiche les noms de variables retirés, pour corriger ensuite les références restantes ailleurs dans le code.

Usage, depuis la racine du dépôt : python portage/retirer_declarations.py
"""
import csv
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRE = os.path.join(RACINE, "src/main/java/com/iwaliner/urushi/ItemAndBlockRegister.java")
TRI = os.path.join(RACINE, "portage/tri.csv")

DEBUT = re.compile(r"[ \t]*public static final RegistryObject<[^=]*>\s+(\w+)\s*=\s*[\w.]+\(\s*\"([^\"]+)\"")


def fin_instruction(texte, i):
    """Indice juste après le « ; » qui termine l'instruction, hors chaînes et blocs imbriqués.

    i est juste après l'identifiant entre guillemets, donc déjà dans la parenthèse de l'appel d'enregistrement.
    """
    profondeur = 1
    n = len(texte)
    while i < n:
        c = texte[i]
        if c == '"':
            i += 1
            while texte[i] != '"':
                i += 2 if texte[i] == "\\" else 1
        elif texte.startswith("//", i):
            i = texte.index("\n", i)
        elif texte.startswith("/*", i):
            i = texte.index("*/", i) + 1
        elif c in "({[":
            profondeur += 1
        elif c in ")}]":
            profondeur -= 1
        elif c == ";" and profondeur == 0:
            return i + 1
        if profondeur < 0:
            raise ValueError(f"parenthèses déséquilibrées vers le caractère {i}")
        i += 1
    raise ValueError("instruction non terminée")


def zones_commentaires(texte):
    zones = [(m.start(), m.end()) for m in re.finditer(r"/\*.*?\*/", texte, re.S)]
    zones += [(m.start(), m.end()) for m in re.finditer(r"//[^\n]*", texte)]
    return zones


def main():
    retires = {r["id"] for r in csv.DictReader(open(TRI, encoding="utf-8")) if r["decision"].startswith("retiré")}
    gardes = {r["id"] for r in csv.DictReader(open(TRI, encoding="utf-8")) if not r["decision"].startswith("retiré")}
    texte = open(REGISTRE, encoding="utf-8", newline="").read()
    commentaires = zones_commentaires(texte)
    morceaux, pos, variables = [], 0, []
    for m in DEBUT.finditer(texte):
        if m.start() < pos or any(a <= m.start() < b for a, b in commentaires):
            continue
        var, ident = m.groups()
        if ident not in retires:
            continue
        if ident in gardes:
            # Même identifiant gardé sous une autre classe (bloc gardé, objet retiré ou l'inverse) : à trancher à la main.
            print(f"ambigu, laissé en place : {var} ({ident})", file=sys.stderr)
            continue
        fin = fin_instruction(texte, m.end())
        # Emporter la fin de ligne pour ne pas laisser de ligne vide.
        if texte.startswith("\r\n", fin):
            fin += 2
        elif texte.startswith("\n", fin):
            fin += 1
        morceaux.append(texte[pos:m.start()])
        pos = fin
        variables.append(var)
    morceaux.append(texte[pos:])
    with open(REGISTRE, "w", encoding="utf-8", newline="") as f:
        f.write("".join(morceaux))
    print("\n".join(variables))
    print(f"{len(variables)} déclarations retirées", file=sys.stderr)


if __name__ == "__main__":
    main()

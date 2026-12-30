# Refaire la mesure

À faire quand le modèle change ou quand Lucas dit que les dessins se ressemblent.

**Avec l'outil d'origine**, dans Claude Code (https://github.com/mshumer/unslop) :

```sh
python3 unslop.py --domain "illustrations techniques en SVG" --type visual --count 20 --concurrency 3
```

Chaque échantillon est un appel à Claude : 20 dessins consomment du quota. Prévenir Lucas avant.

**À la main** : dix sujets variés, dessinés sans charger ce skill, si possible dans des conversations neuves. Les assembler en planche, les regarder ensemble, puis compter ce qui revient. Un tic compte à partir de trois dessins sur dix.

Mettre à jour `reflexes.md` : ajouter les nouveaux tics avec leur nombre, enlever ceux qui ont disparu. Écrire ce qu'il faut éviter, sans imposer un remplaçant, qui deviendrait le prochain tic. Si un tic se détecte dans le code, l'ajouter à `check_svg.py`.

**Limite de la mesure actuelle** : elle a été faite dans une conversation où l'on parlait déjà de slop, par un modèle qui savait ce qu'il cherchait. Les nombres donnent un ordre de grandeur.

## Sources

Règles reformulées à partir de trois projets sous licence MIT : `mshumer/unslop` (la méthode de mesure), `cathrynlavery/diagram-design` (budget et liens des schémas), `Leonxlnx/taste-skill` (construction des objets et des scènes).

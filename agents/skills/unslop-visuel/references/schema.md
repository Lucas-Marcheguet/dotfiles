# Schémas, architectures, flux, graphiques

## Faut-il un schéma ?

Si un paragraphe ou un tableau dit la même chose, ne pas dessiner. Sinon, choisir ce que la position signifie avant tout placement : temps, dépendance, hiérarchie, frontière de confiance, quantité ou distance. Un seul axe de lecture par schéma.

Partir de ce qui se passe, pas de la liste des composants :

| Ce qu'il faut montrer | Forme |
|---|---|
| Qui a le droit de passer, et où ça bloque | Frontières traversées par un chemin, avec le refus visible |
| Une file qui sature | Largeurs proportionnelles au débit |
| Des échanges dans le temps | Séquence, le temps vers le bas |
| Un objet qui change d'état | Machine à états, le chemin normal en ligne droite |
| Avant et après | Même disposition deux fois, seules les différences marquées |
| Qui dépend de quoi | Couches, avec les dépendances toujours dans le même sens |

## Enlever

- Neuf éléments et douze liens au plus. Au-delà, une vue d'ensemble et un détail.
- Deux éléments toujours ensemble n'en font qu'un.
- Un lien évident par la disposition disparaît.
- Un nom posé sur une ligne ou dans une zone remplace souvent une boîte.
- La couleur d'accent va sur un ou deux éléments : le point difficile, risqué ou discuté.
- Différencier par la taille, le remplissage ou la forme avant la couleur.

## Liens

- Angles droits, ou ligne droite si les deux bouts sont alignés. Pas de diagonale.
- Chaque lien arrive à son propre point, à 12 px au moins de son voisin.
- Aucun lien ne passe derrière un élément qu'il ne concerne pas. Un croisement se résout en déplaçant les éléments.
- Le texte d'un lien se place à côté du trait, avec 6 à 10 px d'air. Il dit ce que le lien ne dit pas seul : un protocole, une condition, un volume.
- Pointillé réservé à un sens précis (asynchrone, facultatif), écrit quelque part.

## Graphiques

- Écrire la phrase « en une seconde on doit voir… » et choisir la forme qui la montre.
- Nommer chaque série au bout de sa courbe, sans légende séparée.
- Une série forte, les autres en retrait. Annoter le point qui porte la conclusion.
- Les barres partent de zéro. Unités et origine toujours visibles.

## Si `diagram-design` est installé

Ses scripts `verify_geometry.py` et `self_check.py` contrôlent mieux les liens et les chevauchements que `check_svg.py` : les lancer aussi. Ne pas garder son style par défaut (papier blanc cassé, Instrument Serif, accent mandarine).

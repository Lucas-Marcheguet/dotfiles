---
name: unslop-visuel
description: "À appliquer dès que Claude dessine pour Lucas : schéma, croquis, SVG, illustration, affiche, interface, planche de monographe ou scène 3D. Évite le rendu générique d'IA et vérifie le résultat avec un script."
---

# Unslop visuel

Un dessin est du slop quand il pourrait illustrer un autre sujet sans qu'on change rien. Chaque choix visible vient du sujet ou de la demande de Lucas.

Sa demande passe avant ces règles, même s'il veut un style déconseillé ici.

## Quel fichier lire

- Toujours : `references/reflexes.md`, les tics mesurés de Claude.
- Schéma, architecture, flux, graphique : `references/schema.md`.
- Illustration, coupe technique, planche de monographe, affiche, 3D : `references/illustration.md`.
- Page web ou interface : le skill `design-taste-frontend` s'il est disponible, plus les tics.
- Refaire la mesure des tics : `references/mesure.md`.

## 1. Décider avant de dessiner

Répondre pour soi, sans l'exposer à Lucas sauf s'il le demande :

1. **L'idée.** Une phrase qui affirme quelque chose. « Un tokamak en coupe » est un sujet ; « 23 000 tonnes pour tenir presque rien » est une idée.
2. **La source du style.** Un document ou un objet réel du monde du sujet : plan de coupe, carte marine, notice de montage, planche de botanique, ticket de caisse. Le trait, les couleurs et la typo en découlent.
3. **L'élément dominant.** Un seul, nettement plus grand, plus contrasté ou plus isolé.
4. **Le sens de la couleur.** Dire ce que chaque couleur signifie. Celle qui ne signifie rien s'en va.
5. **Le cadrage.** D'où regarde-t-on, et qu'est-ce qui sort du cadre ?

**Test d'échange** : si ces réponses marchent pour un autre sujet, reprendre à la source du style.

Écrire ensuite la première composition qui vient à l'esprit, et ne pas la faire. C'est presque toujours celle de `reflexes.md`.

## 2. Dessiner

- Textes dans la langue de Lucas (français), sauf nom propre ou terme de code.
- Placer les grandes masses d'abord et vérifier le rendu avant d'ajouter le détail.
- Pour un objet réel, partir de ses vraies dimensions et dessiner à l'échelle. Chercher les chiffres au lieu de les deviner. Signaler dans la réponse ce qui est simplifié ou supposé.
- Aucun faux chiffre, faux nom ou faux texte pour faire riche.

## 3. Vérifier

```sh
python3 scripts/check_svg.py dessin.svg
```

Le script lit un `.svg` ou un `.html` contenant du SVG.

- `ERREUR` : texte coupé, textes qui se chevauchent, texte trop petit. Toujours corriger.
- `TIC` : réflexe d'IA détecté. Le justifier par le sujet ou l'enlever. À partir de deux tics non justifiés, refaire la composition au lieu de retoucher.
- `--ok nom-du-tic` accepte un tic voulu.

Un script qui ne trouve rien ne prouve pas que le dessin est bon. Rendre ensuite l'image et la regarder vraiment :

1. En vignette de 200 px, l'élément dominant et l'idée se lisent-ils encore ?
2. En taille réelle, quelque chose est-il coupé, mal accroché, flottant, vide sans raison ?
3. Nommer le point le plus faible et le corriger. Recommencer, trois tours au plus.
4. Enlever tout ce dont l'absence ne se remarquerait pas.

Si aucun rendu n'est possible, le dire à Lucas.

## 4. Livrer

- Le dessin, puis une ou deux phrases. Pas d'éloge du résultat ni de justification de la palette.
- Un seul dessin assumé. S'il demande des variantes, changer l'idée ou la composition, pas seulement les couleurs.
- Quand il rejette un dessin, trouver quel choix a raté et proposer la règle correspondante.

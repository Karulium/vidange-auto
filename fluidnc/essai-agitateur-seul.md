# Agitateur seul au mur : mise en route et emploi, pas à pas

**Testé sur le vrai matériel : non.** Les tests automatiques (GitHub Actions) vérifient seulement que les fichiers
se ressemblent et que les macros ne contiennent que du G-code prévu. Tout ce qui suit est à essayer pour de vrai,
lentement, la première fois. Les chiffres marqués EXEMPLE sont à régler pendant l'essai.

L'agitateur seul est la même tête que dans la machine (manivelle, mors, demi-tour), commandée par la **carte n° 3
seulement**, sans Pi. Les fichiers :

- `fluidnc/agitateur_seul.yaml` : les réglages de la carte (dérivés de `mycelium_lavage.yaml`) ;
- `fluidnc/agitateur_seul/*.nc` : les 8 macros (les boutons du téléphone).

## La sécurité, d'abord

- **Rien ne protège dans ces fichiers.** La protection, c'est le câblage : coup-de-poing → relais de sécurité →
  K1 (48 V, la manivelle) et K2 (24 V, les mors et le demi-tour). Le coup-de-poing doit être **à portée de main**.
- Hors machine, la manivelle et son contrepoids tournent **à découvert**. Jamais les mains près de la tête quand
  elle tourne, ni pendant le demi-tour. Se tenir à l'écart avant d'appuyer sur un bouton de mouvement.
- Les macros ne vérifient rien (pas de Pi, pas de capteur lu). C'est **vous** qui vérifiez, avec la liste de
  l'ordre d'emploi plus bas. Les deux règles qui protègent le matériel et le bocal :
  1. **Ne jamais appuyer sur « Ouvrir » ni « Serrer » quand le bocal est tête en bas** : il tomberait ;
  2. **Demi-tour seulement avec la manivelle en haut et le bocal serré.**

## Choix du Wi-Fi : point d'accès (recommandé)

La carte crée son propre réseau Wi-Fi ; le téléphone s'y connecte, comme à une box. Avantages : ne dépend pas
du réseau de l'atelier, marche partout, rien à configurer sur la box. Inconvénient : tant que le téléphone est
sur le réseau de la carte, il n'a plus Internet (on se reconnecte à son Wi-Fi habituel après). Autre option, le
réseau de l'atelier (la carte s'y connecte, le téléphone reste sur Internet) : plus pratique si le signal est bon,
mais la carte peut perdre le réseau et il faut chercher son adresse. On part sur le point d'accès ; on pourra
changer sans rien refaire d'autre (voir le point 3).

L'armoire est métallique : le Wi-Fi passe mal à travers. Si le téléphone ne trouve pas la carte, porte entrouverte
ou antenne déportée.

## Mise en route (une seule fois)

1. **Câbler** la carte n° 3, la HBS86H, le TMC2209 et le pont en H comme le plan de l'Implantation, et vérifier
   que **le coup-de-poing coupe bien K1 et K2**. Les broches de `agitateur_seul.yaml` sont des EXEMPLES : les
   comparer au plan de câblage, corriger (et corriger pareil dans `mycelium_lavage.yaml`), puis régler les pas
   par mm, le courant des mors (`run_amps`) et la sensibilité (`stallguard`). **Tant que le mot EXEMPLE reste dans
   le fichier, le Pi refuse de l'envoyer** : ici, on le met sur la carte à la main, donc on l'enlève sur la
   copie qu'on envoie, jamais avant d'avoir vérifié chaque broche.
2. **Mettre le fichier sur la carte.** FluidNC doit déjà être installé sur la carte (c'est le même programme que
   pour les autres cartes). Brancher la carte au PC par USB et envoyer `agitateur_seul.yaml` sous le nom
   `config.yaml` (l'outil d'installation de FluidNC, ou la WebUI quand le Wi-Fi marche déjà).
3. **Régler le Wi-Fi** (une fois ; ça reste dans la mémoire de la carte, **jamais dans le dépôt**). Dans le
   terminal de la WebUI ou un terminal série (115200), taper une ligne à la fois, en mettant **vos** nom et mot de
   passe à la place des `<...>` (mot de passe d'au moins 8 caractères ; le noter sur papier, pas dans un fichier du
   dépôt) :

   ```
   $Radio/Mode=AP
   $AP/SSID=<NOM_DU_RESEAU_A_CHOISIR>
   $AP/Password=<MOT_DE_PASSE_A_CHOISIR>
   $Hostname=agitateur
   ```

   Puis redémarrer la carte. (Les noms exacts de ces réglages dépendent de la version de FluidNC : en cas de
   « commande inconnue », taper `$S` pour les lister.) Pour passer plus tard sur le réseau de l'atelier :
   `$Radio/Mode=STA`, `$Sta/SSID=<...>`, `$Sta/Password=<...>`.
4. **Se connecter au téléphone** : réglages Wi-Fi, choisir le réseau de la carte, saisir le mot de passe, puis
   ouvrir le navigateur sur `http://192.168.0.1` (adresse habituelle d'une carte en point d'accès ; ou
   `http://agitateur.local`). La WebUI de FluidNC s'affiche.
5. **Mettre les 8 macros sur la carte** : dans la WebUI, onglet des fichiers de la carte, envoyer les 8 fichiers de
   `fluidnc/agitateur_seul/` (sans les renommer).
6. **Créer les boutons** : dans la WebUI, réglages des macros (boutons de macro), un bouton par fichier, avec ces
   noms (un seul mot ou deux, gros et lisibles) :

   | Bouton | Fichier | Ce qu'il fait |
   |---|---|---|
   | Serrer le bocal | `serrer.nc` | ouvre les mors puis les ferme jusqu'au bocal |
   | Ouvrir | `ouvrir.nc` | ouvre les mors en grand |
   | Casser fort | `casser_fort.nc` | 17 tours à 200 tr/min (5 s) |
   | Doux | `doux.nc` | 60 tours à 120 tr/min (30 s, EXEMPLE) |
   | Arrêt en haut | `arret_haut.nc` | ramène la manivelle en haut |
   | Marquer le haut | `marquer_haut.nc` | dit « la manivelle est en haut » |
   | Retourner | `retourner.nc` | demi-tour, bocal tête en bas |
   | Redresser | `redresser.nc` | demi-tour, bocal debout |

   Si la version de la WebUI n'a pas ce réglage, on lance une macro en tapant dans le terminal
   `$LocalFS/Run=/serrer.nc` (et pareil pour les autres) : le résultat est le même.

## Premiers essais, à vide (pas de bocal)

Avec **le coup-de-poing à portée de main** et personne près de la tête :

1. K1 et K2 armés (réarmer le coup-de-poing). La WebUI affiche « Idle ».
2. **Ouvrir** : les mors vont sur leur fin de course, ouverts. Regarder le sens : s'ils se ferment, inverser le sens
   du moteur (`direction_pin`, ajouter ou enlever `:low`).
3. **Serrer le bocal** sans bocal : les mors se ferment jusqu'au bout (course courte, sans choc car le courant est
   faible). La position Y affichée doit être **autour de 80 mm** (course complète). Un bocal de Ø 95 donnera
   **autour de 95 mm**. Si le palpage ne s'arrête pas sur un vrai bocal : régler `stallguard` (essais par pas de 5).
4. **Marquer le haut**, d'abord : voir la section suivante. Puis **Doux** et **Casser fort** à vide, l'un après
   l'autre. **Arrêt en haut** après chacun.
5. Demi-tour à vide : **Retourner**, regarder le capteur d'inclinaison et le verrou dans la ligne d'état de la
   WebUI (chiffres `0` et `1` dans `Pn:`), puis **Redresser**. Le moteur tourne un temps fixe de 2,3 s (EXEMPLE) :
   ajuster `G4 P1.8` dans les fichiers `retourner.nc` / `redresser.nc` si le verrou n'est pas retombé dans son trou
   (ou s'il force).

## La manivelle « en haut » : comment ça marche, et la limite

Le Pi trouve le haut tout seul (tour lent, milieu de la zone sans métal du capteur). **FluidNC ne sait pas le
faire**, et ici il n'y a pas de Pi. La méthode la plus simple :

- **À la mise sous tension** (et après tout arrêt d'urgence, car la carte oublie sa position), on **met la
  manivelle en haut à la main**, puis on appuie sur **Marquer le haut**. Comment : couper K1 avec le coup-de-poing
  (le moteur devient libre), tourner la manivelle à la main (attention : le contrepoids la fait tomber ; la tenir)
  jusqu'au haut, vérifier avec la ligne d'état de la WebUI que le capteur « origine manivelle » (lettre `A` de
  `Pn:`) change d'état à ± 95° de part et d'autre (milieu = en haut ; le même repérage que celui du Pi), réarmer
  le coup-de-poing, **Marquer le haut**.
- **Casser fort** et **Doux** font un nombre ENTIER de tours : la manivelle revient exactement où elle était. Si
  on est parti du haut, on finit en haut. Le bouton **Arrêt en haut** ne sert donc que si on a interrompu un
  mouvement en cours.
- **Pour interrompre** : bouton « Pause » de la WebUI (attendre l'arrêt complet), puis « Stop », puis **Arrêt en
  haut**. Il défait les tours faits depuis le dernier marquage, à 20 tr/min (vitesse de placement du Pi).

**Limites, dites clairement :**

1. « En haut » est trouvé **à la main, à quelques degrés près**, pas à 1° comme avec le Pi. Suffisant ici : on ne
   fait le demi-tour que pour le test, et le haut sert à dégager la structure.
2. **Arrêt en haut** après une interruption de « Doux » en plein milieu peut durer jusqu'à 3 minutes (60 tours à
   20 tr/min). On peut raccourcir « Doux » (plus petit nombre de tours dans `doux.nc`).
3. Si la carte redémarre, ou après un coup-de-poing, la position est perdue : on refait « Marquer le haut »
   à la main. Un arrêt brutal (« Stop » sans « Pause » avant) peut aussi fausser la position : même remède.
4. Pas de pesée : « Doux » dure une durée choisie (EXEMPLE), pas jusqu'à une dose comme sur la machine.

## Ordre d'emploi (un bocal de grains à casser)

Avant tout : le coup-de-poing réarmé, personne près de la tête, **manivelle en haut et marquée** (voir plus haut).

1. **Poser le bocal debout** entre les mors ouverts (bouton **Ouvrir** d'abord si besoin).
2. **Serrer le bocal.** Regarder Y : **autour de 95 mm** (Ø du bocal). Si c'est 80 mm, les mors ont fermé sur
   rien : le bocal est mal posé ou le palpage n'a pas vu le bocal. Ouvrir et recommencer.
3. **Casser fort** : 5 secondes, pour casser le bloc de grains.
4. **Doux** : pour séparer les grains. Répéter si besoin.
5. **Arrêt en haut** (si on a interrompu, sinon la manivelle y est déjà).
6. Option : **Retourner** (bocal tête en bas, pour faire tomber les grains au fond du couvercle), le temps voulu,
   puis **Redresser**. Seulement manivelle en haut, jamais avec les mains près du plateau.
7. **Vérifier que le bocal est DEBOUT** (capteur d'inclinaison, ou à l'œil), puis **Ouvrir**, reprendre le bocal.

## À noter après l'essai

Les chiffres corrigés (courant, StallGuard, pas par mm, durée du demi-tour) sont à reporter dans
`mycelium_lavage.yaml` : ce sont les mêmes pièces, elles resserviront dans la machine.

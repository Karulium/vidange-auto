; RETOURNER LE BOCAL (tete en bas). Sequence du Pi (porte_bocal.py, _demi_tour) sans le contact
; "verrou engage" ni le capteur d'inclinaison : le moteur tourne un temps fixe (EXEMPLE).
; Sorties de la carte 3 : P0 = vers tete en bas, P1 = vers debout (jamais ensemble), P6 = electroaimant
; du verrou (pi/reglages/fluidnc.yaml, carte mycelium_lavage, sorties).
; Doigt du verrou retire pendant 0.5 s : machine.yaml, porte_bocal, demi_tour, relache_s.
; Duree totale 2.3 s (EXEMPLE, "environ 2,3 s" dans machine.yaml, porte_bocal, demi_tour) = 0.5 + 1.8.
; Seulement manivelle en HAUT et bocal SERRE (voir la procedure : aucun controle ici).
M65 P1
M64 P6
M64 P0
G4 P0.5
M65 P6
G4 P1.8
M65 P0

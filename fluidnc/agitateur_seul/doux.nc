; DOUX. Regime de l'agitation : 120 tr/min. Duree CHOISIE ICI (EXEMPLE) : 30 s = 60 tours entiers.
; Le Pi, lui, arrete a la dose pesee (machine.yaml, mycelium, dose, temps_max_s 90) : sans balance,
; on choisit une duree et on relance le bouton si besoin.
; Sources : machine.yaml, mycelium, vitesses, agitation_tr_min (120) ; F = 120 x 360 = 43200 ;
; 60 tours x 360 = 21600 degres. Fin : le meme angle qu'au depart devient 0 (G92).
G21
G91
G1 A21600 F43200
G90
G92 A0

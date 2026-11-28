; CASSER FORT. Regime de la casse du bloc : 200 tr/min pendant 5 s = 17 tours entiers.
; Sources : machine.yaml, mycelium, vitesses, casse_tr_min (200) et dose, casse_du_bloc_s (5).
; Tours = arrondi au-dessus de 200 x 5 / 60 = 17 ; 17 x 360 = 6120 degres ; F = 200 x 360 = 72000.
; Tours entiers : la manivelle revient au meme angle. Fin : cet angle devient 0 (G92).
G21
G91
G1 A6120 F72000
G90
G92 A0

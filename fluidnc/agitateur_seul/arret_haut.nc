; ARRET MANIVELLE EN HAUT. Ramene la manivelle a 0 (= le haut marque avec "marquer_haut")
; a la vitesse de placement du Pi : machine.yaml, mycelium, vitesses, placement_tr_min (20) ;
; F = 20 x 360 = 7200. Elle DEFAIT les tours faits depuis le dernier marquage (elle ne prend pas le
; plus court chemin : voir la limite dans la procedure, jusqu'a 3 minutes apres une interruption de "Doux").
G21
G90
G1 A0 F7200

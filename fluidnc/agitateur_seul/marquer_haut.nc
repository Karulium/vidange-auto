; MARQUER LE HAUT. A faire APRES avoir mis la manivelle en haut A LA MAIN (voir la procedure) :
; dit a FluidNC que l'angle actuel est 0. Rien ne bouge. A refaire a chaque mise sous tension et
; apres un arret d'urgence (FluidNC ne garde pas la position quand la carte redemarre).
G21
G90
G92 A0

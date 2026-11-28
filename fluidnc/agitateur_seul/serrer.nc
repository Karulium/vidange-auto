; SERRER LE BOCAL. Mors ouverts (prise d'origine Y), puis palpage jusqu'a l'arret par StallGuard.
; Meme sequence que le Pi (pi/vidange/porte_bocal/porte_bocal.py, serrer_bocal).
; 23 = course des mors en mm : machine.yaml, mors, course [0.08, 0.103] -> (0.103 - 0.08) x 1000.
; F1200 = 2 x palpage_m_s (0.01) x 60 x 1000 : machine.yaml, porte_bocal, palpage_m_s.
; Jamais bocal tete en bas : il tomberait (aucun controle ici, voir la procedure).
G21
$HY
G91
G38.3 Y-23 F1200
G90

"""Règles de sortie du rapport, rejouées avec un intervalle de surveillance. Résultat net en unités de mise.
Règles : stop à x0,6 ; vendre 50 % à x2 ; le reste au stop ou à 24 h. Frais aller-retour 3 %. Le stop est vu
seulement aux instants de contrôle : la sortie se fait au prix OBSERVÉ (gap inclus), pas au niveau du stop."""
FRAIS = 0.03

def net(traj, controle_pas: int, stop=0.6, tp=2.0, part_tp=0.5):
    reste, cash = 1.0, 0.0
    for t in range(controle_pas - 1, len(traj), controle_pas):
        p = traj[t]
        if reste == 1.0 and p >= tp:
            cash += part_tp * p; reste -= part_tp
        if p <= stop:
            cash += reste * p; reste = 0.0; break
    if reste > 0: cash += reste * traj[-1]
    return cash - 1.0 - FRAIS

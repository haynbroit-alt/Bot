import random, statistics, unittest
from lab.marche import trajectoire, jeton

class L(unittest.TestCase):
    def test_marche_sans_avantage_est_martingale(self):
        r = random.Random(5)
        fin = [trajectoire(r, 0.12)[-1] for _ in range(1500)]
        m = statistics.fmean(fin); se = statistics.stdev(fin) / len(fin) ** .5
        self.assertLess(abs(m - 1), 3 * se + 0.01, (m, se))     # E[prix final] = 1, aux erreurs d'échantillonnage près
if __name__ == "__main__": unittest.main()

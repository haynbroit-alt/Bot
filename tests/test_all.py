import subprocess, sys, unittest, hashlib
from temoin.core import tirage, juge
from temoin.expectancy import resume

class T(unittest.TestCase):
    def test_autotest_core(self):
        r = subprocess.run([sys.executable, "temoin/core.py", "--autotest"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-500:])
    def test_tirage_deterministe(self):
        m = [hashlib.sha256(str(i).encode()).hexdigest()[:44] for i in range(20)]
        self.assertEqual(tirage("ab", 1, m), tirage("AB", 1.0, m[::-1]))
    def test_espérance_gagnante_seulement_si_ic_positif(self):
        self.assertFalse(resume([0.97] + [-0.23] * 9)["gagne"])      # 1 x2 sur 10 : pas démontré
        self.assertTrue(resume([0.5, 0.6, 0.55, 0.52] * 10)["gagne"])
    def test_juge_refuse_donnee_invalide(self):
        with self.assertRaises(ValueError): juge([("j", float("nan"), 0.0)])
if __name__ == "__main__": unittest.main()

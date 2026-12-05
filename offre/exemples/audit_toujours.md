# Audit indépendant

**Verdict : FRAGILE**

> **Exemple pédagogique** : série tirée de 121 actifs crypto Binance (survivants d'aujourd'hui, donc rendements gonflés : l'indice acheté-conservé affiche +58 %/an, ce qui n'est pas réaliste), 2017-2026, frais 0,25 % par rotation. Nombre d'essais déclaré arbitraire.

- Périodes : 3347
- Rendement annualisé (net déclaré) : +58.4 % ; Sharpe annualisé : 0.68
- Borne basse IC 95 % (blocs de 10) du rendement annualisé : +7.6 %
- Sharpe déflaté (probabilité que le vrai Sharpe > celui du meilleur de 4 essais au hasard) : 0.84
- Sans les 5 meilleures périodes : +45.9 %
- Par tiers chronologiques : +74.6 %, +100.9 %, -0.5 % ; pire chute : -87.2 %
- p (signes aléatoires) : 0.0197

## Points d'échec
- Sharpe déflaté 0.84 < 0,95 (avec 4 essais déclarés)
- un tiers chronologique a une espérance ≤ 0

*Limites : cet audit juge la série fournie ; il ne détecte pas les biais de construction (survivants, regard vers l'avenir, coûts sous-estimés). Aucune garantie de gain futur.*

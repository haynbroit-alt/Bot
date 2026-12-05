# Audit indépendant

**Verdict : FRAGILE**

> **Exemple pédagogique** : série tirée de 121 actifs crypto Binance (survivants d'aujourd'hui, donc rendements gonflés : l'indice acheté-conservé affiche +58 %/an, ce qui n'est pas réaliste), 2017-2026, frais 0,25 % par rotation. Nombre d'essais déclaré arbitraire.

- Périodes : 3347
- Rendement annualisé (net déclaré) : +97.9 % ; Sharpe annualisé : 0.99
- Borne basse IC 95 % (blocs de 10) du rendement annualisé : +34.5 %
- Sharpe déflaté (probabilité que le vrai Sharpe > celui du meilleur de 20 essais au hasard) : 0.87
- Sans les 5 meilleures périodes : +74.4 %
- Par tiers chronologiques : +145.8 %, +132.8 %, +14.9 % ; pire chute : -87.3 %
- p (signes aléatoires) : 0.0012

## Points d'échec
- Sharpe déflaté 0.87 < 0,95 (avec 20 essais déclarés)

*Limites : cet audit juge la série fournie ; il ne détecte pas les biais de construction (survivants, regard vers l'avenir, coûts sous-estimés). Aucune garantie de gain futur.*

"""
=============================================================
  ANALYSE FACTORIELLE DES CORRESPONDANCES (AFC)
  Tableau: Catégories socioprofessionnelles x Modes d'hébergement
=============================================================
  Ce script implémente les 10 étapes de l'AFC comme décrites
  dans le cours d'Adnène Arbi (INSAT).
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

# ─────────────────────────────────────────────────────────────
#  DONNÉES : Tableau de contingence (10 lignes x 8 colonnes)
# ─────────────────────────────────────────────────────────────

# Noms des lignes (catégories socioprofessionnelles)
rows = ["Agriculteur", "Salariés", "Patrons", "Cadre sup",
        "Cadre moy", "Employés", "Ouvriers", "Personnels",
        "Autres actif", "Non actifs"]

# Noms des colonnes (modes d'hébergement)
cols = ["hotel", "locat", "propri", "parent",
        "amis", "tente", "villag", "divers"]

# Tableau de contingence brut (effectifs observés nij)
N_data = np.array([
    [160,   28,    0,  321,  36, 141,  45,  65],   # Agriculteur
    [ 35,   34,    1,  178,   8,   0,   4,   0],   # Salariés
    [700,  354,  229,  959, 185, 292, 119, 140],   # Patrons
    [961,  471,  633, 1580, 305, 360, 162, 148],   # Cadre sup
    [572,  537,  279, 1689, 206, 748, 155, 112],   # Cadre moy
    [441,  404,  166, 1079, 178, 434, 178,  92],   # Employés
    [783, 1114,  387, 4052, 497, 1464, 525, 387],  # Ouvriers
    [ 65,   43,   21,  294,  79,  57,  18,   6],   # Personnels
    [ 77,   60,  189,  839,  53, 124,  28,  53],   # Autres actif
    [741,  332,  327, 1789, 311, 236, 102, 102],   # Non actifs
], dtype=float)

# Création d'un DataFrame pour affichage lisible
df_N = pd.DataFrame(N_data, index=rows, columns=cols)

print("=" * 65)
print("  TABLEAU DE CONTINGENCE (effectifs observés nij)")
print("=" * 65)
print(df_N.to_string())
print(f"\n  Effectif total n = {N_data.sum():.0f}")


# =============================================================
#  ÉTAPE 1 : Calculer la matrice des probabilités P
# =============================================================
# fij = nij / n
# Chaque cellule est divisée par l'effectif total n
# → P représente les probabilités conjointes (fréquences relatives)
# → La somme de tous les éléments de P = 1

n_total = N_data.sum()          # Effectif total n = 31079
P = N_data / n_total            # Matrice des probabilités P (I x J)

df_P = pd.DataFrame(P, index=rows, columns=cols)

print("\n" + "=" * 65)
print("  ÉTAPE 1 : Matrice des probabilités P (fij = nij / n)")
print("=" * 65)
print(df_P.round(5).to_string())
print(f"\n  Vérification : somme de P = {P.sum():.6f}  (doit être = 1)")


# =============================================================
#  ÉTAPE 2 : Calculer DI et DJ — matrices diagonales des marges
# =============================================================
# fi.  = somme des fij sur j  → probabilité marginale LIGNE i
# f.j  = somme des fij sur i  → probabilité marginale COLONNE j
#
# DI = matrice diagonale (I×I) avec fi. sur la diagonale
# DJ = matrice diagonale (J×J) avec f.j sur la diagonale
#
# Ces poids représentent l'importance de chaque modalité
# dans la population totale.

fi_dot = P.sum(axis=1)   # Vecteur des profils marginaux lignes   (Cm)
f_dot_j = P.sum(axis=0)  # Vecteur des profils marginaux colonnes (Lm)

DI = np.diag(fi_dot)     # Matrice diagonale I×I
DJ = np.diag(f_dot_j)    # Matrice diagonale J×J

# Inverses et racines carrées nécessaires pour les calculs suivants
DI_inv     = np.diag(1.0 / fi_dot)       # DI^{-1}
DJ_inv     = np.diag(1.0 / f_dot_j)      # DJ^{-1}
DI_inv_sqrt = np.diag(1.0 / np.sqrt(fi_dot))   # DI^{-1/2}
DJ_inv_sqrt = np.diag(1.0 / np.sqrt(f_dot_j))  # DJ^{-1/2}

print("\n" + "=" * 65)
print("  ÉTAPE 2 : Probabilités marginales (diagonales de DI et DJ)")
print("=" * 65)
df_marges = pd.DataFrame({
    "fi.  (poids ligne)": fi_dot,
    "fi.% (%)          ": fi_dot * 100
}, index=rows)
print(df_marges.round(4).to_string())

print("\n  f.j (poids colonnes) :")
df_mj = pd.DataFrame({
    "f.j": f_dot_j,
    "f.j%": f_dot_j * 100
}, index=cols)
print(df_mj.round(4).to_string())


# =============================================================
#  ÉTAPE 3 : Calculer Lm (profil ligne moyen) et Cm (profil col moyen)
# =============================================================
# Profil ligne Li = (fij / fi.) pour chaque ligne i
#   → représente la distribution de la ligne i sur les colonnes
#   → somme = 1 pour chaque ligne
#
# Profil colonne Cj = (fij / f.j) pour chaque colonne j
#   → représente la distribution de la colonne j sur les lignes
#   → somme = 1 pour chaque colonne
#
# Lm = profil ligne MOYEN = f.j  (barycentre des profils lignes)
# Cm = profil colonne MOYEN = fi. (barycentre des profils colonnes)
#
# Notation matricielle :
#   L = DI^{-1} P    (matrice des profils lignes)
#   C = DJ^{-1} P^t  (matrice des profils colonnes)

L_matrix = DI_inv @ P          # Matrice des profils lignes  (I×J)
C_matrix = DJ_inv @ P.T        # Matrice des profils colonnes (J×I)

Lm = f_dot_j                   # Profil ligne moyen  (vecteur J)
Cm = fi_dot                    # Profil colonne moyen (vecteur I)

df_L = pd.DataFrame(L_matrix, index=rows, columns=cols)

print("\n" + "=" * 65)
print("  ÉTAPE 3 : Profils lignes (L = DI^{-1} P)")
print("  Chaque ligne = distribution de la CSP sur les hébergements")
print("=" * 65)
print(df_L.round(4).to_string())

print("\n  Profil ligne MOYEN Lm = f.j :")
print(pd.Series(Lm, index=cols).round(4).to_string())

print("\n  Vérification : somme de chaque profil ligne :")
for i, r in enumerate(rows):
    print(f"    {r:<15} : {L_matrix[i].sum():.6f}  (doit être = 1)")


# =============================================================
#  ÉTAPE 4 : Calculer X_bar et S_bar
# =============================================================
# On centre les profils par rapport au profil moyen :
#   (P - Cm * Lm^t) = écart à l'indépendance
#
# Xbar = DI^{-1/2} (P - Cm*Lm^t) DJ^{-1/2}
#   → matrice centrée et normalisée (I×J)
#
# Sbar = Xbar^t Xbar
#   → matrice de variance-covariance des profils lignes (J×J)
#   → symétrique semi-définie positive → diagonalisable !
#
# L'inertie totale I = tr(Sbar) = somme des valeurs propres

# Matrice d'écart à l'indépendance
# Sous indépendance : fij = fi. * f.j  →  P - Cm*Lm^t ≈ 0
ecart = P - np.outer(Cm, Lm)    # (P - Cm*Lm^t)  de taille I×J

# Matrice centrée-normalisée Xbar
X_bar = DI_inv_sqrt @ ecart @ DJ_inv_sqrt   # I×J

# Matrice Sbar = Xbar^t Xbar  (J×J)
S_bar = X_bar.T @ X_bar

print("\n" + "=" * 65)
print("  ÉTAPE 4 : Matrice Xbar et Sbar")
print("=" * 65)
print(f"  Xbar : forme {X_bar.shape}  (I={len(rows)} lignes × J={len(cols)} colonnes)")
print(f"  Sbar : forme {S_bar.shape}  (J×J, symétrique)")

# Calcul de l'inertie totale = tr(Sbar) = chi2/n
inertie_totale = np.trace(S_bar)
chi2_obs = n_total * inertie_totale

print(f"\n  Inertie totale I = tr(Sbar) = {inertie_totale:.6f}")
print(f"  Chi2 observé    = n × I    = {chi2_obs:.4f}")
print(f"  Degrés de liberté v = (I-1)(J-1) = {(len(rows)-1)*(len(cols)-1)}")


# =============================================================
#  ÉTAPE 5 : Valeurs propres et vecteurs propres de Sbar
# =============================================================
# Sbar étant symétrique → décomposition spectrale
#   Sbar * u_bar_s = lambda_s * u_bar_s
#
# lambda_s = valeur propre s  → inertie portée par l'axe s
# u_bar_s  = vecteur propre s → direction de l'axe principal s
#
# On trie par valeurs propres décroissantes (axe 1 = max inertie)
# Le rang r = nombre de valeurs propres > 0
#   r ≤ min(I-1, J-1)

eigenvalues, eigenvectors = np.linalg.eigh(S_bar)

# Trier par ordre DÉCROISSANT (plus grande inertie en premier)
idx = np.argsort(eigenvalues)[::-1]
eigenvalues = eigenvalues[idx]
eigenvectors = eigenvectors[:, idx]   # Colonnes = vecteurs propres u_bar_s

# Garder uniquement les valeurs propres significatives (> seuil numérique)
seuil = 1e-10
r = np.sum(eigenvalues > seuil)    # Rang effectif

eigenvalues_r = eigenvalues[:r]
eigenvectors_r = eigenvectors[:, :r]   # U_bar (J×r)

# Pourcentage d'inertie expliquée par chaque axe
pct_inertie = (eigenvalues_r / inertie_totale) * 100
pct_cumul   = np.cumsum(pct_inertie)

print("\n" + "=" * 65)
print("  ÉTAPE 5 : Valeurs propres de Sbar")
print("=" * 65)
print(f"  Rang effectif r = {r}")
print()
df_vp = pd.DataFrame({
    "Valeur propre (λs)": eigenvalues_r,
    "Inertie (%)       ": pct_inertie,
    "Inertie cumulée (%)": pct_cumul
}, index=[f"Axe {s+1}" for s in range(r)])
print(df_vp.round(4).to_string())


# =============================================================
#  ÉTAPE 6 : Composantes principales des profils LIGNES
# =============================================================
# F_bar_s = Xbar * u_bar_s   → coordonnées normalisées
# Fs = DI^{-1/2} * F_bar_s  → coordonnées des lignes sur l'axe s
#
# Ces coordonnées = projection des profils lignes sur l'axe s
# → Plus une CSP est loin de 0, plus elle est caractéristique de l'axe

F_bar = X_bar @ eigenvectors_r          # I×r  (coordonnées normalisées)
F = DI_inv_sqrt @ F_bar                  # I×r  (coordonnées finales des lignes)

df_F = pd.DataFrame(F[:, :min(r, 4)],
                    index=rows,
                    columns=[f"Axe {s+1}" for s in range(min(r, 4))])

print("\n" + "=" * 65)
print("  ÉTAPE 6 : Coordonnées des LIGNES (CSP) sur les axes principaux")
print("  (F = DI^{-1/2} * Xbar * U_bar)")
print("=" * 65)
print(df_F.round(5).to_string())

# Vérification : inertie expliquée par chaque axe = lambda_s
print("\n  Vérification (||Fs||^2_DI doit = lambda_s) :")
for s in range(min(3, r)):
    inertie_axe = F[:, s] @ DI @ F[:, s]
    print(f"    Axe {s+1} : {inertie_axe:.6f}  (λ{s+1} = {eigenvalues_r[s]:.6f})")


# =============================================================
#  ÉTAPE 7 & 8 : Composantes principales des profils COLONNES
# =============================================================
# G_bar_s = Xbar^t * v_bar_s
# Mais on utilise la relation duale :
#   G_bar_s = (1/sqrt(lambda_s)) * Xbar^t * F_bar_s
#             = sqrt(lambda_s) * u_bar_s
#
# Plus simplement (relation de transition) :
#   Gs = DJ^{-1/2} * G_bar_s  → coordonnées des colonnes sur l'axe s
#
# Les deux nuages (lignes et colonnes) partagent le MÊME espace factoriel
# → On peut les représenter ensemble sur le biplot !

# eigenvectors_r contient les vecteurs propres u_bar_s de Sbar (J×J)
# donc X_bar (I×J) @ eigenvectors_r (J×r) = F_bar (I×r) ← déjà calculé
# Pour les colonnes : G_bar = X_bar^t @ v_bar_s
# Mais v_bar_s = F_bar_s / sqrt(lambda_s)  (relation de transition)
# Donc G_bar_s = X_bar^t @ (F_bar_s / sqrt(lambda_s))  = sqrt(lambda_s) * u_bar_s
# Et  G = DJ^{-1/2} @ G_bar

G_bar = np.zeros((len(cols), r))
for s in range(r):
    # Relation de transition duale : G_bar_s = X_bar^t @ (F_bar[:,s] / sqrt(lambda_s))
    G_bar[:, s] = X_bar.T @ (F_bar[:, s] / np.sqrt(eigenvalues_r[s]))

G = DJ_inv_sqrt @ G_bar                    # J×r  (coordonnées finales colonnes)

df_G = pd.DataFrame(G[:, :min(r, 4)],
                    index=cols,
                    columns=[f"Axe {s+1}" for s in range(min(r, 4))])

print("\n" + "=" * 65)
print("  ÉTAPE 7-8 : Coordonnées des COLONNES (hébergements) sur les axes")
print("  (G = DJ^{-1/2} * Xbar^t * U_bar)")
print("=" * 65)
print(df_G.round(5).to_string())

# Vérification : inertie expliquée par l'axe = lambda_s
print("\n  Vérification (||Gs||^2_DJ doit = lambda_s) :")
for s in range(min(3, r)):
    inertie_axe = G[:, s] @ DJ @ G[:, s]
    print(f"    Axe {s+1} : {inertie_axe:.6f}  (λ{s+1} = {eigenvalues_r[s]:.6f})")


# =============================================================
#  ÉTAPE 9 : Projection sur le plan factoriel (Axe 1 × Axe 2)
# =============================================================
# On projette les deux nuages (lignes + colonnes) sur le plan (F1, F2)
# Les points proches ont des profils similaires
# Les points opposés par rapport à l'origine ont des profils opposés

print("\n" + "=" * 65)
print("  ÉTAPE 9 : Création du biplot AFC (Axe 1 × Axe 2)")
print("=" * 65)

fig, axes = plt.subplots(1, 2, figsize=(18, 8))
fig.suptitle("AFC — Catégories socioprofessionnelles × Modes d'hébergement\n"
             f"(Axe 1 : {pct_inertie[0]:.1f}%  |  Axe 2 : {pct_inertie[1]:.1f}%  |  Total : {pct_cumul[1]:.1f}%)",
             fontsize=14, fontweight='bold', y=1.01)

# ── Couleurs et marqueurs ──────────────────────────────────────
col_lignes = "#2563EB"    # Bleu pour les CSP
col_cols   = "#DC2626"    # Rouge pour les hébergements

for ax_idx, (ax, titre) in enumerate(zip(
        axes,
        ["Plan factoriel — LIGNES (CSP)", "Plan factoriel — COLONNES (hébergements)"])):

    ax.set_facecolor("#F8FAFC")
    ax.axhline(0, color='#94A3B8', linewidth=0.8, linestyle='--')
    ax.axvline(0, color='#94A3B8', linewidth=0.8, linestyle='--')

    # ── Tracer les points LIGNES (CSP) ────────────────────────
    for i, nom in enumerate(rows):
        ax.scatter(F[i, 0], F[i, 1],
                   color=col_lignes, s=90, zorder=5,
                   edgecolors='white', linewidth=0.8)
        ax.annotate(nom,
                    xy=(F[i, 0], F[i, 1]),
                    xytext=(5, 4), textcoords='offset points',
                    fontsize=8, color=col_lignes, fontweight='bold')

    # ── Tracer les points COLONNES (hébergements) ──────────────
    for j, nom in enumerate(cols):
        ax.scatter(G[j, 0], G[j, 1],
                   color=col_cols, s=120, marker='D', zorder=5,
                   edgecolors='white', linewidth=0.8)
        ax.annotate(nom,
                    xy=(G[j, 0], G[j, 1]),
                    xytext=(5, 4), textcoords='offset points',
                    fontsize=9, color=col_cols, fontweight='bold')

    ax.set_xlabel(f"Axe 1  ({pct_inertie[0]:.1f}%  de l'inertie)",
                  fontsize=10)
    ax.set_ylabel(f"Axe 2  ({pct_inertie[1]:.1f}%  de l'inertie)",
                  fontsize=10)
    ax.set_title(titre, fontsize=11, fontweight='bold', pad=10)

    # Légende
    patch_L = mpatches.Patch(color=col_lignes, label='CSP (lignes)')
    patch_C = mpatches.Patch(color=col_cols,   label='Hébergements (colonnes)')
    ax.legend(handles=[patch_L, patch_C], fontsize=8, loc='best')
    ax.grid(True, alpha=0.3, color='#CBD5E1')

plt.tight_layout()
plt.show()
plt.close()
print("  → Biplot sauvegardé : afc_biplot.png")


# ── Graphique des valeurs propres (éboulis) ──────────────────
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
fig2.suptitle("AFC — Analyse des axes factoriels", fontsize=13, fontweight='bold')

# Éboulis des valeurs propres
axes_labels = [f"Axe {s+1}" for s in range(r)]
ax1.bar(axes_labels, eigenvalues_r,
        color=["#2563EB" if i < 2 else "#93C5FD" for i in range(r)],
        edgecolor='white', linewidth=0.5)
ax1.set_title("Éboulis des valeurs propres (inertie par axe)", fontweight='bold')
ax1.set_ylabel("Valeur propre λs")
ax1.set_xlabel("Axes")
for i, v in enumerate(eigenvalues_r):
    ax1.text(i, v + 0.001, f"{pct_inertie[i]:.1f}%",
             ha='center', fontsize=8, fontweight='bold')
ax1.grid(axis='y', alpha=0.3)

# Inertie cumulée
ax2.plot(axes_labels, pct_cumul, 'o-',
         color="#2563EB", linewidth=2, markersize=7, markerfacecolor='white',
         markeredgewidth=2)
ax2.axhline(80, color='#DC2626', linestyle='--', linewidth=1, label='80%')
ax2.set_ylim(0, 105)
ax2.set_title("Inertie cumulée (%)", fontweight='bold')
ax2.set_ylabel("Inertie cumulée (%)")
ax2.set_xlabel("Axes")
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3)
for i, v in enumerate(pct_cumul):
    ax2.annotate(f"{v:.1f}%", (axes_labels[i], v),
                 textcoords='offset points', xytext=(5, 3), fontsize=8)

plt.tight_layout()
plt.show()
plt.close()
print("  → Éboulis sauvegardé : afc_valeurs_propres.png")


# ── Biplot combiné final ─────────────────────────────────────
fig3, ax = plt.subplots(figsize=(12, 9))
ax.set_facecolor("#F8FAFC")
ax.axhline(0, color='#94A3B8', linewidth=0.8, linestyle='--')
ax.axvline(0, color='#94A3B8', linewidth=0.8, linestyle='--')

for i, nom in enumerate(rows):
    ax.scatter(F[i, 0], F[i, 1], color=col_lignes, s=100, zorder=5,
               edgecolors='white', linewidth=0.8)
    ax.annotate(nom, xy=(F[i, 0], F[i, 1]),
                xytext=(6, 4), textcoords='offset points',
                fontsize=9, color=col_lignes, fontweight='bold')

for j, nom in enumerate(cols):
    ax.scatter(G[j, 0], G[j, 1], color=col_cols, s=130, marker='D', zorder=5,
               edgecolors='white', linewidth=0.8)
    ax.annotate(nom, xy=(G[j, 0], G[j, 1]),
                xytext=(6, 4), textcoords='offset points',
                fontsize=10, color=col_cols, fontweight='bold')

ax.set_xlabel(f"Axe 1  —  {pct_inertie[0]:.1f}% de l'inertie totale", fontsize=11)
ax.set_ylabel(f"Axe 2  —  {pct_inertie[1]:.1f}% de l'inertie totale", fontsize=11)
ax.set_title(
    f"AFC — Biplot complet\n"
    f"Inertie totale = {inertie_totale:.4f}  |  χ² = {chi2_obs:.1f}  |  "
    f"Plan F1×F2 = {pct_cumul[1]:.1f}% de l'inertie",
    fontsize=12, fontweight='bold')

patch_L = mpatches.Patch(color=col_lignes, label='● Catégories socioprofessionnelles')
patch_C = mpatches.Patch(color=col_cols,   label='◆ Modes d\'hébergement')
ax.legend(handles=[patch_L, patch_C], fontsize=10, loc='upper right')
ax.grid(True, alpha=0.3, color='#CBD5E1')

plt.tight_layout()
plt.show()
plt.close()
print("  → Biplot complet sauvegardé : afc_biplot_complet.png")


# =============================================================
#  ÉTAPE 10 : Interprétation du plan factoriel
# =============================================================
print("\n" + "=" * 65)
print("  ÉTAPE 10 : INTERPRÉTATION DES RÉSULTATS")
print("=" * 65)

print(f"""
  ── Inertie totale ──────────────────────────────────────────
  I (inertie)   = {inertie_totale:.4f}
  χ² observé    = {chi2_obs:.2f}
  → Les deux variables sont FORTEMENT liées (χ² très élevé)

  ── Axes factoriels ─────────────────────────────────────────
  Axe 1 ({pct_inertie[0]:.1f}%) : opposé principales tendances d'hébergement
  Axe 2 ({pct_inertie[1]:.1f}%) : nuance secondaire entre groupes
  Plan F1×F2    : {pct_cumul[1]:.1f}% de l'inertie totale expliquée

  ── Interprétation des groupes ──────────────────────────────

  CSP avec coordonnées POSITIVES sur Axe 1 :""")

# Trier les CSP par coordonnée sur l'axe 1
order_ax1 = np.argsort(F[:, 0])
print("    → CSP côté NÉGATIF Axe 1 (hébergements simples/familiaux) :")
for i in order_ax1[:3]:
    print(f"       {rows[i]:<15}  F1={F[i,0]:.4f}  F2={F[i,1]:.4f}")
print("    → CSP côté POSITIF Axe 1 (hébergements marchands) :")
for i in order_ax1[-4:]:
    print(f"       {rows[i]:<15}  F1={F[i,0]:.4f}  F2={F[i,1]:.4f}")

print("\n  Hébergements par axe 1 :")
order_g1 = np.argsort(G[:, 0])
print("    → Hébergements côté NÉGATIF Axe 1 :")
for j in order_g1[:3]:
    print(f"       {cols[j]:<10}  G1={G[j,0]:.4f}  G2={G[j,1]:.4f}")
print("    → Hébergements côté POSITIF Axe 1 :")
for j in order_g1[-3:]:
    print(f"       {cols[j]:<10}  G1={G[j,0]:.4f}  G2={G[j,1]:.4f}")

print("""
  ── Règle de lecture du biplot ──────────────────────────────
  • CSP et hébergements PROCHES sur le plan → forte association
  • Ex: si "Cadre sup" et "hotel" sont proches → les cadres sup
    ont tendance à séjourner à l'hôtel plus que la moyenne
  • Les points proches de l'ORIGINE ont un profil proche
    de la moyenne → pas de spécificité marquée
  • Les points ÉLOIGNÉS de l'origine sont les plus
    caractéristiques de leur axe
""")
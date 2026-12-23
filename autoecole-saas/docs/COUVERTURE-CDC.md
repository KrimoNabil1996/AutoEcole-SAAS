# Matrice de couverture du CDC-09 v2.0

Cette matrice décrit l'état du dépôt livré, pas une déclaration de conformité certifiée.

| Exigence | État dans cette livraison | Écart restant |
|---|---|---|
| 09.01 Prospects et dossiers | Partiel | Import, détection doublons configurable, pièces versionnées et délégation représentant à compléter. |
| 09.02 Offres et forfaits | Partiel | Forfaits et compteurs de crédits présents; parcours versionné, achats/avoirs complets et règles datées à compléter. |
| 09.03 Planning | Partiel | CRUD et contrôles applicatifs de chevauchement; exclusions PostgreSQL GiST, options expirables, récurrence, code collectif et report groupé à compléter. |
| 09.04 Présence et livret | Partiel | Émargement connecté et consommation idempotente au niveau de l'état séance; PWA/IndexedDB hors ligne, résolution de conflits et compétences détaillées à compléter. |
| 09.05 Examens | Partiel | Sessions, inscriptions, quota, catégorie et résultats via administration/API; PDF versionnés, règles d'admissibilité configurables et convocations à compléter. |
| 09.06 Véhicules et moniteurs | Partiel | Fiches, immobilisation et entretien; qualifications/plages/absences, alertes et remplacement assisté à compléter. |
| 09.07 Paiements et caisse | Partiel | Paiements, reçus, remboursement borné et session de caisse; allocations, échéanciers, clôture rapprochée et écritures correctives à compléter. |
| 09.08 Portail candidat et alertes | Partiel | Modèle de notifications; portail candidat, préférences, distribution réelle et demande de report à compléter. |
| 09.09 Statistiques et exports | Partiel | KPIs de base; agrégats métier, exports asynchrones et vues par agence/catégorie à compléter. |
| 09.10 Entraînement code (V2) | Non livré | Banque de questions bilingue, examens blancs et suivi pédagogique. |
| 09.11 Parc, multi-agences et campagnes (V2) | Partiel | Entretien parc et agence; partage inter-agences, import et campagnes consenties à compléter. |
| 09.12 Interopérabilité et optimisation (V3) | Non livré | API partenaires, fédération d'identité et optimisation explicable. |
| Abonnements SaaS | Partiel | Plans et factures de base; moteur d'expiration, quotas transactionnels, paiement et renouvellement à compléter. |
| Isolation et sécurité | Partiel | Session/CSRF, filtrage organisation/agence et validations relationnelles de base; RLS, MFA, audit d'accès fichiers, rate-limit, secrets et tests d'isolation complets à ajouter. |
| Résilience et exploitation | Partiel | Docker Compose, volumes et instructions de sauvegarde; restauration testée, observabilité, TLS, CI/CD, retour arrière et charge à réaliser. |
| Interface FR/AR, PWA, WCAG | Partiel | Interface responsive française; arabe RTL, navigation complète au clavier, PWA et audit WCAG à réaliser. |

## Seuil de mise en service

Le CDC exige notamment une recette d'isolation réussie, aucun défaut bloquant et une sauvegarde restaurée en environnement d'essai. Aucun de ces critères n'est certifié par la présente archive : ils doivent être exécutés dans un environnement Docker de recette avant tout usage réel.

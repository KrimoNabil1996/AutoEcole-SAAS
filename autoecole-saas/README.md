# AutoÉcole Pro — socle SaaS Docker

Application de gestion multi-organisation pour auto-écoles algériennes, basée sur le CDC-09 v2.0. Interface Vue 3/Vite, API Django REST Framework, PostgreSQL, Redis, Celery et Nginx.

## Démarrage

1. Copier `.env.example` vers `.env`.
2. Remplacer impérativement `DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `DJANGO_ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS`.
3. Démarrer : `docker compose up --build -d`.
4. Créer le compte d'administration : `docker compose exec backend python manage.py createsuperuser`.
5. Créer une organisation, une agence, les comptes utilisateurs et leurs `UserProfile` depuis `/admin/`.
6. Ouvrir `http://localhost` et se connecter avec un compte utilisateur ayant un profil.

Le démarrage génère les migrations Django manquantes, applique les migrations et collecte les fichiers statiques. Pour une production maîtrisée, générer et versionner les migrations avant le déploiement et ne pas utiliser `makemigrations` automatiquement en production.

## Modules inclus

- Authentification par session Django et protection CSRF.
- Organisations, agences et profils/roles.
- Prospects/candidats, statuts, catégories, forfaits et soldes d'heures.
- Moniteurs, véhicules, immobilisations et suivi d'entretien.
- Planning et séances avec contrôles de chevauchement, émargement et consommation de crédit.
- Sessions et inscriptions aux examens, tentatives et résultats.
- Paiements en DZD, reçus numérotés, remboursements contrôlés, sessions de caisse.
- Justificatifs candidats, notifications et factures d'abonnement.
- Tableau de bord calculé depuis la base et journal d'audit des opérations sensibles.
- Interface responsive en français avec accès aux listes, recherche et création via l'API.

## API

Toutes les routes sont sous `/api/`. Les principales collections : `students`, `packages`, `branches`, `instructors`, `vehicles`, `lessons`, `exam-sessions`, `exam-registrations`, `payments`, `refunds`, `cash-sessions`, `student-documents`, `credit-entries`, `vehicle-maintenance`, `notifications`, `subscription-invoices`. Le tableau de bord est `/api/dashboard/`. Une séance peut être émargée par `POST /api/lessons/{id}/complete/` et une caisse clôturée par `POST /api/cash-sessions/{id}/close/`.

## Comptes et permissions

Les comptes métier doivent être liés à un `UserProfile` avec organisation, agence et rôle. Les requêtes de collections sont filtrées par organisation et, par défaut, agence du profil. Le superutilisateur Django conserve l'accès d'administration technique. Créer les utilisateurs et profils depuis l'administration.

## Sauvegarde

- Base : `docker compose exec db pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" > backup.sql`
- Restauration : `cat backup.sql | docker compose exec -T db psql -U "$POSTGRES_USER" "$POSTGRES_DB"`
- Sauvegarder également le volume `media_data` et tester périodiquement une restauration isolée.

## Limites à traiter avant production

Ce dépôt est un socle fonctionnel enrichi, pas une certification de conformité ni une recette de production. Le build Docker, les tests Django, la restauration, les tests de charge et l'isolation multi-tenant n'ont pas été exécutés dans cet environnement. En particulier, les exclusions PostgreSQL GiST contre les réservations concurrentes, RLS PostgreSQL, MFA, stockage objet privé S3 avec liens signés, file d'outbox fiable, génération PDF/iCalendar, portail candidat autonome, PWA IndexedDB avec résolution des conflits, fournisseur SMS/WhatsApp, paiement CIB/Edahabia, moteur d'abonnement/quotas et reporting asynchrone avancé doivent être implémentés et validés avant mise en service réelle. Les connecteurs tiers ne sont pas activés par défaut.

Les règles de catégories, justificatifs, quotas et critères d'examen doivent être validées par l'exploitant et les sources réglementaires compétentes avant utilisation.

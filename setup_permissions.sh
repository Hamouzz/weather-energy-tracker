#!/bin/bash
# setup_permissions.sh — Prépare les permissions des dossiers partagés
# entre l'hôte et les conteneurs Docker (Airflow tourne avec l'uid 50000,
# groupe 0). À lancer une fois après un git clone.

set -e

echo "Configuration des dossiers partagés (data/, dbt_project/logs, dbt_project/target)..."

mkdir -p data/raw data/raw_energy dbt_project/logs dbt_project/target

# L'utilisateur courant doit être dans le groupe root (0) pour pouvoir
# écrire dans les mêmes dossiers que les conteneurs Airflow.
if ! groups | grep -qw root; then
    echo "Ajout de l'utilisateur au groupe root (0)..."
    sudo usermod -aG 0 "$USER"
    echo "⚠️  Ferme et rouvre ton terminal pour que ça prenne effet, puis relance ce script."
    exit 0
fi

sudo chown -R "$USER":0 data dbt_project/logs dbt_project/target
sudo chmod -R 775 data dbt_project/logs dbt_project/target

# setgid : tout nouveau fichier/dossier créé hérite automatiquement du groupe 0
sudo chmod g+s data data/raw data/raw_energy dbt_project/logs dbt_project/target

echo "✅ Permissions configurées."
# Démonstrateur de middleware strict 

Ce mini-projet démontre :

* un contrat d’API figé (fichier OpenAPI + tests de contrat),
* un contrôle « patch-only » bloquant toute modification hors périmètre via la CI,
* une exécution strictement mono-requête (verrou OS non bloquant, rejet immédiat),
* la production d’un diff reproductible accompagné d’une empreinte SHA-256,
* des logs structurés avec masquage des données sensibles et pseudonymisation par HMAC.

## Démarrage rapide

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000 --workers 1
```

Tests :

```bash
PYTHONPATH=. pytest -q
```

Requête manuelle :

```bash
curl -sS -X POST http://127.0.0.1:8000/process \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","text":"hello"}' | jq
```

Test de concurrence (doit retourner une réponse 200 et une réponse 429) :

```bash
python3 tools/concurrent_test.py
```

## Patch et empreinte (reproductible)

```bash
bash ci/make_patch_and_hash.sh origin/main
```

Cette commande produit les fichiers `artifacts/change.patch` et `artifacts/change.patch.sha256`.

## Périmètre patch-only

Les chemins autorisés à être modifiés sont définis dans `ci/patch_scope.txt`.
Le contrôle est exécuté automatiquement par la CI et peut également être lancé en local :

```bash
BASE_REF=origin/main bash ci/patch_only_check.sh
```

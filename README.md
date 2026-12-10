# anonymiseur-fr

Masque les données personnelles françaises d'un texte avant de l'envoyer à un LLM, puis rétablit les vraies valeurs dans la réponse.

Utile quand on veut faire résumer un dossier client, rédiger un courrier ou classer des emails avec un LLM externe sans lui transmettre de données personnelles (RGPD, secret professionnel).

```
Jean Dupont habite 12 rue de la Paix, 75002 Paris. IBAN FR76 3000 6000 0112 3456 7890 189.
        ↓ masquer
<PERSON_1> habite <FR_ADRESSE_1>. IBAN <IBAN_CODE_1>.
        ↓ LLM
Courrier pour <PERSON_1> : nous confirmons le prélèvement sur <IBAN_CODE_1>.
        ↓ rétablir
Courrier pour Jean Dupont : nous confirmons le prélèvement sur FR76 3000 6000 0112 3456 7890 189.
```

## Données détectées

| Jeton | Donnée | Méthode |
| --- | --- | --- |
| `<PERSON_n>` | Nom de personne | NER spaCy `fr_core_news_md` |
| `<IBAN_CODE_n>` | IBAN | Motif + clé de contrôle (Presidio) |
| `<FR_NIR_n>` | Numéro de sécurité sociale | Motif + clé de contrôle sur 97, Corse 2A/2B comprise |
| `<FR_ADRESSE_n>` | Adresse postale | Motif : numéro + type de voie, code postal et ville facultatifs |

Une même valeur reçoit toujours le même jeton : le LLM comprend que deux mentions désignent la même personne. Un NIR ou un IBAN dont la clé est fausse n'est pas masqué, ce qui évite de masquer des numéros de dossier.

## Installation

Python 3.10 ou plus, avec [uv](https://docs.astral.sh/uv/) :

```bash
uv sync
```

Le modèle spaCy français (environ 40 Mo) est installé avec les dépendances.

## Utilisation

### En ligne de commande

```bash
echo "Jean Dupont, IBAN FR76 3000 6000 0112 3456 7890 189" | uv run anonymiseur-fr masquer --table client.table.json
# <PERSON_1>, IBAN <IBAN_CODE_1>

echo "Bonjour <PERSON_1>" | uv run anonymiseur-fr retablir --table client.table.json
# Bonjour Jean Dupont
```

La table est créée lisible par son seul propriétaire (droits `600`).

### En Python

```python
from anonymiseur_fr import Anonymiseur

a = Anonymiseur()
masque, table = a.masquer(texte)
reponse = appeler_llm(masque)
print(Anonymiseur.retablir(reponse, table))
```

### API HTTP

```bash
uv run uvicorn anonymiseur_fr.api:app
```

| Route | Entrée | Sortie |
| --- | --- | --- |
| `POST /masquer` | `{"texte": "..."}` | `{"texte": "...", "table": {"<PERSON_1>": "Jean Dupont"}}` |
| `POST /retablir` | `{"texte": "...", "table": {...}}` | `{"texte": "..."}` |
| `GET /sante` | | `{"statut": "ok"}` |

L'API est sans état : le serveur ne conserve ni le texte ni la table, c'est le client qui garde la table entre les deux appels. Textes limités à 100 000 caractères. Documentation interactive sur `http://127.0.0.1:8000/docs`.

## Limites

- **Noms** : la détection dépend du modèle spaCy. Les noms rares, en minuscules ou mal orthographiés peuvent passer. Relisez le texte masqué avant de l'envoyer.
- **Adresses** : seules les adresses avec un numéro et un type de voie courant (rue, avenue, boulevard…) sont reconnues. Les lieux-dits et boîtes postales ne le sont pas.
- **Non couverts** : emails, téléphones, dates de naissance, numéros fiscaux. Presidio permet d'ajouter ces détecteurs dans `core.py`.
- Le LLM doit recopier les jetons tels quels. S'il les modifie (`<Person_1>`), ils ne sont pas rétablis.

## Tests

```bash
uv run pytest
```

Les tests n'utilisent que des données factices.

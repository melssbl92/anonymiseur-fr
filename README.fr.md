# anonymiseur-fr

[English version](README.md)

Pseudonymise les données personnelles françaises d'un texte avant son envoi à un LLM, puis rétablit les vraies valeurs dans la réponse.

Pour les équipes qui veulent faire résumer un dossier client, rédiger un courrier ou classer des emails par un LLM externe sans lui transmettre de données personnelles (RGPD, secret professionnel).

```
Jean Dupont habite 12 rue de la Paix, 75002 Paris. IBAN FR76 3000 6000 0112 3456 7890 189.
        ↓ masquer
<PERSON_1> habite <FR_ADRESSE_1>. IBAN <IBAN_CODE_1>.
        ↓ LLM
Courrier pour <PERSON_1> : nous confirmons le prélèvement sur <IBAN_CODE_1>.
        ↓ retablir
Courrier pour Jean Dupont : nous confirmons le prélèvement sur FR76 3000 6000 0112 3456 7890 189.
```

Il s'agit de **pseudonymisation** au sens de l'article 4(5) du RGPD, pas d'anonymisation : qui détient la table de correspondance peut rétablir les données. Le texte masqué reste une donnée personnelle ; il ne la révèle simplement plus au LLM.

## Données détectées

| Jeton | Donnée | Méthode |
| --- | --- | --- |
| `<PERSON_n>` | Nom de personne | NER spaCy `fr_core_news_md` |
| `<IBAN_CODE_n>` | IBAN | Motif + clé de contrôle (Presidio) |
| `<FR_NIR_n>` | Numéro de sécurité sociale | Motif + clé de contrôle sur 97, Corse 2A/2B comprise |
| `<FR_ADRESSE_n>` | Adresse postale | Motif : numéro + type de voie, code postal et ville facultatifs |

Une même valeur reçoit toujours le même jeton : le LLM comprend que deux mentions désignent la même personne. Un NIR ou un IBAN dont la clé est fausse n'est pas masqué, ce qui évite de masquer des numéros de dossier.

## Installation

Python 3.11 à 3.14, les versions prises en charge par presidio-analyzer.

```bash
pip install git+https://github.com/melssbl92/anonymiseur-fr
anonymiseur-fr telecharger-modele
```

La seconde commande télécharge le modèle spaCy français `fr_core_news_md` (62 Mo une fois installé, licence LGPL-LR, distribué à part de ce paquet). C'est la seule étape qui utilise le réseau : anonymiseur-fr ne télécharge jamais rien de lui-même et lève `ModeleAbsentError` si le modèle manque.

Dans un projet uv, ajoutez plutôt le modèle à vos propres dépendances, sinon `uv sync` le supprime :

```bash
uv add "fr-core-news-md @ https://github.com/explosion/spacy-models/releases/download/fr_core_news_md-3.8.0/fr_core_news_md-3.8.0-py3-none-any.whl"
```

## Utilisation

### En ligne de commande

```bash
echo "Jean Dupont, IBAN FR76 3000 6000 0112 3456 7890 189" | anonymiseur-fr masquer --table client.table.json
# <PERSON_1>, IBAN <IBAN_CODE_1>

echo "Bonjour <PERSON_1>" | anonymiseur-fr retablir --table client.table.json
# Bonjour Jean Dupont
```

La table contient les vraies données. Elle est écrite lisible par son seul propriétaire (droits `600`).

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
uvicorn anonymiseur_fr.api:app
```

| Route | Entrée | Sortie |
| --- | --- | --- |
| `POST /masquer` | `{"texte": "..."}` | `{"texte": "...", "table": {"<PERSON_1>": "Jean Dupont"}}` |
| `POST /retablir` | `{"texte": "...", "table": {...}}` | `{"texte": "..."}` |
| `GET /sante` | | `{"statut": "ok"}` |

L'API est sans état : le serveur ne conserve ni le texte ni la table, c'est le client qui garde la table entre les deux appels. Textes limités à 100 000 caractères. Documentation interactive sur `http://127.0.0.1:8000/docs`. L'API n'a pas d'authentification : ne l'exposez que sur un réseau de confiance.

## Limites

- **Noms** : la détection dépend du modèle spaCy. Les noms rares, en minuscules ou mal orthographiés peuvent passer. Relisez le texte masqué avant de l'envoyer.
- **Adresses** : seules les adresses avec un numéro et un type de voie courant (rue, avenue, boulevard…) sont reconnues. Les lieux-dits et boîtes postales ne le sont pas.
- **Pas encore couverts** : emails, téléphones, dates de naissance, numéros fiscaux.
- Le LLM doit recopier les jetons tels quels. S'il les modifie (`<Person_1>`), ils ne sont pas rétablis.
- Si le texte source contient déjà une chaîne en forme de jeton (`<PERSON_1>`), le rétablissement la remplace aussi.

## Développement

Voir [CONTRIBUTING.md](CONTRIBUTING.md) (en anglais). Pour signaler une fuite : [SECURITY.md](SECURITY.md).

```bash
uv sync
uv run pytest
```

Les tests n'utilisent que des données factices.

## Licence

[Apache-2.0](LICENSE). Le modèle spaCy `fr_core_news_md` ne fait pas partie de ce paquet et garde sa propre licence (LGPL-LR).

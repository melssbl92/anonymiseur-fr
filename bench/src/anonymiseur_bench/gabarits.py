"""Gabarits des sept types de documents financiers, écrits pour ce corpus.

Syntaxe : {TYPE:champ} insère une donnée personnelle annotée, {!TYPE:champ} un leurre de même forme
(clé fausse, annoté comme non personnel), {champ} une valeur non annotée. Les champs viennent de generateur.valeurs.
"""

import random
from collections.abc import Callable

Gabarit = Callable[[random.Random, bool], str]


def tableau(lignes: list[list[str]], aplati: bool) -> str:
    """Un tableau aligné, ou aplati sur une ligne comme le rend une extraction de PDF naïve."""
    if aplati:
        return " ".join(" ".join(ligne) for ligne in lignes) + "\n"
    return "".join("   ".join(ligne) + "\n" for ligne in lignes)


def si(rng: random.Random, probabilite: float, texte: str) -> str:
    return texte if rng.random() < probabilite else ""


def avis_imposition(rng: random.Random, aplati: bool) -> str:
    conjoint = rng.random() < 0.5
    return (
        "DIRECTION GÉNÉRALE DES FINANCES PUBLIQUES\n"
        "AVIS D'IMPÔT {annee_avis} SUR LES REVENUS DE L'ANNÉE {annee_revenus}\n\n"
        "{civ} {PERSONNE:nom_maj}\n"
        + ("{c_civ} {PERSONNE:c_nom_maj}\n" if conjoint else "")
        + "{ADRESSE:adresse_2l}\n\n"
        "Vos références\n"
        "Numéro fiscal déclarant 1 : {NUMERO_FISCAL:spi}\n"
        + ("Numéro fiscal déclarant 2 : {NUMERO_FISCAL:c_spi}\n" if conjoint else "")
        + "Référence de l'avis : {!NUMERO_FISCAL:leurre_spi}\n"
        "Numéro FIP : {numero_fip}\n\n"
        "Détail du calcul\n"
        + tableau(
            [
                ["Revenu brut global", "{revenu}"],
                ["Revenu imposable", "{revenu_imposable}"],
                ["Nombre de parts", "{parts}"],
                ["Impôt sur le revenu net", "{impot}"],
                ["Prélèvements sociaux", "{prelevements}"],
            ],
            aplati,
        )
        + "\nMontant prélevé à la source : {montant}\n"
        + si(rng, 0.4, "Le solde sera prélevé sur le compte {IBAN:iban} le {date_operation}.\n")
        + "Pour toute question, contactez votre service des impôts des particuliers de {ville_sip}.\n"
    )


def fiche_kyc(rng: random.Random, aplati: bool) -> str:
    cotitulaire = rng.random() < 0.4
    return (
        "{banque} — FICHE CONNAISSANCE CLIENT (KYC)\n"
        "Dossier n° {!NIR:leurre_nir}   Date d'entrée en relation : {date_operation}\n\n"
        "1. IDENTITÉ DU TITULAIRE\n"
        "Nom : {PERSONNE:nom}   Prénom : {PERSONNE:prenom}\n"
        "Né(e) le {DATE_NAISSANCE:date_naissance} à {ville_naissance}\n"
        "Nationalité : française\n"
        "N° de sécurité sociale : {NIR:nir}\n"
        "Adresse : {ADRESSE:adresse}\n"
        "Téléphone : {TELEPHONE:telephone}   Courriel : {EMAIL:email}\n\n"
        "Pièce d'identité 1 : carte nationale d'identité n° {CARTE_IDENTITE:cni}, valable jusqu'au {date_validite}\n"
        "Pièce d'identité 2 : passeport n° {PASSEPORT:passeport}\n\n"
        + (
            "2. CO-TITULAIRE\n"
            "{c_civ} {PERSONNE:c_nom_complet}, né(e) le {DATE_NAISSANCE:c_date_naissance}\n"
            "CNI n° {CARTE_IDENTITE:c_cni} — téléphone {TELEPHONE:c_telephone}\n\n"
            if cotitulaire
            else ""
        )
        + "3. SITUATION PROFESSIONNELLE ET FISCALE\n"
        "Profession : {profession}\n"
        + si(rng, 0.7, "Employeur : {entreprise} (SIREN {SIREN:siren})\n")
        + si(rng, 0.3, "Établissement : SIRET {SIRET:siret}\n")
        + "Résidence fiscale : France — numéro d'identification fiscale {NUMERO_FISCAL:spi}\n"
        "Revenus annuels déclarés : {revenu}\n"
        "Patrimoine estimé : {patrimoine}\n\n"
        "4. COMPTE DE RÉFÉRENCE\n"
        + si(rng, 0.8, "IBAN : {IBAN:iban}\n")
        + si(rng, 0.5, "BIC : {BIC:bic}\n")
        + si(rng, 0.2, "Carte associée : {CARTE_BANCAIRE:carte}\n")
        + "\nPersonne politiquement exposée : non\n"
        "Origine des fonds : {origine_fonds}\n"
        "Conseiller : {PERSONNE:x_nom_complet}\n"
    )


def lettre_mission(rng: random.Random, aplati: bool) -> str:
    return (
        "{cabinet}\nExpertise comptable — {ville_cabinet}\n\n"
        "{civ} {PERSONNE:nom_complet}\n{ADRESSE:adresse_2l}\n\n"
        "Objet : lettre de mission — {entreprise}, SIREN {SIREN:siren}\n"
        "N° de mission : {!SIREN:leurre_siren}\n\n"
        "{civ} {PERSONNE:nom},\n\n"
        "Nous vous remercions de la confiance que vous nous témoignez. La présente lettre définit les conditions "
        "de notre intervention pour l'établissement des comptes annuels de {entreprise} "
        "(établissement principal SIRET {SIRET:siret}), pour l'exercice clos le {date_cloture}.\n\n"
        "Conformément à nos obligations de vigilance, nous avons vérifié votre identité "
        + si(rng, 0.5, "sur présentation de votre carte nationale d'identité n° {CARTE_IDENTITE:cni} ")
        + si(rng, 0.3, "et de votre passeport n° {PASSEPORT:passeport} ")
        + ".\n\n"
        "Nos honoraires annuels s'élèvent à {honoraires} HT, réglés par prélèvement mensuel. "
        "Mandat de prélèvement SEPA : IBAN {IBAN:iban}, BIC {BIC:bic}" + si(rng, 0.6, " (RIB : {RIB:rib})") + ".\n\n"
        "Votre interlocuteur sera {PERSONNE:x_nom_complet}, expert-comptable, joignable au {TELEPHONE:x_telephone}"
        + si(rng, 0.5, " ou par courriel à {EMAIL:x_email}")
        + ".\n"
        + si(rng, 0.7, "Merci de nous confirmer vos coordonnées : {TELEPHONE:telephone}, {EMAIL:email}.\n")
        + "\nFait à {ville_cabinet}, le {date_operation}\n\n"
        "{PERSONNE:x_nom_complet}\t\t\t{PERSONNE:nom_complet}\n"
        "Pour le cabinet\t\t\tBon pour accord\n"
    )


def releve_bancaire(rng: random.Random, aplati: bool) -> str:
    operations = [
        ["{date_operation}", "VIR SEPA DE {PERSONNE:c_nom_maj}", "+{montant}"],
        ["{date_operation}", "PRLV SEPA {entreprise}", "-{montant_2}"],
        ["{date_operation}", "CB {commerce} {date_operation}", "-{montant_3}"],
        ["{date_operation}", "VIR INST VERS {PERSONNE:x_nom_maj}", "-{montant_4}"],
    ]
    rng.shuffle(operations)
    return (
        "{banque}\nRELEVÉ DE COMPTE — Période du {date_debut} au {date_fin}\n\n"
        "{civ} {PERSONNE:nom_maj}\n{ADRESSE:adresse_2l}\n\n"
        "Compte de dépôt\n"
        "IBAN : {IBAN:iban}   BIC : {BIC:bic}\n\n"
        + tableau([["Date", "Libellé", "Montant"], *operations], aplati)
        + "\nSolde au {date_fin} : {solde}\n"
        "Référence de transaction contestée : {!CARTE_BANCAIRE:leurre_carte}\n"
        "Votre carte n° {CARTE_BANCAIRE:carte} a été mise en opposition le {date_operation}.\n\n"
        "RELEVÉ D'IDENTITÉ BANCAIRE\n"
        + tableau(
            [["Titulaire", "{PERSONNE:nom_complet}"], ["Banque Guichet Compte Clé", "{RIB:rib}"]],
            aplati,
        )
        + si(rng, 0.3, "Votre conseiller : {PERSONNE:x_nom_complet}, {TELEPHONE:x_telephone}\n")
    )


def bulletin_salaire(rng: random.Random, aplati: bool) -> str:
    return (
        "BULLETIN DE PAIE — {periode}\n\n"
        "Employeur : {entreprise}\nSIRET : {SIRET:siret}   Code NAF : {naf}\n"
        "Convention collective : {convention}\n\n"
        "Salarié : {civ} {PERSONNE:nom_maj}\n{ADRESSE:adresse_2l}\n"
        "N° de sécurité sociale : {NIR:nir}\n"
        + si(rng, 0.5, "Date de naissance : {DATE_NAISSANCE:date_naissance}\n")
        + "Matricule : {matricule}   Emploi : {profession}   Entrée le {date_entree}\n"
        + si(rng, 0.5, "N° de dossier mutuelle : {!NIR:leurre_nir}\n")
        + "\n"
        + tableau(
            [
                ["Rubrique", "Base", "Taux", "Montant"],
                ["Salaire de base", "151,67", "{taux_horaire}", "{salaire_brut}"],
                ["Sécurité sociale plafonnée", "{salaire_brut}", "6,90 %", "{cotisation}"],
                ["CSG déductible", "{salaire_brut}", "6,80 %", "{csg}"],
                ["Net à payer avant impôt", "", "", "{net}"],
                ["Impôt sur le revenu prélevé à la source", "", "{taux_pas}", "{pas}"],
            ],
            aplati,
        )
        + "\nNet payé : {net_paye}, versé le {date_operation} "
        + rng.choice(["sur le compte {IBAN:iban}.\n", "sur le compte RIB {RIB:rib}.\n", "par virement.\n"])
    )


def email_client(rng: random.Random, aplati: bool) -> str:
    return (
        "De : {PERSONNE:nom_complet} <{EMAIL:email}>\n"
        "À : {PERSONNE:x_nom_complet} <{EMAIL:x_email}>\n"
        "Objet : {objet_email}\n\n"
        "Bonjour {PERSONNE:x_prenom},\n\n"
        "{phrase_email}\n"
        + si(rng, 0.6, "Ma carte {CARTE_BANCAIRE:carte} a été bloquée hier, pouvez-vous vérifier ? ")
        + si(rng, 0.4, "Pour le virement, voici mon IBAN : {IBAN:iban}. ")
        + si(rng, 0.2, "Mon RIB : {RIB:rib}. ")
        + si(rng, 0.3, "Mon numéro de sécurité sociale est le {NIR:nir}. ")
        + si(rng, 0.3, "Mon numéro fiscal : {NUMERO_FISCAL:spi}. ")
        + si(rng, 0.4, "Je joins la copie de ma carte d'identité (n° {CARTE_IDENTITE:cni}). ")
        + si(rng, 0.2, "Mon passeport porte le numéro {PASSEPORT:passeport}. ")
        + si(rng, 0.2, "Je suis né(e) le {DATE_NAISSANCE:date_naissance}. ")
        + si(rng, 0.3, "Mon entreprise est immatriculée sous le SIREN {SIREN:siren}. ")
        + si(rng, 0.3, "Nous avons déménagé : notre nouvelle adresse est {ADRESSE:adresse}. ")
        + si(rng, 0.5, "Ma référence de dossier : {!NUMERO_FISCAL:leurre_spi}. ")
        + "\n\n"
        + si(rng, 0.5, "{PERSONNE:c_prenom} vous transmettra les autres pièces cette semaine.\n")
        + "Merci d'avance,\n{PERSONNE:prenom}\n"
        + si(rng, 0.8, "{TELEPHONE:telephone}\n")
    )


def compte_rendu_patrimonial(rng: random.Random, aplati: bool) -> str:
    return (
        "COMPTE RENDU DE RENDEZ-VOUS — {cabinet}\n"
        "Date : {date_operation}   Conseiller : {PERSONNE:x_nom_complet}\n\n"
        "Clients : {civ} {PERSONNE:nom_complet} (né(e) le {DATE_NAISSANCE:date_naissance}) "
        "et {c_civ} {PERSONNE:c_nom_complet} (né(e) le {DATE_NAISSANCE:c_date_naissance})\n"
        "Adresse : {ADRESSE:adresse}\n"
        + si(rng, 0.8, "Téléphone : {TELEPHONE:telephone}")
        + si(rng, 0.5, "   Courriel : {EMAIL:email}")
        + "\n\n"
        "Situation familiale : mariés sous le régime de la {regime}, deux enfants, "
        "{PERSONNE:e1_prenom} (né(e) le {DATE_NAISSANCE:e1_date_naissance}) et {PERSONNE:e2_prenom}.\n\n"
        "Patrimoine\n"
        + tableau(
            [
                ["Résidence principale", "{bien}"],
                ["Assurance-vie", "{assurance_vie}"],
                ["PEA", "{pea}"],
                ["Épargne bancaire", "{epargne}"],
            ],
            aplati,
        )
        + "\nPoints abordés : {PERSONNE:prenom} souhaite préparer la transmission de la résidence secondaire "
        "et optimiser la fiscalité des revenus fonciers ({revenu_foncier} par an). "
        "{PERSONNE:c_prenom} s'interroge sur un versement complémentaire en assurance-vie.\n"
        + si(rng, 0.3, "Numéro fiscal de {PERSONNE:prenom} : {NUMERO_FISCAL:spi}. ")
        + si(rng, 0.3, "Numéro de sécurité sociale communiqué : {NIR:nir}. ")
        + si(rng, 0.6, "Pièces vérifiées : CNI n° {CARTE_IDENTITE:cni}, passeport n° {PASSEPORT:passeport}.\n")
        + si(rng, 0.3, "Versements depuis le compte {IBAN:iban}. ")
        + si(rng, 0.3, "Carte utilisée pour les frais : {CARTE_BANCAIRE:carte}. ")
        + si(rng, 0.3, "Société civile immobilière familiale, SIREN {SIREN:siren}. ")
        + "\nProchain rendez-vous le {date_rdv}.\n"
    )


GABARITS: dict[str, Gabarit] = {
    "avis_imposition": avis_imposition,
    "fiche_kyc": fiche_kyc,
    "lettre_mission": lettre_mission,
    "releve_bancaire": releve_bancaire,
    "bulletin_salaire": bulletin_salaire,
    "email_client": email_client,
    "compte_rendu_patrimonial": compte_rendu_patrimonial,
}

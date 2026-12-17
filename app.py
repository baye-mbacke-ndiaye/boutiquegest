from collections import defaultdict
from datetime import datetime
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

REPERTOIRE_SRC = Path(__file__).resolve().parent / "src"
if str(REPERTOIRE_SRC) not in sys.path:
    sys.path.insert(0, str(REPERTOIRE_SRC))

from boutique.auth import ErreurConnexion, Utilisateurs
from boutique.config import DEVISE, SEUIL_STOCK_BAS
from boutique.produits import Catalogue, ErreurCatalogue
from boutique.stock import ErreurStock, entree_stock
from boutique.ventes import (
    ErreurVente,
    calculer_total,
    enregistrer_vente,
    produits_en_alerte,
)

st.set_page_config(
    page_title="BoutiqueGest | Gestion de boutique",
    page_icon=":material/storefront:",
    layout="wide",
)


def initialiser_session() -> None:
    valeurs_initiales = {
        "catalogue": Catalogue(),
        "utilisateurs": Utilisateurs(),
        "historique": [],
        "ventes": [],
        "utilisateur_actuel": None,
        "comptes_initialises": False,
        "identifiants": set(),
        "notification_succes": None,
        "notification_erreur": None,
    }
    for cle, valeur in valeurs_initiales.items():
        if cle not in st.session_state:
            st.session_state[cle] = valeur


def formater_montant(montant: int) -> str:
    return f"{montant:,}".replace(",", " ") + f" {DEVISE}"


def notifier_succes(message: str) -> None:
    st.session_state.notification_succes = message
    st.rerun()


def details_niveau_stock(stock: int) -> tuple[str, str, str]:
    if stock == 0:
        return "Rupture", "red", ":material/error:"
    if stock <= 3:
        return "Critique", "red", ":material/error:"
    if stock <= SEUIL_STOCK_BAS:
        return "À réapprovisionner", "orange", ":material/warning:"
    return "Disponible", "green", ":material/check_circle:"


def afficher_authentification() -> None:
    st.title("Bienvenue chez BoutiqueGest", icon=":material/storefront:")
    st.caption("La gestion de votre boutique, simplement.")

    colonnes = st.columns([1, 1.4, 1])
    with colonnes[1]:
        if not st.session_state.comptes_initialises:
            st.subheader("Créer le premier compte gérant")
            st.info(
                "Aucun compte n’existe encore dans cette session. "
                "Créez le compte gérant pour commencer."
            )
            with st.form("creation_premier_gerant"):
                identifiant = st.text_input("Identifiant", key="premier_identifiant")
                mot_de_passe = st.text_input(
                    "Mot de passe", type="password", key="premier_mot_de_passe"
                )
                confirmation = st.text_input(
                    "Confirmer le mot de passe",
                    type="password",
                    key="confirmation_premier_mot_de_passe",
                )
                creer = st.form_submit_button(
                    "Créer le compte gérant",
                    type="primary",
                    icon=":material/person_add:",
                    width="stretch",
                )
            if creer:
                identifiant = identifiant.strip()
                if not identifiant or not mot_de_passe:
                    st.error("Renseignez un identifiant et un mot de passe.")
                elif mot_de_passe != confirmation:
                    st.error("Les deux mots de passe ne correspondent pas.")
                else:
                    st.session_state.utilisateurs.creer(
                        identifiant, mot_de_passe, "gerant"
                    )
                    st.session_state.identifiants.add(identifiant)
                    st.session_state.comptes_initialises = True
                    notifier_succes(
                        "Compte créé. Vous pouvez maintenant vous connecter."
                    )
        else:
            st.subheader("Connexion")
            with st.form("connexion"):
                identifiant = st.text_input("Identifiant", key="identifiant_connexion")
                mot_de_passe = st.text_input(
                    "Mot de passe",
                    type="password",
                    key="mot_de_passe_connexion",
                )
                connecter = st.form_submit_button(
                    "Se connecter",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                )
            if connecter:
                try:
                    role = st.session_state.utilisateurs.connecter(
                        identifiant.strip(), mot_de_passe
                    )
                except ErreurConnexion as erreur:
                    st.error(str(erreur))
                else:
                    st.session_state.utilisateur_actuel = {
                        "identifiant": identifiant.strip(),
                        "role": role,
                    }
                    st.rerun()


def afficher_tableau_de_bord(utilisateur: dict) -> None:
    catalogue = st.session_state.catalogue
    produits = catalogue.tous()
    alertes = produits_en_alerte(catalogue, seuil=SEUIL_STOCK_BAS)
    valeur_stock = sum(produit.prix * produit.stock for produit in produits)
    total_ventes = sum(vente["total"] for vente in st.session_state.ventes)

    st.title(
        f"Bonjour, {utilisateur['identifiant']}",
        icon=":material/waving_hand:",
    )
    st.caption(f"Votre activité en un coup d’œil · {datetime.now():%d/%m/%Y}")

    colonnes = st.columns(4)
    indicateurs = [
        (":material/inventory_2: Produits", f"{len(produits):,}".replace(",", " ")),
        (":material/account_balance: Valeur du stock", formater_montant(valeur_stock)),
        (":material/payments: Ventes enregistrées", formater_montant(total_ventes)),
        (":material/warning: Stock à réapprovisionner", str(len(alertes))),
    ]
    for colonne, (libelle, valeur) in zip(colonnes, indicateurs):
        colonne.metric(libelle, valeur, border=True)

    st.subheader("Activité des ventes", icon=":material/monitoring:")
    if st.session_state.ventes:
        ventes_par_jour = defaultdict(int)
        for vente in st.session_state.ventes:
            ventes_par_jour[vente["date"].date()] += vente["total"]
        donnees = pd.DataFrame(
            [
                {"Date": jour.strftime("%d/%m/%Y"), "Montant": montant}
                for jour, montant in sorted(ventes_par_jour.items())
            ]
        )
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "valueFormatter": "%,d FCFA"},
                "dataset": {"source": donnees},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value", "name": "Montant (FCFA)"},
                "series": [
                    {
                        "type": "bar",
                        "name": "Ventes",
                        "encode": {"x": "Date", "y": "Montant"},
                    }
                ],
            },
            alt="Montant des ventes réellement enregistrées par jour dans cette session.",
        )
    else:
        st.info("Le graphique apparaîtra après l’enregistrement de vos premières ventes.")

    ventes_recentes, reapprovisionnement = st.columns([1.2, 1])
    with ventes_recentes:
        with st.container(border=True):
            st.subheader("Dernières ventes", icon=":material/receipt_long:")
            ventes = sorted(
                st.session_state.ventes,
                key=lambda vente: vente["date"],
                reverse=True,
            )[:5]
            if ventes:
                st.dataframe(
                    pd.DataFrame(
                        [
                            {
                                "Date": vente["date"].strftime("%d/%m/%Y %H:%M"),
                                "Vendeur": vente["utilisateur"],
                                "Montant": formater_montant(vente["total"]),
                            }
                            for vente in ventes
                        ]
                    ),
                    hide_index=True,
                    alt="Cinq ventes les plus récentes de la session.",
                )
            else:
                st.caption("Aucune vente enregistrée pour le moment.")

    with reapprovisionnement:
        with st.container(border=True):
            st.subheader("À réapprovisionner", icon=":material/low_priority:")
            if alertes:
                for produit in sorted(alertes, key=lambda item: item.stock):
                    gravite, couleur, icone = details_niveau_stock(produit.stock)
                    st.markdown(f"**{produit.nom}** · {produit.stock} unité(s)")
                    st.badge(
                        gravite,
                        icon=icone,
                        color=couleur,
                    )
            else:
                st.caption("Aucun produit ne nécessite de réapprovisionnement.")


def afficher_produits(role: str) -> None:
    st.title("Produits", icon=":material/inventory_2:")
    st.caption("Consultez et gérez le catalogue de votre boutique.")
    catalogue = st.session_state.catalogue
    produits = catalogue.tous()

    onglets = st.tabs(["Catalogue", "Ajouter", "Modifier", "Supprimer"])
    with onglets[0]:
        recherche = st.text_input(
            "Rechercher un produit",
            type="search",
            placeholder="Nom ou code produit",
            key="recherche_produit",
        )
        terme = recherche.casefold().strip()
        visibles = [
            produit
            for produit in produits
            if terme in produit.nom.casefold() or terme in produit.code.casefold()
        ]
        if visibles:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Code": produit.code,
                            "Produit": produit.nom,
                            "Prix unitaire": formater_montant(produit.prix),
                            "Stock disponible": produit.stock,
                            "Niveau": details_niveau_stock(produit.stock)[0],
                        }
                        for produit in visibles
                    ]
                ),
                hide_index=True,
                alt="Catalogue des produits, prix et niveaux de stock.",
            )
        else:
            st.info(
                "Aucun produit ne correspond à votre recherche."
                if produits
                else "Le catalogue est vide. Ajoutez votre premier produit."
            )

    if role != "gerant":
        with onglets[1]:
            st.info("La gestion du catalogue est réservée au compte gérant.")
        with onglets[2]:
            st.info("La gestion du catalogue est réservée au compte gérant.")
        with onglets[3]:
            st.info("La gestion du catalogue est réservée au compte gérant.")
        return

    with onglets[1]:
        st.subheader("Ajouter un produit")
        with st.form("ajouter_produit"):
            code = st.text_input("Code produit", key="nouveau_code")
            nom = st.text_input("Nom du produit", key="nouveau_nom")
            prix = st.number_input(
                "Prix unitaire (FCFA)", min_value=1, step=100, key="nouveau_prix"
            )
            stock_initial = st.number_input(
                "Stock initial", min_value=0, step=1, key="nouveau_stock"
            )
            ajouter = st.form_submit_button(
                "Ajouter au catalogue",
                type="primary",
                icon=":material/add:",
            )
        if ajouter:
            try:
                catalogue.ajouter(code.strip(), nom.strip(), int(prix), int(stock_initial))
            except ErreurCatalogue as erreur:
                st.error(str(erreur))
            else:
                notifier_succes(f"« {nom.strip()} » a été ajouté au catalogue.")

    with onglets[2]:
        st.subheader("Modifier un produit")
        if produits:
            produit_selectionne = st.selectbox(
                "Produit à modifier",
                produits,
                format_func=lambda produit: f"{produit.nom} · {produit.code}",
                key="produit_a_modifier",
            )
            with st.form("modifier_produit"):
                nouveau_nom = st.text_input(
                    "Nom du produit",
                    value=produit_selectionne.nom,
                    key=f"modifier_nom_{produit_selectionne.code}",
                )
                nouveau_prix = st.number_input(
                    "Prix unitaire (FCFA)",
                    min_value=1,
                    value=produit_selectionne.prix,
                    step=100,
                    key=f"modifier_prix_{produit_selectionne.code}",
                )
                modifier = st.form_submit_button(
                    "Enregistrer les modifications",
                    type="primary",
                    icon=":material/save:",
                )
            if modifier:
                try:
                    catalogue.modifier(
                        produit_selectionne.code, nouveau_nom.strip(), int(nouveau_prix)
                    )
                except ErreurCatalogue as erreur:
                    st.error(str(erreur))
                else:
                    notifier_succes(
                        "Les informations du produit ont été mises à jour."
                    )
        else:
            st.caption("Ajoutez un produit avant de pouvoir le modifier.")

    with onglets[3]:
        st.subheader("Supprimer un produit")
        if produits:
            produit_a_supprimer = st.selectbox(
                "Produit à supprimer",
                produits,
                format_func=lambda produit: f"{produit.nom} · {produit.code}",
                key="produit_a_supprimer",
            )
            if produit_a_supprimer.stock:
                st.warning(
                    "Ce produit a encore du stock. Enregistrez d’abord les ventes "
                    "nécessaires pour ramener son stock à zéro."
                )
            confirmer = st.checkbox(
                "Je confirme la suppression de ce produit.",
                key="confirmation_suppression_produit",
            )
            if st.button(
                "Supprimer le produit",
                type="primary",
                icon=":material/delete:",
                disabled=not confirmer or produit_a_supprimer.stock != 0,
            ):
                try:
                    catalogue.supprimer(produit_a_supprimer.code)
                except ErreurCatalogue as erreur:
                    st.error(str(erreur))
                else:
                    notifier_succes("Le produit a été supprimé.")
        else:
            st.caption("Le catalogue ne contient aucun produit à supprimer.")


def afficher_stock(utilisateur: dict) -> None:
    st.title("Gestion du stock", icon=":material/warehouse:")
    st.caption("Enregistrez les entrées et consultez les mouvements de stock.")
    catalogue = st.session_state.catalogue
    produits = catalogue.tous()

    if utilisateur["role"] == "gerant":
        with st.container(border=True):
            st.subheader("Enregistrer une entrée", icon=":material/add_box:")
            if produits:
                with st.form("entree_stock"):
                    selection = st.selectbox(
                        "Produit",
                        produits,
                        format_func=lambda produit: (
                            f"{produit.nom} · {produit.stock} en stock"
                        ),
                        key="produit_entree_stock",
                    )
                    quantite = st.number_input(
                        "Quantité à ajouter",
                        min_value=1,
                        step=1,
                        key="quantite_entree_stock",
                    )
                    enregistrer = st.form_submit_button(
                        "Enregistrer l’entrée",
                        type="primary",
                        icon=":material/save:",
                    )
                if enregistrer:
                    try:
                        entree_stock(
                            catalogue,
                            selection.code,
                            int(quantite),
                            utilisateur["identifiant"],
                            st.session_state.historique,
                        )
                    except (ErreurStock, ErreurCatalogue) as erreur:
                        st.error(str(erreur))
                    else:
                        notifier_succes(
                            f"{int(quantite)} unité(s) ajoutée(s) à « {selection.nom} »."
                        )
            else:
                st.info("Ajoutez d’abord un produit au catalogue.")
    else:
        st.info("L’enregistrement des entrées en stock est réservé au compte gérant.")

    st.subheader("Mouvements récents", icon=":material/history:")
    mouvements = sorted(
        st.session_state.historique,
        key=lambda mouvement: mouvement.date,
        reverse=True,
    )
    if mouvements:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Date": mouvement.date.strftime("%d/%m/%Y %H:%M"),
                        "Type": "Entrée" if mouvement.type == "ENTREE" else "Sortie",
                        "Code produit": mouvement.code,
                        "Quantité": mouvement.quantite,
                        "Utilisateur": mouvement.utilisateur,
                    }
                    for mouvement in mouvements
                ]
            ),
            hide_index=True,
            alt="Historique chronologique des entrées et sorties de stock.",
        )
    else:
        st.caption("Aucun mouvement de stock enregistré pour le moment.")


def confirmer_vente_depuis_panier() -> None:
    produits = st.session_state.get("produits_vente", [])
    lignes = [
        {
            "code": produit.code,
            "quantite": int(st.session_state.get(f"quantite_vente_{produit.code}", 1)),
        }
        for produit in produits
    ]
    utilisateur = st.session_state.utilisateur_actuel

    try:
        montant, mouvements = enregistrer_vente(
            st.session_state.catalogue,
            lignes,
            utilisateur["identifiant"],
            st.session_state.historique,
        )
    except (ErreurVente, ErreurCatalogue) as erreur:
        st.session_state.notification_erreur = str(erreur)
        return

    st.session_state.ventes.append(
        {
            "date": mouvements[0].date,
            "utilisateur": utilisateur["identifiant"],
            "total": montant,
            "lignes": [
                {
                    "code": ligne["code"],
                    "nom": st.session_state.catalogue.trouver(ligne["code"]).nom,
                    "quantite": ligne["quantite"],
                }
                for ligne in lignes
            ],
        }
    )
    st.session_state.notification_succes = (
        f"Vente enregistrée pour {formater_montant(montant)}."
    )
    st.session_state.produits_vente = []
    for ligne in lignes:
        cle_quantite = f"quantite_vente_{ligne['code']}"
        if cle_quantite in st.session_state:
            del st.session_state[cle_quantite]


def afficher_ventes() -> None:
    st.title("Ventes", icon=":material/point_of_sale:")
    st.caption("Composez le panier et vérifiez le montant avant confirmation.")
    produits_disponibles = [
        produit for produit in st.session_state.catalogue.tous() if produit.stock > 0
    ]

    if not produits_disponibles:
        st.info("Aucun produit n’est actuellement disponible à la vente.")

    selections = st.multiselect(
        "Produits à vendre",
        produits_disponibles,
        format_func=lambda produit: (
            f"{produit.nom} · {formater_montant(produit.prix)} · "
            f"{produit.stock} disponible(s)"
        ),
        key="produits_vente",
        disabled=not produits_disponibles,
    )
    lignes = []
    for produit in selections:
        quantite = st.number_input(
            f"Quantité — {produit.nom}",
            min_value=1,
            max_value=produit.stock,
            step=1,
            key=f"quantite_vente_{produit.code}",
        )
        lignes.append({"code": produit.code, "quantite": int(quantite)})

    if lignes:
        total = calculer_total(st.session_state.catalogue, lignes)
        st.metric("Montant total", formater_montant(total), border=True)
    else:
        total = 0
        st.caption("Sélectionnez un ou plusieurs produits pour composer la vente.")

    st.button(
        "Confirmer la vente",
        type="primary",
        icon=":material/check_circle:",
        disabled=not lignes or not produits_disponibles,
        key="confirmer_vente",
        on_click=confirmer_vente_depuis_panier,
    )

    if st.session_state.ventes:
        st.subheader("Ventes de cette session", icon=":material/receipt_long:")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Date": vente["date"].strftime("%d/%m/%Y %H:%M"),
                        "Vendeur": vente["utilisateur"],
                        "Articles": ", ".join(
                            f"{ligne['nom']} × {ligne['quantite']}"
                            for ligne in vente["lignes"]
                        ),
                        "Total": formater_montant(vente["total"]),
                    }
                    for vente in sorted(
                        st.session_state.ventes,
                        key=lambda item: item["date"],
                        reverse=True,
                    )
                ]
            ),
            hide_index=True,
            alt="Ventes enregistrées dans la session en cours.",
        )


def afficher_alertes() -> None:
    st.title("Alertes de stock", icon=":material/notifications_active:")
    st.caption(
        f"Les produits dont le stock est inférieur ou égal à "
        f"{SEUIL_STOCK_BAS} unités apparaissent ici."
    )
    alertes = sorted(
        produits_en_alerte(st.session_state.catalogue, seuil=SEUIL_STOCK_BAS),
        key=lambda produit: produit.stock,
    )
    if not alertes:
        st.success("Tout va bien : aucun produit ne nécessite de réapprovisionnement.")
        return

    for produit in alertes:
        gravite, couleur, icone = details_niveau_stock(produit.stock)
        with st.container(border=True):
            contenu, statut = st.columns([3, 1])
            with contenu:
                st.markdown(f"**{produit.nom}** · code {produit.code}")
                st.caption(
                    f"{produit.stock} unité(s) disponible(s) · "
                    f"Prix unitaire : {formater_montant(produit.prix)}"
                )
            with statut:
                st.badge(
                    gravite,
                    icon=icone,
                    color=couleur,
                )


def afficher_historique() -> None:
    st.title("Historique", icon=":material/manage_history:")
    st.caption("Retrouvez les mouvements de stock et les ventes de la session.")

    onglet_mouvements, onglet_ventes = st.tabs(["Mouvements de stock", "Ventes"])
    mouvements = sorted(
        st.session_state.historique,
        key=lambda mouvement: mouvement.date,
        reverse=True,
    )
    with onglet_mouvements:
        if mouvements:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Date": mouvement.date.strftime("%d/%m/%Y %H:%M"),
                            "Mouvement": (
                                "Entrée" if mouvement.type == "ENTREE" else "Sortie"
                            ),
                            "Code produit": mouvement.code,
                            "Quantité": mouvement.quantite,
                            "Utilisateur": mouvement.utilisateur,
                        }
                        for mouvement in mouvements
                    ]
                ),
                hide_index=True,
                alt="Mouvements de stock enregistrés dans la session.",
            )
        else:
            st.caption("Aucun mouvement de stock enregistré.")

    with onglet_ventes:
        if st.session_state.ventes:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Date": vente["date"].strftime("%d/%m/%Y %H:%M"),
                            "Vendeur": vente["utilisateur"],
                            "Articles": ", ".join(
                                f"{ligne['nom']} × {ligne['quantite']}"
                                for ligne in vente["lignes"]
                            ),
                            "Total": formater_montant(vente["total"]),
                        }
                        for vente in sorted(
                            st.session_state.ventes,
                            key=lambda item: item["date"],
                            reverse=True,
                        )
                    ]
                ),
                hide_index=True,
                alt="Ventes enregistrées et leurs totaux dans cette session.",
            )
        else:
            st.caption("Aucune vente enregistrée.")


def afficher_profil(utilisateur: dict) -> None:
    st.title("Profil utilisateur", icon=":material/account_circle:")
    st.caption("Compte actif et gestion des accès à cette session.")
    st.table(
        {
            "Identifiant": utilisateur["identifiant"],
            "Rôle": "Gérant" if utilisateur["role"] == "gerant" else "Vendeur",
            "Durée des données": "Session en cours uniquement",
        },
        border="horizontal",
        width="stretch",
    )
    st.info(
        "Les comptes, produits, mouvements et ventes sont conservés en mémoire "
        "pendant cette session. Une base de données sera nécessaire pour les "
        "retrouver après la fermeture de la session."
    )

    if utilisateur["role"] != "gerant":
        return

    st.subheader("Créer un compte vendeur", icon=":material/person_add:")
    with st.form("creation_vendeur"):
        identifiant = st.text_input("Identifiant du vendeur", key="nouveau_vendeur")
        mot_de_passe = st.text_input(
            "Mot de passe du vendeur",
            type="password",
            key="mot_de_passe_vendeur",
        )
        confirmation = st.text_input(
            "Confirmer le mot de passe",
            type="password",
            key="confirmation_vendeur",
        )
        creer = st.form_submit_button(
            "Créer le compte vendeur",
            type="primary",
            icon=":material/person_add:",
        )
    if creer:
        identifiant = identifiant.strip()
        if not identifiant or not mot_de_passe:
            st.error("Renseignez un identifiant et un mot de passe.")
        elif identifiant in st.session_state.identifiants:
            st.error("Cet identifiant est déjà utilisé.")
        elif mot_de_passe != confirmation:
            st.error("Les deux mots de passe ne correspondent pas.")
        else:
            st.session_state.utilisateurs.creer(
                identifiant, mot_de_passe, "vendeur"
            )
            st.session_state.identifiants.add(identifiant)
            notifier_succes(f"Le compte vendeur « {identifiant} » a été créé.")


initialiser_session()

if st.session_state.notification_succes:
    st.success(st.session_state.notification_succes)
    st.session_state.notification_succes = None
if st.session_state.notification_erreur:
    st.error(st.session_state.notification_erreur)
    st.session_state.notification_erreur = None

if st.session_state.utilisateur_actuel is None:
    afficher_authentification()
else:
    utilisateur = st.session_state.utilisateur_actuel
    pages = [
        "Tableau de bord",
        "Produits",
        "Gestion du stock",
        "Ventes",
        "Alertes",
        "Historique",
        "Profil",
    ]
    icones = {
        "Tableau de bord": "dashboard",
        "Produits": "inventory_2",
        "Gestion du stock": "warehouse",
        "Ventes": "point_of_sale",
        "Alertes": "notifications_active",
        "Historique": "history",
        "Profil": "account_circle",
    }
    st.sidebar.title("BoutiqueGest", icon=":material/storefront:")
    st.sidebar.caption("Gestion de boutique")
    page = st.sidebar.radio(
        "Navigation principale",
        pages,
        format_func=lambda nom: f":material/{icones[nom]}: {nom}",
        key="navigation",
    )
    st.sidebar.divider()
    st.sidebar.markdown(f"**{utilisateur['identifiant']}**")
    st.sidebar.caption("Gérant" if utilisateur["role"] == "gerant" else "Vendeur")
    if st.sidebar.button(
        "Se déconnecter",
        icon=":material/logout:",
        width="stretch",
        key="deconnexion",
    ):
        st.session_state.utilisateur_actuel = None
        st.rerun()

    if page == "Tableau de bord":
        afficher_tableau_de_bord(utilisateur)
    elif page == "Produits":
        afficher_produits(utilisateur["role"])
    elif page == "Gestion du stock":
        afficher_stock(utilisateur)
    elif page == "Ventes":
        afficher_ventes()
    elif page == "Alertes":
        afficher_alertes()
    elif page == "Historique":
        afficher_historique()
    elif page == "Profil":
        afficher_profil(utilisateur)

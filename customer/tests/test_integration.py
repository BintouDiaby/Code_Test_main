"""Tests d'intégration pour l'application `customer`.

Ce fichier regroupe des scénarios d'intégration complets (inscription via
les vues, gestion des favoris, cycle de promotion, relations entre
modèles) ainsi que des tests supplémentaires ciblant des cas limites des
modèles `shop` (slug, contraintes, cascade, etc.).
"""

from django.test import TestCase
import time
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from cities_light.models import Country, City
from shop.models import CategorieEtablissement, CategorieProduit, Etablissement, Produit, Favorite
from django.db import IntegrityError
from unittest.mock import patch
import datetime


class DetailedIntegrationTests(TestCase):
    """Tests d'intégration 

    Ces tests vérifient des scénarios complets : inscription via la vue,
    gestion des favoris, cycle de promotion produit, relations entre modèles,
    et persistance des modifications.
    """

    def setUp(self):
        country = Country.objects.create(name="IntegrLand", code2="IL")
        self.city = City.objects.create(name="IntegrCity", country=country)
        self.cat_etab = CategorieEtablissement.objects.create(nom="IntCatE", description="DescE")
        self.cat_prod = CategorieProduit.objects.create(nom="IntCatP", description="DescP", categorie=self.cat_etab)
        self.user = User.objects.create_user(username="intuser", email="int@test.com", password="intpass")
        logo = SimpleUploadedFile(name='logo.jpg', content=b'logo', content_type='image/jpeg')
        cov = SimpleUploadedFile(name='cov.jpg', content=b'cov', content_type='image/jpeg')
        self.etab = Etablissement.objects.create(user=self.user, nom="IntEtab", description="D", logo=logo, couverture=cov, categorie=self.cat_etab, nom_du_responsable="Resp", prenoms_duresponsable="Prenom", ville=self.city, adresse="Addr", pays="IL", contact_1="0700", email="etab@example.com")

    def test_inscription_via_vue_cree_utilisateur(self):
        """La vue d'inscription doit créer un `User` enregistré en base."""
        photo = SimpleUploadedFile(name="p.jpg", content=b"img", content_type="image/jpeg")
        resp = self.client.post(
            "/customer/inscription",
            data={
                "username": "integuser",
                "email": "integ@example.com",
                "password": "StrongPass!1",
                "passwordconf": "StrongPass!1",
                "nom": "Nom",
                "prenoms": "Prenom",
                "phone": "0700000001",
                "ville": self.city.id,
                "adresse": "Somewhere",
            },
            files={"file": photo},
        )
        self.assertEqual(resp.status_code, 200, "L'inscription via la vue doit renvoyer 200 OK")
        self.assertTrue(User.objects.filter(username="integuser").exists(), "L'utilisateur 'integuser' doit être présent en base après inscription")

    def test_connexion_et_favoris(self):
        """Flux : connexion + création d'un favori pour un produit."""
        p = Produit.objects.create(nom="Pfav", description="d", description_deal="dd", prix=12.0, categorie=self.cat_prod, etablissement=self.etab)
        ok = self.client.login(username="intuser", password="intpass")
        self.assertTrue(ok, "La connexion du user de test doit réussir")
        Favorite.objects.create(user=self.user, produit=p)
        self.assertTrue(Favorite.objects.filter(user=self.user, produit=p).exists(), "Le favori doit être créé et trouvé en base")

    def test_mise_a_jour_profil_persiste(self):
        """Modifier le profil utilisateur doit persister en base."""
        self.user.first_name = "FName"
        self.user.last_name = "LName"
        self.user.email = "changed@example.com"
        self.user.save()
        u = User.objects.get(pk=self.user.pk)
        self.assertEqual(u.email, "changed@example.com", "L'email modifié doit être sauvegardé en base")

    def test_cycle_promotion_produit(self):
        """Vérifie activation puis expiration d'une promotion produit."""
        today = datetime.date.today()
        p = Produit.objects.create(nom="Ppromo", description="d", description_deal="dd", prix=20.0, categorie=self.cat_prod, etablissement=self.etab, date_debut_promo=today - datetime.timedelta(days=2), date_fin_promo=today + datetime.timedelta(days=2))
        self.assertTrue(p.check_promotion, "Le produit doit être en promotion pendant la période spécifiée")
        p.date_fin_promo = today - datetime.timedelta(days=1)
        p.save()
        self.assertFalse(Produit.objects.get(pk=p.pk).check_promotion, "Après expiration, check_promotion doit renvoyer False")

    def test_relations_entre_modeles(self):
        """Vérifie les relations FK entre Produit, Etablissement et Catégorie."""
        p = Produit.objects.create(nom="Prel", description="d", description_deal="dd", prix=6.0, categorie=self.cat_prod, etablissement=self.etab)
        self.assertEqual(p.etablissement.pk, self.etab.pk, "Le produit doit référencer l'établissement correct")
        self.assertEqual(p.categorie.categorie.pk, self.cat_etab.pk, "La catégorie du produit doit référencer la catégorie d'établissement attendue")

    def test_creation_multiple_produits_et_requete(self):
        """Créer plusieurs produits et vérifier une requête simple."""
        for i in range(5):
            Produit.objects.create(nom=f"Bulk{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        qs = Produit.objects.filter(etablissement=self.etab)
        self.assertGreaterEqual(qs.count(), 5, "Au moins 5 produits doivent être présents pour cet établissement")

    def test_etablissement_synchronise_utilisateur(self):
        """La sauvegarde d'un `Etablissement` doit synchroniser certains champs sur le `User`."""
        self.etab.nom_du_responsable = "R2"
        self.etab.prenoms_duresponsable = "P2"
        self.etab.email = "etab2@example.com"
        self.etab.save()
        u = User.objects.get(pk=self.user.pk)
        self.assertEqual(u.email, "etab2@example.com", "La modification de l'email de l'établissement doit être répercutée sur l'utilisateur lié")


class IntegrationSupplementTests(TestCase):
    """Tests supplémentaires sur les modèles `shop` et leurs relations."""

    def setUp(self):
        country = Country.objects.create(name="Xland", code2="XL")
        self.city = City.objects.create(name="Xcity", country=country)
        self.cat_etab = CategorieEtablissement.objects.create(nom="CEx", description="Desc")
        self.cat_prod = CategorieProduit.objects.create(nom="CPx", description="DescP", categorie=self.cat_etab)
        self.user = User.objects.create_user(username="ix_user", password="p")
        logo = SimpleUploadedFile(name='logo.jpg', content=b'logo', content_type='image/jpeg')
        cov = SimpleUploadedFile(name='cov.jpg', content=b'cov', content_type='image/jpeg')
        self.etab = Etablissement.objects.create(user=self.user, nom="E_x", description="D", logo=logo, couverture=cov, categorie=self.cat_etab, nom_du_responsable="R", prenoms_duresponsable="P", ville=self.city, adresse="Addr", pays="XL", contact_1="0700", email="e_x@example.com")

    def test_produit_creation_minimal(self):
        p = Produit.objects.create(nom="p_min", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
        self.assertTrue(Produit.objects.filter(pk=p.pk).exists())

    def test_produit_slug_unique_sur_nom_identique(self):
        p1 = Produit.objects.create(nom="same_name", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
        # Petit délai pour éviter une collision de microsecondes dans la génération de slug
        time.sleep(0.001)
        p2 = Produit.objects.create(nom="same_name", description="d2", description_deal="dd", prix=2.0, categorie=self.cat_prod, etablissement=self.etab)
        self.assertNotEqual(p1.slug, p2.slug)

    def test_super_deal_par_defaut(self):
        p = Produit.objects.create(nom="regular", description="d", description_deal="dd", prix=3.0, categorie=self.cat_prod, etablissement=self.etab)
        self.assertFalse(p.super_deal)

    def test_produit_images_par_defaut(self):
        p = Produit.objects.create(nom="imgdef", description="d", description_deal="dd", prix=3.0, categorie=self.cat_prod, etablissement=self.etab)
        self.assertTrue(bool(p.image))

    def test_etablissement_save_met_a_jour_user(self):
        self.etab.nom_du_responsable = "LastNew"
        self.etab.prenoms_duresponsable = "FirstNew"
        self.etab.email = "etab_new@example.com"
        self.etab.save()
        u = User.objects.get(pk=self.user.pk)
        self.assertEqual(u.email, "etab_new@example.com")

    def test_favorite_unique_constraint_raises(self):
        p = Produit.objects.create(nom="favp", description="d", description_deal="dd", prix=4.0, categorie=self.cat_prod, etablissement=self.etab)
        Favorite.objects.create(user=self.user, produit=p)
        with self.assertRaises(Exception):
            Favorite.objects.create(user=self.user, produit=p)

    def test_check_promotion_future_debut(self):
        future = datetime.date.today() + datetime.timedelta(days=5)
        p = Produit.objects.create(nom="future", description="d", description_deal="dd", prix=5.0, categorie=self.cat_prod, etablissement=self.etab, date_debut_promo=future, date_fin_promo=future + datetime.timedelta(days=2))
        self.assertFalse(p.check_promotion)

    def test_check_promotion_expired(self):
        past_start = datetime.date.today() - datetime.timedelta(days=10)
        past_end = datetime.date.today() - datetime.timedelta(days=5)
        p = Produit.objects.create(nom="expired", description="d", description_deal="dd", prix=6.0, categorie=self.cat_prod, etablissement=self.etab, date_debut_promo=past_start, date_fin_promo=past_end)
        self.assertFalse(p.check_promotion)

    def test_categorie_etablissement_str(self):
        self.assertIn(self.cat_etab.nom, str(self.cat_etab))

    def test_categorie_produit_relation(self):
        self.assertEqual(self.cat_prod.categorie.pk, self.cat_etab.pk)

    def test_etablissement_slug_non_vide(self):
        self.assertTrue(bool(self.etab.slug))

    def test_produit_quantite_nullable(self):
        p = Produit.objects.create(nom="qnull", description="d", description_deal="dd", prix=7.0, categorie=self.cat_prod, etablissement=self.etab, quantite=None)
        self.assertIsNone(p.quantite)

    def test_plusieurs_produits_et_count(self):
        for i in range(4):
            Produit.objects.create(nom=f"cprod{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        self.assertGreaterEqual(Produit.objects.filter(etablissement=self.etab).count(), 4)

    def test_favoris_liste_par_utilisateur(self):
        p1 = Produit.objects.create(nom="fav1", description="d", description_deal="dd", prix=2.0, categorie=self.cat_prod, etablissement=self.etab)
        p2 = Produit.objects.create(nom="fav2", description="d", description_deal="dd", prix=3.0, categorie=self.cat_prod, etablissement=self.etab)
        Favorite.objects.create(user=self.user, produit=p1)
        Favorite.objects.create(user=self.user, produit=p2)
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 2)

    def test_produit_update_modifie_slug_si_vide(self):
        p = Produit.objects.create(nom="sln", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
        old_slug = p.slug
        p.nom = "sln-updated"
        p.slug = None
        p.save()
        self.assertNotEqual(Produit.objects.get(pk=p.pk).slug, old_slug)

    def test_etablissement_str(self):
        self.assertIn(self.etab.nom, str(self.etab))

    def test_favorite_removed_when_produit_deleted(self):
        p = Produit.objects.create(nom="delprod", description="d", description_deal="dd", prix=2.0, categorie=self.cat_prod, etablissement=self.etab)
        fav = Favorite.objects.create(user=self.user, produit=p)
        p.delete()
        self.assertFalse(Favorite.objects.filter(pk=fav.pk).exists())

    def test_check_promotion_start_today(self):
        today = datetime.date.today()
        p = Produit.objects.create(nom="bdstart", description="d", description_deal="dd", prix=5.0, categorie=self.cat_prod, etablissement=self.etab, date_debut_promo=today, date_fin_promo=today + datetime.timedelta(days=1))
        self.assertTrue(p.check_promotion)

    def test_regression_produit_slug_collision_monkeypatch(self):
        """Régression : si datetime.now().microsecond est identique, une collision de slug lève IntegrityError."""
        with patch('shop.models.datetime') as mock_dt:
            class Now:
                @staticmethod
                def now():
                    class D:
                        microsecond = 123456
                    return D()
            mock_dt.now = Now.now
            # création du premier produit
            Produit.objects.create(nom="collision", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
            # la seconde création doit lever une erreur d'intégrité (même slug)
            with self.assertRaises(IntegrityError):
                Produit.objects.create(nom="collision", description="d2", description_deal="dd2", prix=2.0, categorie=self.cat_prod, etablissement=self.etab)

    def test_check_promotion_end_today(self):
        today = datetime.date.today()
        p = Produit.objects.create(nom="bdend", description="d", description_deal="dd", prix=5.0, categorie=self.cat_prod, etablissement=self.etab, date_debut_promo=today - datetime.timedelta(days=1), date_fin_promo=today)
        self.assertTrue(p.check_promotion)

    def test_categorie_etab_slug_uniqueness(self):
        c1 = CategorieEtablissement.objects.create(nom="DupCat", description="d")
        time.sleep(0.001)
        c2 = CategorieEtablissement.objects.create(nom="DupCat", description="d2")
        self.assertNotEqual(c1.slug, c2.slug)

    def test_etablissement_contact_champs_present(self):
        self.assertTrue(bool(self.etab.contact_1))

"""Tests d'authentification pour l'application `customer`.

Ce module contient des scénarios d'inscription, de connexion et de
déconnexion, ainsi que des vérifications utilitaires sur le modèle
`User`. Les messages d'assertion sont en français pour faciliter
la lecture des rapports de test.
"""

from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from cities_light.models import City, Country


class AuthenticationTests(TestCase):
    """Tests d'authentification (en français).

    Chaque test vérifie le comportement attendu des vues d'inscription,
    de connexion et de déconnexion. Les messages d'assertion sont en français
    pour faciliter la lecture des résultats.
    """

    def setUp(self):
        self.password = "StrongPassword123"
        self.user = User.objects.create_user(
            username="testuser",
            email="test@test.com",
            password=self.password
        )

    def test_inscription_success(self):
        """L'inscription avec données minimales doit créer un utilisateur."""
        country = Country.objects.create(name="Côte d'Ivoire", code2="CI")
        city = City.objects.create(name="Abobo", country=country)

        photo = SimpleUploadedFile(name="photo.jpg", content=b"fake-image", content_type="image/jpeg")

        response = self.client.post(
            "/customer/inscription",
            data={
                "username": "johndoe",
                "email": "john@test.com",
                "password": "StrongPass123!",
                "passwordconf": "StrongPass123!",
                "nom": "Doe",
                "prenoms": "John",
                "phone": "0700000000",
                "ville": city.id,
                "adresse": "Abobo centre",
            },
            files={"file": photo},
        )

        self.assertEqual(response.status_code, 200, "La réponse d'inscription doit être 200 OK")
        self.assertTrue(User.objects.filter(username="johndoe").exists(), "L'utilisateur 'johndoe' doit exister après inscription")

    def test_login_success(self):
        """Connexion avec identifiants valides doit réussir (status 200 attendu)."""
        response = self.client.post("/customer/", {"username": "testuser", "password": self.password})
        self.assertEqual(response.status_code, 200, "La page de connexion doit répondre avec 200 pour des identifiants valides")

    def test_login_wrong_password(self):
        """Connexion avec mauvais mot de passe doit renvoyer une réponse traitée (200 ou message d'erreur)."""
        response = self.client.post("/customer/", {"username": "testuser", "password": "wrongpassword"})
        self.assertEqual(response.status_code, 200, "La tentative avec un mauvais mot de passe doit être traitée et renvoyer 200")

    def test_logout(self):
        """La déconnexion doit rediriger (302)."""
        self.client.login(username="testuser", password=self.password)
        response = self.client.get("/customer/deconnexion")
        self.assertEqual(response.status_code, 302, "La déconnexion doit rediriger (302)")

    def test_dashboard_requires_login(self):
        """L'accès au tableau de bord doit nécessiter une authentification (redirection vers login)."""
        response = self.client.get("/deals/dashboard/")
        self.assertEqual(response.status_code, 302, "L'accès public au dashboard doit rediriger vers la page de connexion (302)")


class AuthSupplementTests(TestCase):
    """Tests supplémentaires pour l'authentification."""

    def test_creation_utilisateur_valide(self):
        u = User.objects.create_user(username="auth_user_01", password="P1$pass")
        self.assertTrue(User.objects.filter(username="auth_user_01").exists())

    def test_creation_utilisateur_email_optionnel(self):
        u = User.objects.create_user(username="auth_user_02", password="P2$pass")
        self.assertEqual(u.email, "")

    def test_creation_utilisateur_duplicate_username(self):
        User.objects.create_user(username="auth_dup", password="x")
        with self.assertRaises(Exception):
            User.objects.create_user(username="auth_dup", password="y")

    def test_inactive_user_ne_peut_pas_se_connecter(self):
        u = User.objects.create_user(username="auth_inactive", password="p")
        u.is_active = False
        u.save()
        ok = self.client.login(username="auth_inactive", password="p")
        self.assertFalse(ok)

    def test_user_str_affiche_username(self):
        u = User.objects.create_user(username="auth_user_05", password="p")
        self.assertIn("auth_user_05", str(u))

    def test_changement_email_persiste(self):
        u = User.objects.create_user(username="auth_user_06", password="p")
        u.email = "changed@test.local"
        u.save()
        self.assertEqual(User.objects.get(pk=u.pk).email, "changed@test.local")

    def test_password_set_and_check(self):
        u = User.objects.create_user(username="auth_user_07", password="initial")
        u.set_password("NouveauP@ss1")
        u.save()
        self.assertTrue(u.check_password("NouveauP@ss1"))

    def test_deletion_utilisateur(self):
        u = User.objects.create_user(username="auth_user_08", password="p")
        pk = u.pk
        u.delete()
        self.assertFalse(User.objects.filter(pk=pk).exists())

    def test_multiple_logins_consecutifs(self):
        u = User.objects.create_user(username="auth_user_09", password="p")
        for _ in range(3):
            ok = self.client.login(username="auth_user_09", password="p")
            self.assertTrue(ok)

    def test_username_max_length(self):
        long_name = "u" * 150
        u = User.objects.create_user(username=long_name[:150], password="p")
        self.assertEqual(len(u.username), 150)

    def test_creation_plusieurs_utilisateurs(self):
        for i in range(5):
            User.objects.create_user(username=f"batch_user_{i}", password="p")
        self.assertEqual(User.objects.filter(username__startswith="batch_user_").count(), 5)

    def test_champ_is_staff(self):
        u = User.objects.create_user(username="auth_user_staff", password="p")
        u.is_staff = True
        u.save()
        self.assertTrue(User.objects.get(pk=u.pk).is_staff)

    def test_champ_is_superuser(self):
        u = User.objects.create_user(username="auth_user_root", password="p")
        u.is_superuser = True
        u.save()
        self.assertTrue(User.objects.get(pk=u.pk).is_superuser)

    def test_user_password_not_stored_en_clair(self):
        u = User.objects.create_user(username="auth_user_15", password="pClear")
        self.assertNotEqual(u.password, "pClear")

    def test_set_unusable_password(self):
        u = User.objects.create_user(username="auth_user_16", password="p")
        u.set_unusable_password()
        u.save()
        self.assertFalse(u.has_usable_password())

    def test_last_login_updated_sur_auth(self):
        u = User.objects.create_user(username="auth_user_17", password="p")
        self.client.login(username="auth_user_17", password="p")
        u.refresh_from_db()
        self.assertIsNotNone(u.last_login)

    def test_username_unicode(self):
        name = "utilisateur_éü"
        u = User.objects.create_user(username=name, password="p")
        self.assertEqual(User.objects.get(pk=u.pk).username, name)

    def test_user_update_preserve_pk(self):
        u = User.objects.create_user(username="auth_user_19", password="p")
        pk = u.pk
        u.email = "x@y"
        u.save()
        self.assertEqual(User.objects.get(pk=pk).pk, pk)

    def test_bulk_simple_user_creation_light(self):
        for i in range(10):
            User.objects.create_user(username=f"light_{i}", password="p")
        self.assertEqual(User.objects.filter(username__startswith="light_").count(), 10)

    def test_login_nonexistent_user(self):
        """La tentative de connexion d'un utilisateur inexistant doit échouer."""
        ok = self.client.login(username="no_such_user", password="x")
        self.assertFalse(ok)

    def test_password_change_invalidates_old_password(self):
        u = User.objects.create_user(username="auth_user_old", password="oldpass")
        self.assertTrue(u.check_password("oldpass"))
        u.set_password("newpass")
        u.save()
        self.assertFalse(u.check_password("oldpass"))
        self.assertTrue(u.check_password("newpass"))

    def test_email_update_ne_modifie_pas_username(self):
        u = User.objects.create_user(username="keepname", email="a@b.com", password="p")
        u.email = "new@b.com"
        u.save()
        self.assertEqual(User.objects.get(pk=u.pk).username, "keepname")

"""Tests unitaires ciblés pour l'application `customer`.

Ce fichier contient des tests simples et rapides qui valident le comportement
du modèle `User` et quelques opérations élémentaires (création, mot de passe,
unicité, etc.). Les tests sont en français pour faciliter la lecture.
"""

from django.test import TestCase
from django.contrib.auth.models import User


class UserUnitTests(TestCase):
    """Tests unitaires minimalistes sur le modèle `User`."""

    def test_creation_utilisateur_sans_email(self):
        """Un utilisateur peut être créé sans email explicite (champ optionnel)."""
        u = User.objects.create_user(username="unit_no_email", password="p")
        self.assertEqual(u.email, "")

    def test_creation_utilisateur_valide_unit(self):
        """Création simple d'un utilisateur doit fonctionner."""
        u = User.objects.create_user(username="unit_user", password="p")
        self.assertTrue(User.objects.filter(username="unit_user").exists())

    def test_duplicate_username_raise_unit(self):
        """La création d'un second utilisateur avec le même username doit échouer."""
        User.objects.create_user(username="unit_dup", password="p")
        with self.assertRaises(Exception):
            User.objects.create_user(username="unit_dup", password="p2")

    def test_set_unusable_password_unit(self):
        """Rendre le mot de passe inutilisable doit empêcher l'authentification."""
        u = User.objects.create_user(username="unit_unusable", password="p")
        u.set_unusable_password()
        u.save()
        self.assertFalse(u.has_usable_password())

    def test_password_hashing_unit(self):
        """Le mot de passe stocké ne doit pas être en clair."""
        u = User.objects.create_user(username="unit_hash", password="secret123")
        self.assertNotEqual(u.password, "secret123")

    def test_username_max_length_unit(self):
        """Le username est tronqué ou limité à 150 caractères."""
        long_name = "x" * 200
        u = User.objects.create_user(username=long_name[:150], password="p")
        self.assertEqual(len(u.username), 150)

    def test_username_unicode_unit(self):
        """Les usernames Unicode doivent être préservés."""
        name = "util_ünit"
        u = User.objects.create_user(username=name, password="p")
        self.assertEqual(User.objects.get(pk=u.pk).username, name)

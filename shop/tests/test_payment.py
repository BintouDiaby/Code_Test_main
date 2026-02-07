from django.test import TestCase
from django.contrib.auth.models import User

from customer.models import (
    Customer,
    Commande
)


class PaymentTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="client",
            password="123456"
        )

        self.customer = Customer.objects.create(
            user=self.user,
            adresse="Abobo",
            contact_1="0700000000",
            pays="CI"
        )

        self.commande = Commande.objects.create(
            customer=self.customer,
            prix_total=5000
        )

    # PAY-01
    def test_payment_fields_can_be_saved(self):
        self.commande.transaction_id = "TX123456"
        self.commande.payment_token = "TOKEN123"
        self.commande.payment_url = "https://payment.test"
        self.commande.crypto = "XOF"
        self.commande.save()

        cmd = Commande.objects.get(id=self.commande.id)

        self.assertEqual(cmd.transaction_id, "TX123456")
        self.assertEqual(cmd.payment_token, "TOKEN123")

    # PAY-02
    def test_check_paiement_property(self):
        self.assertTrue(self.commande.check_paiement)

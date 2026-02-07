import json
from django.test import TestCase


class ContactTests(TestCase):

    # CONTACT-01
    def test_send_contact_message_success(self):
        response = self.client.post(
            "/contact/send",
            data=json.dumps({
                "nom": "John Doe",
                "email": "john@test.com",
                "sujet": "Commande",
                "message": "Bonjour je vous contacte"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [200, 201])

    # CONTACT-02
    def test_contact_missing_fields(self):
        response = self.client.post(
            "/contact/send",
            data=json.dumps({
                "email": "john@test.com",
                "message": "Bonjour"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])

    # CONTACT-03
    def test_contact_invalid_email(self):
        response = self.client.post(
            "/contact/send",
            data=json.dumps({
                "nom": "John",
                "email": "invalid-email",
                "sujet": "Test",
                "message": "Hello"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])

    # CONTACT-04
    def test_contact_wrong_method(self):
        response = self.client.get("/contact/send")

        self.assertIn(response.status_code, [400, 405])

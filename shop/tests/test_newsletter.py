import json
from django.test import TestCase


class NewsletterTests(TestCase):

    # NEWS-01
    def test_subscribe_newsletter(self):
        response = self.client.post(
            "/newsletter/subscribe",
            data=json.dumps({
                "email": "client@test.com"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [200, 201])

    # NEWS-02
    def test_subscribe_duplicate_email(self):
        self.client.post(
            "/newsletter/subscribe",
            data=json.dumps({"email": "client@test.com"}),
            content_type="application/json"
        )

        response = self.client.post(
            "/newsletter/subscribe",
            data=json.dumps({"email": "client@test.com"}),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [200, 400, 409])

    # NEWS-03
    def test_invalid_email_newsletter(self):
        response = self.client.post(
            "/newsletter/subscribe",
            data=json.dumps({"email": "invalid-email"}),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])

    # NEWS-04
    def test_unsubscribe_newsletter(self):
        self.client.post(
            "/newsletter/subscribe",
            data=json.dumps({"email": "client@test.com"}),
            content_type="application/json"
        )

        response = self.client.post(
            "/newsletter/unsubscribe",
            data=json.dumps({"email": "client@test.com"}),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [200, 204])


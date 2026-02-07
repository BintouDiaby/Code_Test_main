"""Minimal stub of the `s_d_k` module from `cinetpay_sdk`.

It defines a `Cinetpay` class with a no-op interface so the project
can import it during migrations and tests when the real SDK isn't available.
"""

class Cinetpay:
    def __init__(self, *args, **kwargs):
        self.config = {}

    def __getattr__(self, name):
        def _stub(*a, **k):
            return None
        return _stub

# factory_boy ships py.typed but re-exports its declarations without __all__.
# pyright: reportPrivateImportUsage=false
"""Model factories for tests (TR-35, technical addendum A41): each builds a saved row with what the
model needs, so a test names only what it is about. Only the factories tests use are kept; add one
with the first test that needs it. Accounts are made through `User.objects.create_user`, as the
application makes them, so each has its address and its access group."""

import factory

from apps.accounts.models import Guardianship, User

PASSWORD = "pw-Testing-123"  # noqa: S105  (a test password, the one the tests already use)


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    first_name = factory.Sequence(lambda n: f"Quinn{n}")
    last_name = "Vale"
    email = factory.Sequence(lambda n: f"member{n}@example.org")
    groups = ("member",)

    @classmethod
    def _create(cls, model_class, *args, email="", groups=(), **kwargs):
        return model_class.objects.create_user(email, PASSWORD, groups=list(groups), **kwargs)


class GuardianshipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Guardianship

    minor = factory.SubFactory(UserFactory, under_18=True)
    guardian = factory.SubFactory(UserFactory)

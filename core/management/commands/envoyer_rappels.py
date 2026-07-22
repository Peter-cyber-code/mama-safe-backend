from django.core.management.base import BaseCommand
from core.services_rappels import envoyer_messages_educatifs, envoyer_rappels_rendezvous


class Command(BaseCommand):
    help = "Envoie les messages éducatifs et rappels de rendez-vous en attente"

    def handle(self, *args, **options):
        self.stdout.write("Vérification des messages éducatifs...")
        messages = envoyer_messages_educatifs()
        self.stdout.write(f"{len(messages)} message(s) éducatif(s) envoyé(s).")

        self.stdout.write("Vérification des rappels de rendez-vous...")
        rappels = envoyer_rappels_rendezvous()
        self.stdout.write(f"{len(rappels)} rappel(s) de rendez-vous envoyé(s).")
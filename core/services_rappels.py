from datetime import timedelta
from django.utils import timezone
from .models import Patiente, MessageEducatif, MessageEnvoye, RendezVous
from .notifications import envoyer_sms


def envoyer_messages_educatifs():
    """
    Pour chaque patiente, envoie les messages éducatifs correspondant
    à sa semaine de grossesse actuelle, s'ils n'ont pas déjà été envoyés.
    """
    envoyes = []
    patientes = Patiente.objects.all()

    for patiente in patientes:
        messages = MessageEducatif.objects.filter(
            semaine_grossesse_cible=patiente.semaine_grossesse
        )
        for message in messages:
            deja_envoye = MessageEnvoye.objects.filter(
                patiente=patiente, message=message
            ).exists()

            if not deja_envoye:
                envoyer_sms(patiente.contact_urgence or "numéro inconnu", message.contenu)
                MessageEnvoye.objects.create(patiente=patiente, message=message)
                envoyes.append((patiente.nom, message.contenu))

    return envoyes


def envoyer_rappels_rendezvous(jours_avant=2):
    """
    Envoie un rappel SMS pour tout rendez-vous prévu dans les X jours,
    s'il n'a pas déjà été envoyé.
    """
    envoyes = []
    maintenant = timezone.now()
    limite = maintenant + timedelta(days=jours_avant)

    rendezvous_proches = RendezVous.objects.filter(
        date__gte=maintenant,
        date__lte=limite,
        rappel_envoye=False
    )

    for rdv in rendezvous_proches:
        contenu = f"Rappel : vous avez un rendez-vous ({rdv.type_consultation}) le {rdv.date.strftime('%d/%m/%Y à %H:%M')}."
        envoyer_sms(rdv.patiente.contact_urgence or "numéro inconnu", contenu)
        rdv.rappel_envoye = True
        rdv.save()
        envoyes.append((rdv.patiente.nom, contenu))

    return envoyes
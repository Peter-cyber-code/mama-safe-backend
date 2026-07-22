from datetime import timedelta
from django.utils import timezone
from .models import Alerte, Mesure

SEUILS = {
    'temperature': {'min': 36.0, 'max': 38.0},
    'frequence_cardiaque': {'min': 60, 'max': 100},
}

DELAI_ANTI_DOUBLON = timedelta(minutes=5)  # pas de 2 alertes du même type en moins de 5 min
NB_MESURES_INACTIVITE = 3  # nombre de mesures consécutives sans mouvement avant alerte


def alerte_recente_existe(patiente, type_alerte):
    """Vérifie si une alerte du même type existe déjà récemment pour cette patiente."""
    seuil_temps = timezone.now() - DELAI_ANTI_DOUBLON
    return Alerte.objects.filter(
        patiente=patiente,
        type_alerte=type_alerte,
        timestamp__gte=seuil_temps
    ).exists()


def creer_alerte_si_nouvelle(mesure, type_alerte, niveau):
    """Crée l'alerte seulement si aucune alerte identique n'est déjà récente."""
    if not alerte_recente_existe(mesure.patiente, type_alerte):
        return Alerte.objects.create(
            patiente=mesure.patiente,
            mesure=mesure,
            type_alerte=type_alerte,
            niveau=niveau,
        )
    return None


def verifier_seuils(mesure):
    alertes_creees = []

    # --- Température ---
    if mesure.temperature > SEUILS['temperature']['max']:
        niveau = 'critique' if mesure.temperature > 39 else 'moyenne'
        alerte = creer_alerte_si_nouvelle(mesure, 'Fièvre', niveau)
        if alerte:
            alertes_creees.append(alerte)

    elif mesure.temperature < SEUILS['temperature']['min']:
        alerte = creer_alerte_si_nouvelle(mesure, 'Température basse', 'moyenne')
        if alerte:
            alertes_creees.append(alerte)

    # --- Fréquence cardiaque ---
    if mesure.frequence_cardiaque > SEUILS['frequence_cardiaque']['max']:
        niveau = 'critique' if mesure.frequence_cardiaque > 120 else 'moyenne'
        alerte = creer_alerte_si_nouvelle(mesure, 'Tachycardie', niveau)
        if alerte:
            alertes_creees.append(alerte)

    elif mesure.frequence_cardiaque < SEUILS['frequence_cardiaque']['min']:
        alerte = creer_alerte_si_nouvelle(mesure, 'Bradycardie', 'moyenne')
        if alerte:
            alertes_creees.append(alerte)

    # --- Mouvement : seulement si inactivité PROLONGÉE (plusieurs mesures d'affilée) ---
    if mesure.mouvement is False:
        dernieres_mesures = Mesure.objects.filter(
            patiente=mesure.patiente
        ).order_by('-timestamp')[:NB_MESURES_INACTIVITE]

        toutes_inactives = (
            len(dernieres_mesures) == NB_MESURES_INACTIVITE
            and all(m.mouvement is False for m in dernieres_mesures)
        )

        if toutes_inactives:
            alerte = creer_alerte_si_nouvelle(mesure, 'Inactivité prolongée', 'faible')
            if alerte:
                alertes_creees.append(alerte)

    return alertes_creees
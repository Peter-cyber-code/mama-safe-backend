from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Medecin, Patiente, Mesure, Alerte, RendezVous, MessageEducatif
from .serializers import (
    PatienteSerializer, MesureSerializer, AlerteSerializer,
    RendezVousSerializer, MessageEducatifSerializer
)
from .logique_alertes import verifier_seuils  # on créera ce fichier à l'étape 3.4
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout




class PatienteViewSet(viewsets.ModelViewSet):
    queryset = Patiente.objects.all()
    serializer_class = PatienteSerializer

    @action(detail=True, methods=['get'])
    def mesures(self, request, pk=None):
        patiente = self.get_object()
        mesures = patiente.mesures.all().order_by('-timestamp')
        serializer = MesureSerializer(mesures, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def rendezvous(self, request, pk=None):
        patiente = self.get_object()
        rdvs = patiente.rendezvous.all().order_by('date')
        serializer = RendezVousSerializer(rdvs, many=True)
        return Response(serializer.data)


class MesureViewSet(viewsets.ModelViewSet):
    queryset = Mesure.objects.all()
    serializer_class = MesureSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mesure = serializer.save()

        # Vérification des seuils juste après l'enregistrement
        verifier_seuils(mesure)

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AlerteViewSet(viewsets.ModelViewSet):
    queryset = Alerte.objects.all().order_by('-timestamp')
    serializer_class = AlerteSerializer


class RendezVousViewSet(viewsets.ModelViewSet):
    queryset = RendezVous.objects.all()
    serializer_class = RendezVousSerializer

from .models import MessageEnvoye
class MessageEducatifViewSet(viewsets.ModelViewSet):
    queryset = MessageEducatif.objects.all()
    serializer_class = MessageEducatifSerializer
    @action(detail=False, methods=['get'])
    def recus_par_patiente(self, request):
        patiente_id = request.query_params.get('patiente_id')
        envoyes = MessageEnvoye.objects.filter(patiente_id=patiente_id).select_related('message').order_by('-date_envoi')
        data = [
            {
                'id': e.message.id,
                'contenu': e.message.contenu,
                'semaine_grossesse_cible': e.message.semaine_grossesse_cible,
                'date_envoi': e.date_envoi,
            }
            for e in envoyes
        ]
        return Response(data)



from django.shortcuts import redirect, render, get_object_or_404
from .models import Patiente, Alerte, Mesure

from datetime import timedelta
from django.utils import timezone

@login_required
def dashboard(request):
    medecin_id = request.GET.get('medecin')
    if medecin_id:
        patientes = Patiente.objects.filter(medecin_id=medecin_id)
    else:
        patientes = Patiente.objects.all()

    alertes_actives = Alerte.objects.filter(traitee=False, patiente__in=patientes).order_by('-timestamp')
    medecins = Medecin.objects.all()
    messages_non_lus = Message.objects.filter(expediteur='patiente', lu=False).select_related('patiente').order_by('-timestamp')

    rdv_proches = RendezVous.objects.filter(
        patiente__in=patientes,
        date__gte=timezone.now(),
        date__lte=timezone.now() + timedelta(days=10)
    ).select_related('patiente').order_by('date')

    context = {
        'patientes': patientes,
        'alertes_actives': alertes_actives,
        'nombre_alertes': alertes_actives.count(),
        'messages_non_lus': messages_non_lus,  # CORRIGÉ (le "s" manquant)
        'nombre_messages_non_lus': messages_non_lus.count(),
        'medecins': medecins,
        'medecin_selectionne': int(medecin_id) if medecin_id else None,
        'rdv_proches': rdv_proches,  # AJOUTÉ
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def detail_patiente(request, patiente_id):
    patiente = get_object_or_404(Patiente, id=patiente_id)
    mesures = patiente.mesures.all().order_by('-timestamp')[:20]
    alertes = patiente.alertes.all().order_by('-timestamp')
    messages_educatifs = patiente.messages_envoyes.all().select_related('message').order_by('-date_envoi')  # AJOUTÉ
    context = {
        'patiente': patiente,
        'mesures': mesures,
        'alertes': alertes,
        'messages_educatifs': messages_educatifs,  # AJOUTÉ
    }
    return render(request, 'core/detail_patiente.html', context)


def marquer_alerte_traitee(request, alerte_id):
    alerte = get_object_or_404(Alerte, id=alerte_id)
    alerte.traitee = True
    alerte.save()
    return render(request, 'core/dashboard.html', {
        'patientes': Patiente.objects.all(),
        'alertes_actives': Alerte.objects.filter(traitee=False).order_by('-timestamp'),
    })


from .models import Message
from .serializers import MessageSerializer

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer

    @action(detail=False, methods=['get'])
    def par_patiente(self, request):
        patiente_id = request.query_params.get('patiente_id')
        messages = Message.objects.filter(patiente_id=patiente_id).order_by('timestamp')
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)
    
@login_required
def messagerie_patiente(request, patiente_id):
    patiente = get_object_or_404(Patiente, id=patiente_id)
    messages = patiente.messages.all().order_by('timestamp')

    if request.method == 'POST':
        contenu = request.POST.get('contenu')
        if contenu:
            Message.objects.create(
                patiente=patiente,
                expediteur='soignant',
                contenu=contenu
            )
        return redirect('messagerie_patiente', patiente_id=patiente.id)

    # Marquer les messages de la patiente comme lus
    messages.filter(expediteur='patiente', lu=False).update(lu=True)

    context = {'patiente': patiente, 'messages': messages}
    return render(request, 'core/messagerie.html', context)


def basculer_haut_risque(request, patiente_id):
    patiente = get_object_or_404(Patiente, id=patiente_id)
    patiente.haut_risque = not patiente.haut_risque
    patiente.save()
    return redirect('detail_patiente', patiente_id=patiente.id)


from rest_framework.decorators import api_view
from rest_framework.response import Response as DRFResponse

@api_view(['POST'])
def login_patiente(request):
    telephone = request.data.get('telephone')
    code_pin = request.data.get('code_pin')

    try:
        patiente = Patiente.objects.get(telephone=telephone, code_pin=code_pin)
        return DRFResponse({
            'success': True,
            'patiente_id': patiente.id,
            'nom': patiente.nom,
        })
    except Patiente.DoesNotExist:
        return DRFResponse({'success': False, 'message': 'Numéro ou code incorrect.'}, status=401)
    


from .models import Medecin
from .serializers import MedecinSerializer

class MedecinViewSet(viewsets.ModelViewSet):
    queryset = Medecin.objects.all()
    serializer_class = MedecinSerializer

    @action(detail=True, methods=['get'])
    def patientes(self, request, pk=None):
        medecin = self.get_object()
        patientes = medecin.patientes.all()
        from .serializers import PatienteSerializer
        serializer = PatienteSerializer(patientes, many=True)
        return Response(serializer.data)


def connexion_soignant(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        print(f"DEBUG - username reçu: '{username}' | password reçu: '{password}'")  # AJOUTÉ
        user = authenticate(request, username=username, password=password)
        print(f"DEBUG - user trouvé: {user}")
        if user:
            login(request, user)
            return redirect('dashboard')
        return render(request, 'core/connexion.html', {'erreur': 'Identifiants incorrects.'})
    return render(request, 'core/connexion.html')


def deconnexion_soignant(request):
    logout(request)
    return redirect('connexion_soignant')


@login_required
def ajouter_patiente(request):
    medecins = Medecin.objects.all()

    if request.method == 'POST':
        Patiente.objects.create(
            nom=request.POST.get('nom'),
            telephone=request.POST.get('telephone'),
            code_pin=request.POST.get('code_pin'),
            age=request.POST.get('age'),
            semaine_grossesse=request.POST.get('semaine_grossesse'),
            centre_sante=request.POST.get('centre_sante'),
            contact_urgence=request.POST.get('contact_urgence'),
            medecin_id=request.POST.get('medecin') or None,
        )
        return redirect('dashboard')

    return render(request, 'core/ajouter_patiente.html', {'medecins': medecins})


@login_required
def ajouter_rendezvous(request, patiente_id):
    patiente = get_object_or_404(Patiente, id=patiente_id)

    if request.method == 'POST':
        date_str = request.POST.get('date')
        heure_str = request.POST.get('heure')
        type_consultation = request.POST.get('type_consultation')

        from datetime import datetime
        from django.utils import timezone as django_timezone

        date_complete = datetime.strptime(f"{date_str} {heure_str}", "%Y-%m-%d %H:%M")
        date_complete = django_timezone.make_aware(date_complete)

        RendezVous.objects.create(
            patiente=patiente,
            date=date_complete,
            type_consultation=type_consultation
        )
        return redirect('detail_patiente', patiente_id=patiente.id)

    return render(request, 'core/ajouter_rendezvous.html', {'patiente': patiente})


@login_required
def modifier_rendezvous(request, rdv_id):
    rdv = get_object_or_404(RendezVous, id=rdv_id)

    if request.method == 'POST':
        from datetime import datetime
        from django.utils import timezone as django_timezone

        date_str = request.POST.get('date')
        heure_str = request.POST.get('heure')
        date_complete = datetime.strptime(f"{date_str} {heure_str}", "%Y-%m-%d %H:%M")
        rdv.date = django_timezone.make_aware(date_complete)
        rdv.type_consultation = request.POST.get('type_consultation')
        rdv.rappel_envoye = False  # on réactive le rappel si la date change
        rdv.save()
        return redirect('detail_patiente', patiente_id=rdv.patiente.id)

    return render(request, 'core/modifier_rendezvous.html', {'rdv': rdv})


@login_required
def supprimer_rendezvous(request, rdv_id):
    rdv = get_object_or_404(RendezVous, id=rdv_id)
    patiente_id = rdv.patiente.id
    rdv.delete()
    return redirect('detail_patiente', patiente_id=patiente_id)



@login_required
def modifier_patiente(request, patiente_id):
    patiente = get_object_or_404(Patiente, id=patiente_id)
    medecins = Medecin.objects.all()

    if request.method == 'POST':
        patiente.nom = request.POST.get('nom')
        patiente.telephone = request.POST.get('telephone')
        patiente.code_pin = request.POST.get('code_pin')
        patiente.age = request.POST.get('age')
        patiente.semaine_grossesse = request.POST.get('semaine_grossesse')
        patiente.centre_sante = request.POST.get('centre_sante')
        patiente.contact_urgence = request.POST.get('contact_urgence')
        patiente.medecin_id = request.POST.get('medecin') or None
        patiente.save()
        return redirect('detail_patiente', patiente_id=patiente.id)

    return render(request, 'core/modifier_patiente.html', {'patiente': patiente, 'medecins': medecins})

@login_required
def supprimer_patiente(request, patiente_id):
    patiente = get_object_or_404(Patiente, id=patiente_id)
    patiente.delete()
    return redirect('dashboard')



@api_view(['POST'])
def login_ussd(request):
    code_pin = request.data.get('code_pin')
    try:
        patiente = Patiente.objects.get(code_pin=code_pin)
        return DRFResponse({
            'success': True,
            'patiente_id': patiente.id,
            'nom': patiente.nom,
        })
    except Patiente.DoesNotExist:
        return DRFResponse({'success': False, 'message': 'Code PIN incorrect.'}, status=401)
    except Patiente.MultipleObjectsReturned:
        patiente = Patiente.objects.filter(code_pin=code_pin).first()
        return DRFResponse({'success': True, 'patiente_id': patiente.id, 'nom': patiente.nom})
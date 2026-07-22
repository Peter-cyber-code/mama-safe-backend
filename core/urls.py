from rest_framework.routers import DefaultRouter
from .views import (
    MedecinViewSet, PatienteViewSet, MesureViewSet, AlerteViewSet,
    RendezVousViewSet, MessageEducatifViewSet, ajouter_patiente, ajouter_rendezvous, connexion_soignant, dashboard, deconnexion_soignant, detail_patiente, login_patiente, login_ussd, marquer_alerte_traitee, MessageViewSet, messagerie_patiente, basculer_haut_risque, modifier_patiente, modifier_rendezvous, supprimer_patiente, supprimer_rendezvous
)
from django.urls import path

router = DefaultRouter()
router.register(r'patientes', PatienteViewSet)
router.register(r'mesures', MesureViewSet)
router.register(r'alertes', AlerteViewSet)
router.register(r'rendezvous', RendezVousViewSet)
router.register(r'messages-educatifs', MessageEducatifViewSet)
router.register(r'messages', MessageViewSet)
router.register(r'medecins', MedecinViewSet)

urlpatterns = router.urls + [
    path('dashboard/', dashboard, name='dashboard'),
    path('dashboard/patiente/<int:patiente_id>/', detail_patiente, name='detail_patiente'),
    path('dashboard/alerte/<int:alerte_id>/traiter/', marquer_alerte_traitee, name='marquer_alerte_traitee'),
    path('dashboard/patiente/<int:patiente_id>/messages/', messagerie_patiente, name='messagerie_patiente'),
    path('dashboard/patiente/<int:patiente_id>/haut-risque/', basculer_haut_risque, name='basculer_haut_risque'),
    path('login-patiente/', login_patiente, name='login_patiente'),
    path('connexion/', connexion_soignant, name='connexion_soignant'),
    path('deconnexion/', deconnexion_soignant, name='deconnexion_soignant'),
    path('dashboard/ajouter-patiente/', ajouter_patiente, name='ajouter_patiente'),
    path('dashboard/patiente/<int:patiente_id>/ajouter-rendezvous/', ajouter_rendezvous, name='ajouter_rendezvous'),
    path('dashboard/rendezvous/<int:rdv_id>/modifier/', modifier_rendezvous, name='modifier_rendezvous'),
    path('dashboard/rendezvous/<int:rdv_id>/supprimer/', supprimer_rendezvous, name='supprimer_rendezvous'),
    path('dashboard/patiente/<int:patiente_id>/modifier/', modifier_patiente, name='modifier_patiente'),
    path('dashboard/patiente/<int:patiente_id>/supprimer/', supprimer_patiente, name='supprimer_patiente'),
    path('login-ussd/', login_ussd, name='login_ussd'),
]
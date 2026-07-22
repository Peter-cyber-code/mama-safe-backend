from rest_framework import serializers
from .models import Medecin, Patiente, Mesure, Alerte, RendezVous, MessageEducatif, Message

class PatienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patiente
        fields = '__all__'

class MesureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mesure
        fields = '__all__'

class AlerteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alerte
        fields = '__all__'

class RendezVousSerializer(serializers.ModelSerializer):
    class Meta:
        model = RendezVous
        fields = '__all__'

class MessageEducatifSerializer(serializers.ModelSerializer):
    class Meta:
        model = MessageEducatif
        fields = '__all__'

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'


class MedecinSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medecin
        fields = '__all__'
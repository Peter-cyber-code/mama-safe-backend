from django.db import models


from django.contrib.auth.models import User

class Medecin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)  # AJOUTÉ
    nom = models.CharField(max_length=100)
    specialite = models.CharField(max_length=100, default="Sage-femme")
    centre_sante = models.CharField(max_length=150, blank=True)
    telephone = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"Dr. {self.nom} ({self.specialite})"
class Patiente(models.Model):
    nom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=100)
    code_pin = models.CharField(max_length=10, default="0000")
    age = models.IntegerField()
    semaine_grossesse = models.IntegerField()
    centre_sante = models.CharField(max_length=150, blank=True)
    contact_urgence = models.CharField(max_length=50, blank=True)
    haut_risque = models.BooleanField(default=False)
    medecin = models.ForeignKey(Medecin, on_delete=models.SET_NULL, null=True, blank=True, related_name='patientes')

    def __str__(self):
        return self.nom
    

class Mesure(models.Model):
    patiente = models.ForeignKey(Patiente, on_delete=models.CASCADE, related_name = 'mesures')
    temperature = models.FloatField()
    frequence_cardiaque = models.IntegerField()
    mouvement = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patiente.nom} - {self.timestamp}"
    

class Alerte(models.Model):
    NIVEAU_CHOICES = [
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('critique', 'Critique'),
    ]
    patiente = models.ForeignKey(Patiente, on_delete=models.CASCADE, related_name='alertes')
    mesure = models.ForeignKey(Mesure, on_delete=models.CASCADE, null=True, blank=True)
    type_alerte = models.CharField(max_length=100)
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES, default='moyenne')
    timestamp = models.DateTimeField(auto_now_add=True)
    traitee = models.BooleanField(default=False)

    def __str__(self):
        return f"Alerte {self.type_alerte} - {self.patiente.nom}"
    
class RendezVous(models.Model):
    patiente = models.ForeignKey(Patiente, on_delete=models.CASCADE, related_name='rendezvous')
    date = models.DateTimeField()
    type_consultation = models.CharField(max_length=150)
    rappel_envoye = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.patiente.nom} - {self.date}"
    

class MessageEducatif(models.Model):
    semaine_grossesse_cible = models.IntegerField()
    contenu = models.TextField()
    canal = models.CharField(max_length=50, default='app')

    def __str__(self):
        return f"Semaine {self.semaine_grossesse_cible} - {self.contenu[:30]}"
    

class MessageEnvoye(models.Model):
    """Trace les messages déjà envoyés pour éviter les doublons"""
    patiente = models.ForeignKey(Patiente, on_delete=models.CASCADE, related_name='messages_envoyes')
    message = models.ForeignKey(MessageEducatif, on_delete=models.CASCADE)
    date_envoi = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('patiente', 'message')  # empêche le même message d'être renvoyé à la même patiente


class Message(models.Model):
    EXPEDITEUR_CHOICES = [
        ('patiente', 'Patiente'),
        ('soignant', 'Soignant'),
    ]
    patiente = models.ForeignKey(Patiente, on_delete=models.CASCADE, related_name='messages')
    expediteur = models.CharField(max_length=20, choices=EXPEDITEUR_CHOICES)
    contenu = models.TextField()
    urgent = models.BooleanField(default=False)
    lu = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.expediteur} → {self.patiente.nom} : {self.contenu[:30]}"
    



from django.db import models

class Participante(models.Model):
    nome = models.CharField(max_length=100)

    def __str__(self):
        return self.nome

class Restricao(models.Model):
    participante = models.ForeignKey(Participante, on_delete=models.CASCADE)
    data_inicio = models.DateField()
    data_fim = models.DateField()

    def __str__(self):
        return f"{self.participante.nome} ({self.data_inicio} a {self.data_fim})"

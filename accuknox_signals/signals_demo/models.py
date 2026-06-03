from django.db import models


class MyModel(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "signals_demo"

    def __str__(self):
        return self.name


class RelatedModel(models.Model):
    note = models.CharField(max_length=200)

    class Meta:
        app_label = "signals_demo"

    def __str__(self):
        return self.note

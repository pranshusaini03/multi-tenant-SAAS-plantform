from django.db import models


class Companies(models.Model):
    name = models.CharField(max_length=100)
    industry = models.CharField(max_length=100,null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return self.name
# Create your models here.

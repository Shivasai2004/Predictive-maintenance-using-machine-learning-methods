from django.db import models

# Create your models here.
class registeruser(models.Model):
    name=models.CharField(max_length=50)
    username=models.CharField(max_length=50)
    password=models.CharField(max_length=50)
    conformpassword=models.CharField(max_length=50)
    phoneno=models.CharField(max_length=50)
    email=models.CharField(max_length=50)
    address=models.CharField(max_length=50)
    status=models.CharField(max_length=12,default="waiting")

    def __str__(self):
        return self.name   
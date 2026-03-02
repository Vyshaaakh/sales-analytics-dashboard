from django.db import models
from django.contrib.auth.models import User

class Sale(models.Model):
    product_name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    quantity = models.IntegerField()
    price = models.FloatField()
    date = models.DateField()    
    added_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return self.product_name
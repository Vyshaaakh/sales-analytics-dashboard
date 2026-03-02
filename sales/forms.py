from django import forms
from .models import Sale

class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['product_name', 'category', 'quantity', 'price', 'date']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'})
 }
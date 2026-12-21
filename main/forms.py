from django import forms


class SubscriberForm(forms.Form):
    email = forms.EmailField()
    agreement = forms.BooleanField(required=True)

from django import forms
from .models import CallbackRequest


from django import forms
from .models import CallbackRequest


class ContactForm(forms.ModelForm):
    class Meta:
        model = CallbackRequest

        fields = [
            'name',
            'email',
            'phone',
            'company',
            'message',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Имя',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'E-mail',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Телефон',
            }),
            'company': forms.TextInput(attrs={
                'placeholder': 'Компания',
            }),
            'message': forms.Textarea(attrs={
                'placeholder': 'Сообщение',
                'rows': 5,
            }),
        }
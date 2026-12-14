from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
class registrationform(forms.Form):
    username = forms.CharField(max_length=50,required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(required=True,widget=forms.PasswordInput())
    def save(self):
        user = User(username = self.cleaned_data["username"], email = self.cleaned_data["email"])
        user.set_password(self.cleaned_data ['password'])
        user.save()
        return user
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username = username).exists():
            raise ValidationError('Такое имя пользователя уже занято')
        return username
    def clean_email(self):
            email = self.cleaned_data.get('email')
            if User.objects.filter(email = email).exists():
                raise ValidationError('Пользователь с такой почтой уже зарегистрирован')
            return email
class loginform(forms.Form):
    username = forms.CharField(max_length=50,required=True)
    password = forms.CharField(required=True,widget=forms.PasswordInput())
class orderform(forms.Form):
    name = forms.CharField(max_length=50,required=True)
    email = forms.EmailField(required=True)
    address = forms.CharField(max_length=200,required=True,widget=forms.Textarea)
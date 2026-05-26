from django.forms import ModelForm
from django import forms 
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['first_name', 'email', 'username', 'password1', 'password2'] 
        labels = {'first_name':'Name'}

    
    def __init__(self, *args, **kwargs):
        super(CustomUserCreationForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

class ProfileForm(ModelForm):
    class Meta:
        model = Profile
        fields = ['name', 'election_id', 'email']
        labels = {'election_id': 'Election ID'}
    
    def __init__(self, *args, **kwargs):
        super(ProfileForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class ReceiptForm(ModelForm):
    class Meta:
        model = Profile
        fields = ['receipt']
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(ReceiptForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})


class AdminForm(ModelForm):
    class Meta:
        model = Profile
        fields = ['name', 'election_id', 'email', 'is_admin']
        labels = {'election_id': 'Election ID', 'is_admin': 'Can manage elections'}
    
    def __init__(self, *args, **kwargs):
        super(AdminForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})


class AcceptForm(ModelForm):
    class Meta:
        model = Profile
        fields = ['accept', 'decline']
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(AcceptForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

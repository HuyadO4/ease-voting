from django.forms import ModelForm
from django import forms
from .models import VotingItem, VicePresident, Secgen, AsstSecgen, FinSec, Social, Treasurer, Welfare, Pro, Provost, Elect

class VotingItemForm(ModelForm):
    class Meta:
        model = VotingItem
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(VotingItemForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class VicePresidentForm(ModelForm):
    class Meta:
        model = VicePresident
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(VicePresidentForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})

class SecgenForm(ModelForm):
    class Meta:
        model = Secgen
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(SecgenForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class AsstSecgenForm(ModelForm):
    class Meta:
        model = AsstSecgen
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(AsstSecgenForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class FinsecForm(ModelForm):
    class Meta:
        model = FinSec
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(FinsecForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class SocialForm(ModelForm):
    class Meta:
        model = Social
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(SocialForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class TreasurerForm(ModelForm):
    class Meta:
        model = Treasurer
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(TreasurerForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class WelfareForm(ModelForm):
    class Meta:
        model = Welfare
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(WelfareForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class ProForm(ModelForm):
    class Meta:
        model = Pro
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(ProForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})

class ProvostForm(ModelForm):
    class Meta:
        model = Provost
        fields = '__all__'
        #widgets = {
            #'tags' : forms.CheckboxSelectMultiple(),
            #}
    
    def __init__(self, *args, **kwargs):
        super(ProvostForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})


class ElectForm(ModelForm):
    class Meta:
        model = Elect
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super(ElectForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

        #self.fields['title'].widget.attrs.update({'class': 'input'})
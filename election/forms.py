from django.forms import ModelForm
from django import forms
from . models import *
from import_export.forms import ImportForm, ConfirmImportForm, ExportForm
from import_export import resources, fields, widgets
from import_export.formats import base_formats
from import_export.formats.base_formats import CSV


# Accreditation Forms
class ElectionForm(ModelForm):
    class Meta:
        model = Election
        fields = [
            'name_of_election',
            'description',
            'voting_instructions',
            'start_datetime',
            'end_datetime',
            'status',
            'result_visibility',
        ]
        labels = {'name_of_election': 'Election name'}
        widgets = {
            'start_datetime': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_datetime': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


    def __init__(self, *args, **kwargs):
        super(ElectionForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_datetime')
        end = cleaned_data.get('end_datetime')
        status = cleaned_data.get('status')
        if start and end and end <= start:
            raise forms.ValidationError("Election end time must be after the start time.")
        if status == Election.STATUS_ACTIVE and (not start or not end):
            raise forms.ValidationError("Set start and end times before making an election active.")
        return cleaned_data


class ElectionItemForm(ModelForm):
    class Meta:
        model = ElectionItem
        fields = ['position']
        labels = {'position': 'Position name'}

    def __init__(self, *args, **kwargs):
        super(ElectionItemForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})


class ChooseForm(ModelForm):
    class Meta:
        model = Choose
        fields = ['name', 'bio', 'photo']
        labels = {'name': 'Candidate name'}

    def __init__(self, *args, **kwargs):
        super(ChooseForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})


class ManualVoterForm(ModelForm):
    class Meta:
        model = Accredated
        fields = ['name', 'email', 'phone', 'election_id']
        labels = {'election_id': 'Voter identifier'}

    def __init__(self, *args, election=None, **kwargs):
        self.election = election
        super().__init__(*args, **kwargs)
        for _, field in self.fields.items():
            field.widget.attrs.update({'class': 'input'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            return email.strip().lower()
        return email

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        election_id = cleaned_data.get('election_id')

        if self.election and election_id:
            duplicate = Accredated.objects.filter(
                owner=self.election,
                election_id__iexact=election_id,
            )
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise forms.ValidationError("A voter with this identifier already exists for this election.")

        if self.election and email:
            duplicate_email = Accredated.objects.filter(owner=self.election, email__iexact=email)
            if self.instance.pk:
                duplicate_email = duplicate_email.exclude(pk=self.instance.pk)
            if duplicate_email.exists():
                raise forms.ValidationError("A voter with this email already exists for this election.")

        return cleaned_data


class AccreditationResource(resources.ModelResource):
    def before_import(self, dataset, **kwargs):
        self.election = kwargs.get('election')
        if self.election is None:
            raise ValueError("No election provided for import")
        print(f"Election set to: {self.election.id}")

    def before_import_row(self, row, row_number=None, **kwargs):
        if not hasattr(self, 'election') or self.election is None:
            raise ValueError("No election set before importing row")

        # 🔥 Normalize keys (removes spaces, handles casing)
        cleaned_row = {key.strip(): value for key, value in row.items()}

        # 🔥 Map correctly
        row['name'] = cleaned_row.get('Name') or cleaned_row.get('name')
        row['email'] = cleaned_row.get('Email') or cleaned_row.get('email')
        row['phone'] = cleaned_row.get('Phone') or cleaned_row.get('phone') or ''
        row['election_id'] = (
            cleaned_row.get('Election_id')
            or cleaned_row.get('election_id')
            or cleaned_row.get('Identifier')
            or cleaned_row.get('identifier')
            or cleaned_row.get('Matric_number')
            or cleaned_row.get('matric_number')
        )

        if not row['name'] or not row['election_id']:
            raise ValueError("Each voter row must include name and election_id/identifier.")

        if Accredated.objects.filter(owner=self.election, election_id__iexact=row['election_id']).exists():
            raise ValueError(f"Duplicate voter identifier for this election: {row['election_id']}")

        # 🔥 Assign owner
        row['owner'] = self.election.id
    class Meta:
        model = Accredated

    def get_title(self):
        return self.Meta.model._meta.verbose_name

from django import forms
from .models import Accredated


class AccreditationForm(forms.ModelForm):
    import_file = forms.FileField()
    format = forms.ChoiceField(choices=[], required=False)

    class Meta:
        model = Accredated
        fields = '__all__'
        exclude = ['owner', 'name', 'election_id']

    def __init__(self, *args, resources=None, import_formats=None, **kwargs):
        super(AccreditationForm, self).__init__(*args, **kwargs)

        for _, field in self.fields.items():
            field.widget.attrs.update({'class': 'input'})

        # Only initialize if provided
        if resources:
            self._init_resources(resources)

        if import_formats:
            self._init_formats(import_formats)

    def _init_resources(self, resources):
        if len(resources) == 1:
            self.fields["import_file"].widget.attrs["readonly"] = True

        if len(resources) > 1:
            resource_choices = []
            for i, resource_class in enumerate(resources):
                resource = resource_class()
                resource_choices.append((i, resource.get_title()))
            self.fields["import_format"].choices = resource_choices

    def _init_formats(self, formats):
        choices = [(str(i), format_class().get_title()) for i, format_class in enumerate(formats)]

        if len(formats) == 1:
            field = self.fields["format"]
            field.initial = 0
            field.widget.attrs["readonly"] = True
        else:
            choices.insert(0, ("", "---"))

        self.fields["format"].choices = choices

class AccreditationResourceEmail(resources.ModelResource):
    def before_import(self, dataset, **kwargs):
        self.election = kwargs.get('election')
        if self.election is None:
            raise ValueError("No election provided for import")
        print(f"Election set to: {self.election.id}")

    def before_import_row(self, row, row_number=None, **kwargs):
        if not hasattr(self, 'election') or self.election is None:
            raise ValueError("No election set before importing row")
        cleaned_row = {key.strip(): value for key, value in row.items()}
        email = cleaned_row.get('Email') or cleaned_row.get('email')
        if not email:
            raise ValueError("Each email row must include email.")
        row['email'] = str(email).strip().lower()
        if AccredatedEmail.objects.filter(owner=self.election, email__iexact=row['email']).exists():
            raise ValueError(f"Duplicate email for this election: {row['email']}")
        row['owner'] = self.election.id  # Set the owner field in the row
    class Meta:
        model = AccredatedEmail

    def get_title(self):
        return self.Meta.model._meta.verbose_name


from django import forms
from import_export.forms import ImportForm, ConfirmImportForm, ExportForm
from import_export.formats.base_formats import CSV


class AccreditationFormEmail(forms.ModelForm):
    import_file = forms.FileField()
    format = forms.ChoiceField(choices=[], required=False)

    class Meta:
        model = AccredatedEmail
        fields = '__all__'
        exclude =['owner', 'email']

    def __init__(self, resources, import_formats, *args, **kwargs):
        super(AccreditationFormEmail, self).__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({'class': 'input'})

        self._init_resources(resources)
        self._init_formats(import_formats)

    def _init_resources(self, resources):
        if not resources:
            raise ValueError("no defined resources")
        if len(resources) == 1:
            self.fields["import_file"].widget.attrs["readonly"] = True
        if len(resources) > 1:
            resource_choices = []
            for i, resource_class in enumerate(resources):
                resource = resource_class()  # Instantiate the resource
                resource_choices.append((i, resource.get_title()))
            self.fields["import_format"].choices = resource_choices

    def _init_formats(self, formats):
        if not formats:
            raise ValueError("invalid formats list")

        choices = [(str(i), format_class().get_title()) for i, format_class in enumerate(formats)]
        if len(formats) == 1:
            field = self.fields["format"]
            field.value = formats[0]().get_title()  # Instantiate the format
            field.initial = 0
            field.widget.attrs["readonly"] = True
        if len(formats) > 1:
            choices.insert(0, ("", "---"))

        self.fields["format"].choices = choices


# Free Forms

class FreeElectionForm(ModelForm):
    class Meta:
        model = FreeElection
        fields = ['name_of_election']
        labels = {'name_of_election': 'Election name'}


    def __init__(self, *args, **kwargs):
        super(FreeElectionForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})


class FreeElectionItemForm(ModelForm):
    class Meta:
        model = FreeElectionItem
        fields = ['position']
        labels = {'position': 'Position name'}

    def __init__(self, *args, **kwargs):
        super(FreeElectionItemForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})


class FreeChooseForm(ModelForm):
    class Meta:
        model = FreeChoose
        fields = ['name']
        labels = {'name': 'Candidate name'}

    def __init__(self, *args, **kwargs):
        super(FreeChooseForm, self).__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({'class':'input'})



class CodeVerificationForm(forms.Form):
    code = forms.CharField(
        label="Verification Code",
        max_length=10,
        widget=forms.TextInput(attrs={
            'class': 'input',
            'placeholder': 'Enter the code sent to your email'
        })
    )

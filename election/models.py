from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid
import secrets
from user.models import Profile

# Create your models here.



# Accredited Elections

class Election(models.Model):
    STATUS_DRAFT = 'draft'
    STATUS_SCHEDULED = 'scheduled'
    STATUS_ACTIVE = 'active'
    STATUS_CLOSED = 'closed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_DRAFT, 'Draft'),
        (STATUS_SCHEDULED, 'Scheduled'),
        (STATUS_ACTIVE, 'Active'),
        (STATUS_CLOSED, 'Closed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    RESULTS_AFTER_CLOSE = 'after_close'
    RESULTS_LIVE = 'live'
    RESULTS_PRIVATE = 'private'
    RESULT_VISIBILITY_CHOICES = [
        (RESULTS_AFTER_CLOSE, 'Show after election closes'),
        (RESULTS_LIVE, 'Show live results'),
        (RESULTS_PRIVATE, 'Organizer only'),
    ]

    name_of_election = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(blank=True, default='')
    voting_instructions = models.TextField(blank=True, default='')
    start_datetime = models.DateTimeField(null=True, blank=True)
    end_datetime = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    result_visibility = models.CharField(
        max_length=20,
        choices=RESULT_VISIBILITY_CHOICES,
        default=RESULTS_AFTER_CLOSE,
    )
    owner = models.ForeignKey(Profile, null=True, blank=False, on_delete=models.SET_NULL)
    created = models.DateTimeField(default=timezone.now)
    updated = models.DateTimeField(auto_now=True)
    
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)

    def __str__(self):
        return self.name_of_election

    @property
    def is_within_voting_window(self):
        now = timezone.now()
        if self.start_datetime and now < self.start_datetime:
            return False
        if self.end_datetime and now > self.end_datetime:
            return False
        return True

    @property
    def can_accept_votes(self):
        return self.status == self.STATUS_ACTIVE and self.is_within_voting_window

    @property
    def results_are_visible(self):
        if self.result_visibility == self.RESULTS_LIVE:
            return True
        if self.result_visibility == self.RESULTS_PRIVATE:
            return False
        return self.status == self.STATUS_CLOSED



class ElectionItem(models.Model):
    election = models.ForeignKey('Election', on_delete=models.CASCADE, null=True, related_name='election_items')
    position = models.CharField(max_length=200, null=True, blank=False)
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    
    def __str__(self):
        return self.position


class Choose(models.Model):
    owner = models.ForeignKey(ElectionItem, on_delete=models.CASCADE, null=True, related_name='choose')
    name = models.CharField(max_length=200, null=True, blank=False)
    bio = models.TextField(blank=True, default='')
    photo = models.ImageField(null=True, blank=True, upload_to='candidates/')
    created = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(Choose, on_delete=models.CASCADE, null=True, blank=False)

    class Meta:
        unique_together = [
            ['user', 'item']
        ]
    
    def __str__(self):
        return self.user.username


class Accredated(models.Model):
    owner = models.ForeignKey(Election, on_delete=models.CASCADE, null=True, related_name='accredated')
    name = models.CharField(max_length=200, null=True, blank=False)
    email = models.EmailField(max_length=254, null=True, blank=True)
    phone = models.CharField(max_length=50, blank=True, default='')
    election_id = models.CharField(max_length=200, null=True, blank=False)
    has_voted = models.BooleanField(default=False)
    voted_at = models.DateTimeField(null=True, blank=True)
    receipt_code = models.CharField(max_length=32, null=True, blank=True, unique=True)
    created = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return str(self.name)




class AccredatedEmail(models.Model):
    owner = models.ForeignKey(Election, on_delete=models.CASCADE, null=True, related_name='accredated_email')
    email = models.CharField(max_length=200, null=True, blank=False)
   

    

    def __str__(self):
        return str(self.email)


class ImportedEmail(models.Model):
    owner = models.ForeignKey(Election, on_delete=models.CASCADE, null=True, related_name='imported_email')
    email = models.ForeignKey(AccredatedEmail, on_delete=models.CASCADE, null=True, related_name='accredated_emails')
    code = models.CharField(max_length=10, unique=True, null=True, blank=True)  # Store unique code here
    has_voted = models.BooleanField(default=False)
    voted_at = models.DateTimeField(null=True, blank=True)
    receipt_code = models.CharField(max_length=32, null=True, blank=True, unique=True)
    created = models.DateTimeField(default=timezone.now)

    

    def __str__(self):
        return str(self.email)


class Ballot(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='ballots')
    candidate = models.ForeignKey(Choose, on_delete=models.CASCADE, related_name='ballots')
    receipt_code = models.CharField(max_length=32, unique=True, editable=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def save(self, *args, **kwargs):
        if not self.receipt_code:
            self.receipt_code = secrets.token_urlsafe(16)[:32]
            while Ballot.objects.filter(receipt_code=self.receipt_code).exists():
                self.receipt_code = secrets.token_urlsafe(16)[:32]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Ballot for {self.election}"


class AuditLog(models.Model):
    ACTION_ELECTION_CREATED = 'election_created'
    ACTION_ELECTION_UPDATED = 'election_updated'
    ACTION_ELECTION_STATUS_CHANGED = 'election_status_changed'
    ACTION_CANDIDATE_ADDED = 'candidate_added'
    ACTION_VOTER_IMPORTED = 'voter_imported'
    ACTION_EMAIL_IMPORTED = 'email_imported'
    ACTION_CODE_SENT = 'code_sent'
    ACTION_VOTE_SUBMITTED = 'vote_submitted'
    ACTION_RESULTS_VIEWED = 'results_viewed'
    ACTION_RESULTS_EXPORTED = 'results_exported'
    ACTION_CHOICES = [
        (ACTION_ELECTION_CREATED, 'Election created'),
        (ACTION_ELECTION_UPDATED, 'Election updated'),
        (ACTION_ELECTION_STATUS_CHANGED, 'Election status changed'),
        (ACTION_CANDIDATE_ADDED, 'Candidate added'),
        (ACTION_VOTER_IMPORTED, 'Voter imported'),
        (ACTION_EMAIL_IMPORTED, 'Verification email imported'),
        (ACTION_CODE_SENT, 'Voting code sent'),
        (ACTION_VOTE_SUBMITTED, 'Vote submitted'),
        (ACTION_RESULTS_VIEWED, 'Results viewed'),
        (ACTION_RESULTS_EXPORTED, 'Results exported'),
    ]

    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='audit_logs')
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField(blank=True, default='')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f"{self.get_action_display()} - {self.election}"




class FreeElection(models.Model):
    name_of_election = models.CharField(max_length=200, null=True, blank=False)
    created = models.DateTimeField(auto_now_add=True)
    
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)

    def __str__(self):
        return self.name_of_election





class FreeElectionItem(models.Model):
    election = models.ForeignKey('FreeElection', on_delete=models.CASCADE, null=True, related_name='freeElection_items')
    position = models.CharField(max_length=200, null=True, blank=False)
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    
    def __str__(self):
        return self.position


class FreeChoose(models.Model):
    owner = models.ForeignKey(FreeElectionItem, on_delete=models.CASCADE, null=True, related_name='freechoose')
    name = models.CharField(max_length=200, null=True, blank=False)

    def __str__(self):
        return self.name


class FreeVote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    item = models.ForeignKey(Choose, on_delete=models.CASCADE, null=True, blank=False)

    class Meta:
        unique_together = [
            ['user', 'item']
        ]
    
    def __str__(self):
        return self.user.username


from django.db.models.signals import post_save
from django.dispatch import receiver
import random
import string

@receiver(post_save, sender=AccredatedEmail)
def create_imported_email(sender, instance, created, **kwargs):
    if created:
        code = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        while ImportedEmail.objects.filter(code=code).exists():
            code = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
        ImportedEmail.objects.create(owner=instance.owner, email=instance, code=code)

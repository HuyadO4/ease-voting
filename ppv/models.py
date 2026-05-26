import uuid
from django.db import models
from django.contrib.auth.models import User
from user.models import Profile


class PaidElection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    name = models.CharField(max_length=200)
    owner = models.ForeignKey(Profile, on_delete=models.CASCADE)

    amount_per_vote = models.PositiveIntegerField()

    # Payment (Paystack Subaccount)
    subaccount_code = models.CharField(max_length=100, blank=True, null=True)

    # Owner payout details
    bank_code = models.CharField(max_length=10)
    account_number = models.CharField(max_length=20)


    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Position(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    election = models.ForeignKey(
        PaidElection,
        on_delete=models.CASCADE,
        related_name='positions'
    )

    title = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.title} ({self.election.name})"


class Candidate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    position = models.ForeignKey(
        Position,
        on_delete=models.CASCADE,
        related_name='candidates'
    )

    name = models.CharField(max_length=200)

    def total_votes(self):
        return sum(v.votes for v in self.votes.all())

    def __str__(self):
        return self.name


class PaidVote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    votes = models.PositiveIntegerField(default=1)

    created = models.DateTimeField(auto_now_add=True)
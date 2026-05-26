from django.db import models
from django.contrib.auth.models import User
import uuid

# Create your models here.




class VotingItem(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class Secgen(models.Model):
    title = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class VicePresident(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class AsstSecgen(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class FinSec(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class Social(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class Treasurer(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title


class Welfare(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title  


class Pro(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title    


class Provost(models.Model):
    title = models.CharField(max_length=200, null=True, blank=False)
    description = models.TextField(null=True, blank=False)
    faculty = models.CharField(max_length=200, blank=False, null=True)
    level = models.IntegerField(blank=False, null=True)
    department = models.CharField(max_length=200, blank=False, null=True)
    
    def __str__(self):
        return self.title                  

#class Vote(models.Model):
#    user = models.ForeignKey(User, on_delete=models.CASCADE)
#    item = models.ForeignKey(VotingItem, on_delete=models.CASCADE, null=True, blank=False)
#    sec = models.ForeignKey(Secgen, on_delete=models.CASCADE, null=True, blank=False)
#    vice = models.ForeignKey(VicePresident, on_delete=models.CASCADE, null=True, blank=False)
#    asst = models.ForeignKey(AsstSecgen, on_delete=models.CASCADE, null=True, blank=False)
#    fin = models.ForeignKey(FinSec, on_delete=models.CASCADE, null=True, blank=False)
#    social = models.ForeignKey(Social, on_delete=models.CASCADE, null=True, blank=False)
#    treasurer = models.ForeignKey(Treasurer, on_delete=models.CASCADE, null=True, blank=False)
#    wel = models.ForeignKey(Welfare, on_delete=models.CASCADE, null=True, blank=False)
#    pro = models.ForeignKey(Pro, on_delete=models.CASCADE, null=True, blank=False)
#    prov = models.ForeignKey(Provost, on_delete=models.CASCADE, null=True, blank=False)
    
#    class Meta:
#        unique_together = [
#            ['user', 'item'], ['user', 'vice'], ['user', 'sec'], ['user', 'asst'], ['user', 'fin'], 
#            ['user', 'social'], ['user', 'treasurer'], ['user', 'wel'], ['user', 'pro'], ['user', 'prov']
#        ]
    
#    def __str__(self):
#        return self.user.username


class Elect(models.Model):
    ELECTION = [
        ('NASS', 'NASS'),
        ('SOCIAL SCIENCE', 'SOCIAL SCIENCE'),
        ('ART', 'ART'),
        ('HEALTH', 'HEALTH'),
        ('LAW', 'LAW'),
    ]

    election_type = models.CharField(max_length=20, choices=ELECTION, default='None')


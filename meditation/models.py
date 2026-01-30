from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

class Meditation(models.Model):
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    duration = models.CharField(max_length=20, default="10 min")
    image_url = models.URLField()
    audio_url = models.URLField()

    def __str__(self):
        return self.title

class OTPCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        return self.created_at >= timezone.now() - datetime.timedelta(minutes=5)
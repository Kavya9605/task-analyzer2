from django.db import models

from django.db import models

class Task(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    difficulty = models.IntegerField(default=1)  # 1-10 scale
    duration = models.IntegerField(default=1)    # minutes
    urgency = models.IntegerField(default=1)     # 1-10 scale
    importance = models.IntegerField(default=1)  # 1-10 scale
    score = models.FloatField(default=0)

    def __str__(self):
        return self.title

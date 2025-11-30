from django.contrib import admin

# Register your models here.
from django.contrib import admin
# If you have a Task model, register it. If not, this file can remain minimal.
try:
    from .models import Task
    admin.site.register(Task)
except Exception:
    # models.py may not define Task in your current setup; ignore if not present
    pass

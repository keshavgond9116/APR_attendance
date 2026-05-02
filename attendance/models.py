from django.db import models
from accounts.models import User
from django.utils import timezone

class Attendance(models.Model):
    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(default=timezone.now)
    time_in = models.TimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Present')
    
    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date', '-time_in']
        
    def __str__(self):
        return f"{self.user.username} - {self.date} - {self.status}"

from decimal import Decimal
from django.db import models
from sites_app.models import Site


class Worker(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15, blank=True)
    daily_wage = models.DecimalField(max_digits=8, decimal_places=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('half', 'Half day'),
        ('absent', 'Absent'),
    ]
    WAGE_FACTOR = {'present': Decimal('1'), 'half': Decimal('0.5'), 'absent': Decimal('0')}

    worker = models.ForeignKey(Worker, on_delete=models.CASCADE, related_name='attendances')
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')

    class Meta:
        unique_together = ('worker', 'date')

    @property
    def wage(self):
        return self.worker.daily_wage * self.WAGE_FACTOR[self.status]

    def __str__(self):
        return f"{self.worker.name} - {self.date} - {self.status}"
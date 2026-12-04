from django.db import models
from sites_app.models import Site


class Supplier(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.name


class MaterialPurchase(models.Model):
    UNIT_CHOICES = [
        ('bag', 'Bag'),
        ('kg', 'Kg'),
        ('ton', 'Ton'),
        ('cft', 'Cubic feet'),
        ('piece', 'Piece'),
        ('load', 'Truck load'),
    ]

    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='purchases')
    supplier = models.ForeignKey('Supplier', on_delete=models.PROTECT, related_name='purchases')
    item = models.CharField(max_length=100)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    date = models.DateField()

    @property
    def total(self):
        return self.quantity * self.rate

    @property
    def due(self):
        return self.total - self.amount_paid

    def __str__(self):
        return f"{self.item} - {self.site.name}"
class Meta:
        ordering = ['-date', '-pk']
from django.db import models
from decimal import Decimal 

class Site(models.Model):
    STATUS_CHOICES = [
        ('active','ACTIVE'),
        ('complete','COMPLETE'),
        ('on_hold','ON HOLD'),
    ]

    name = models.CharField(max_length = 50)
    client_name = models.CharField(max_length = 50)
    location = models.CharField(max_length = 100,blank = True)
    contract_value = models.DecimalField(max_digits= 12 , decimal_places = 2)
    budget = models.DecimalField(max_digits = 12,decimal_places =2)
    start_date = models.DateField()
    status = models.CharField(max_length=30, choices = STATUS_CHOICES,default='Active')

    def __str__(self):
        return self.name
    
    @property
    def expense_total(self):
        return sum((e.amount for e in self.expenses.all()), Decimal('0'))

    @property
    def labour_cost(self):
        return sum((a.wage for a in self.attendances.all()), Decimal('0'))

    @property
    def materials_cost(self):
        return sum((p.total for p in self.purchases.all()), Decimal('0'))

    @property
    def materials_due(self):
        return sum((p.due for p in self.purchases.all()), Decimal('0'))

    @property
    def total_spent(self):
        return self.expense_total + self.labour_cost + self.materials_cost

    @property
    def received(self):
        return sum((p.amount for p in self.payments.all()), Decimal('0'))

    @property
    def budget_used_percent(self):
        if not self.budget:
            return 0
        return min(int(self.total_spent / self.budget * 100), 100)

    @property
    def budget_status(self):
        if self.total_spent > self.budget:
            return 'over'
        if self.total_spent >= self.budget * Decimal('0.9'):
            return 'near'
        return 'ok'
    
class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('material','MATERIAL'),
        ('labour','LABOUR'),
        ('transport','TRANSPORT'),
        ('other','OTHER'),
    ]

    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='expenses')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()

class Payment(models.Model):
    MODE_CHOICES = [
        ('cash', 'Cash'),
        ('upi', 'UPI'),
        ('bank', 'Bank transfer'),
        ('cheque', 'Cheque'),
    ]
        
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    mode = models.CharField(max_length=10, choices=MODE_CHOICES, default='cash')
    note = models.CharField(max_length=200, blank=True)  

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.site.name} - {self.description}"

class Invoice(models.Model):
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='invoices')
    date = models.DateField()
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ['-date', '-pk']

    @property
    def number(self):
        return f"INV-{self.pk:04d}"

    def __str__(self):
        return f"{self.number} - {self.site.name}"
    
class Meta:
    ordering = ['-date', '-pk']
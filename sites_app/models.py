from django.db import models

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


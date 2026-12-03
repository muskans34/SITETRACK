from django.shortcuts import render , get_object_or_404 , redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Site
from .forms import ExpenseForm,PaymentForm
from decimal import Decimal

@login_required
def site_list(request):
    sites = Site.objects.all()
    return render(request,'sites_app/site_list.html',{'sites': sites})

@login_required
def site_detail(request, pk):
    site = get_object_or_404(Site, pk=pk)
    expenses = site.expenses.order_by('-date')
    expense_total = expenses.aggregate(total=Sum('amount'))['total'] or 0

    attendances = list(site.attendances.select_related('worker'))
    labour_cost = sum(a.wage for a in attendances)

    summary = {}
    for a in attendances:
        row = summary.setdefault(
            a.worker_id,
            {'worker': a.worker, 'days': Decimal('0'), 'earned': Decimal('0')},
        )
        row['days'] += a.WAGE_FACTOR[a.status]
        row['earned'] += a.wage
    labour_summary = sorted(summary.values(), key=lambda r: r['earned'], reverse=True)

    purchases = list(site.purchases.select_related('supplier').order_by('-date'))
    materials_cost = sum(p.total for p in purchases)
    materials_due = sum(p.due for p in purchases)

    total_spent = expense_total + labour_cost + materials_cost
    payments = site.payments.order_by('-date')
    received = payments.aggregate(total=Sum('amount'))['total'] or 0
    client_owes = site.contract_value - received
    margin = site.contract_value - total_spent
    context = {
        'site': site,
        'expenses': expenses,
        'expense_total': expense_total,
        'labour_cost': labour_cost,
        'labour_summary': labour_summary,
        'purchases': purchases,
        'materials_cost': materials_cost,
        'materials_due': materials_due,
        'total_spent': total_spent,
        'remaining': site.budget - total_spent,
        'payments': payments,
        'received': received,
        'client_owes': client_owes,
        'margin': margin,
        
    }
    return render(request, 'sites_app/site_detail.html', context)

@login_required
def add_expense(request, pk):
    site = get_object_or_404(Site, pk=pk)
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.site = site
            expense.save()
            return redirect('site_detail', pk=site.pk)
    else:
        form = ExpenseForm()
    return render(request, 'sites_app/expense_form.html', {'form': form, 'site': site})

@login_required
def add_payment(request, pk):
    site = get_object_or_404(Site, pk=pk)
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.site = site
            payment.save()
            return redirect('site_detail', pk=site.pk)
    else:
        form = PaymentForm()
    return render(request, 'sites_app/payment_form.html', {'form': form, 'site': site})

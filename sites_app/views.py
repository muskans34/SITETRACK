from django.shortcuts import render , get_object_or_404 , redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Site
from .forms import ExpenseForm,PaymentForm
from decimal import Decimal
from django.conf import settings
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from .forms import ExpenseForm, PaymentForm, InvoiceForm
from .models import Site, Invoice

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
        'invoices': site.invoices.all(),
        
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


@login_required
def dashboard(request):
    sites = list(
        Site.objects.prefetch_related(
            'expenses', 'attendances__worker', 'purchases', 'payments'
        )
    )
    labour = sum((s.labour_cost for s in sites), Decimal('0'))
    materials = sum((s.materials_cost for s in sites), Decimal('0'))
    other = sum((s.expense_total for s in sites), Decimal('0'))

    context = {
        'sites': sites,
        'active_count': sum(1 for s in sites if s.status == 'active'),
        'total_received': sum((s.received for s in sites), Decimal('0')),
        'total_spent': labour + materials + other,
        'total_due': sum((s.materials_due for s in sites), Decimal('0')),
        'cost_data': [float(labour), float(materials), float(other)],
    }
    return render(request, 'sites_app/dashboard.html', context)


@login_required
def add_invoice(request, pk):
    site = get_object_or_404(Site, pk=pk)
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.site = site
            invoice.save()
            return redirect('site_detail', pk=site.pk)
    else:
        form = InvoiceForm()
    return render(request, 'sites_app/invoice_form.html', {'form': form, 'site': site})


@login_required
def invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related('site'), pk=pk)
    site = invoice.site
    received = site.received
    html = get_template('sites_app/invoice_pdf.html').render({
        'invoice': invoice,
        'site': site,
        'received': received,
        'balance': site.contract_value - received,
        'company_name': settings.COMPANY_NAME,
    })
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="{invoice.number}.pdf"'
    result = pisa.CreatePDF(html, dest=response)
    if result.err:
        return HttpResponse('Could not generate the PDF', status=500)
    return response
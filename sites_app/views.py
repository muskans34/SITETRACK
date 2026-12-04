from django.shortcuts import render , get_object_or_404 , redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Site,Invoice
from .forms import ExpenseForm,PaymentForm,InvoiceForm
from decimal import Decimal
from django.conf import settings
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa 
from .helpers import add_for_site

@login_required
def site_list(request):
    sites = Site.objects.all()
    return render(request,'sites_app/site_list.html',{'sites': sites})

@login_required
def site_detail(request, pk):
    site = get_object_or_404(
        Site.objects.prefetch_related(
            'expenses', 'attendances__worker', 'purchases__supplier', 'payments', 'invoices'
        ),
        pk=pk,
    )

    summary = {}
    for a in site.attendances.all():
        row = summary.setdefault(
            a.worker_id,
            {'worker': a.worker, 'days': Decimal('0'), 'earned': Decimal('0')},
        )
        row['days'] += a.WAGE_FACTOR[a.status]
        row['earned'] += a.wage

    context = {
        'site': site,
        'expenses': site.expenses.all(),
        'purchases': site.purchases.all(),
        'payments': site.payments.all(),
        'invoices': site.invoices.all(),
        'labour_summary': sorted(summary.values(), key=lambda r: r['earned'], reverse=True),
        'remaining': site.budget - site.total_spent,
        'client_owes': site.contract_value - site.received,
        'margin': site.contract_value - site.total_spent,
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
    return add_for_site(request, pk, ExpenseForm, 'Add expense', 'expenses')
    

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
    return add_for_site(request, pk, PaymentForm, 'Record payment', 'payments')
    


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
    return add_for_site(request, pk, InvoiceForm, 'Create invoice', 'invoices')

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
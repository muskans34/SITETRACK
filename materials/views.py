from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.shortcuts import render, get_object_or_404, redirect
from sites_app.models import Site
from .forms import PurchaseForm
from .models import Supplier
from sites_app.helpers import add_for_site


@login_required
def add_purchase(request, site_pk):
    site = get_object_or_404(Site, pk=site_pk)
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        if form.is_valid():
            purchase = form.save(commit=False)
            purchase.site = site
            purchase.save()
            return redirect('site_detail', pk=site.pk)
    else:
        form = PurchaseForm()
    return add_for_site(request, site_pk, PurchaseForm, 'Add purchase', 'materials')


@login_required
def supplier_dues(request):
    total_expr = ExpressionWrapper(
        F('purchases__quantity') * F('purchases__rate'),
        output_field=DecimalField(max_digits=14, decimal_places=2),
    )
    suppliers = Supplier.objects.annotate(
        total=Sum(total_expr),
        paid=Sum('purchases__amount_paid'),
    ).filter(total__isnull=False)

    rows = [
        {'supplier': s, 'total': s.total, 'paid': s.paid, 'due': s.total - s.paid}
        for s in suppliers
    ]
    rows.sort(key=lambda r: r['due'], reverse=True)
    grand_due = sum((r['due'] for r in rows), Decimal('0'))

    return render(request, 'materials/supplier_dues.html', {'rows': rows, 'grand_due': grand_due})
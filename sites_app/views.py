from django.shortcuts import render , get_object_or_404 , redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Site
from .forms import ExpenseForm

@login_required
def site_list(request):
    sites = Site.objects.all()
    return render(request,'sites_app/site_list.html',{'sites': sites})

@login_required
def site_detail(request, pk):
    site = get_object_or_404(Site, pk=pk)
    expenses = site.expenses.order_by('-date')
    expense_total = expenses.aggregate(total=Sum('amount'))['total'] or 0
    labour_cost = sum(a.wage for a in site.attendances.select_related('worker'))
    total_spent = expense_total + labour_cost
    context = {
        'site': site,
        'expenses': expenses,
        'expense_total': expense_total,
        'labour_cost': labour_cost,
        'total_spent': total_spent,
        'remaining': site.budget - total_spent,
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



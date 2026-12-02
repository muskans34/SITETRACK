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
    expenses = site.expense.order_by('-date')
    total_spent = expenses.aggregate(total=Sum('amount'))['total'] or 0
    context = {
        'site': site,
        'expenses': expenses,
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



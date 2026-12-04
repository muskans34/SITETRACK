from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from .models import Site


def add_for_site(request, pk, form_class, title, tab):
    """Shared logic for forms that create a record attached to a site."""
    site = get_object_or_404(Site, pk=pk)
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.site = site
            obj.save()
            return redirect(f"{reverse('site_detail', args=[site.pk])}#{tab}")
    else:
        form = form_class()
    return render(request, 'sites_app/form_page.html', {'form': form, 'site': site, 'title': title})
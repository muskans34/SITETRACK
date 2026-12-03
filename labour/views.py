from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from sites_app.models import Site
from .models import Worker, Attendance


@login_required
def mark_attendance(request, site_pk):
    site = get_object_or_404(Site, pk=site_pk)

    date_str = request.GET.get('date') or request.POST.get('date')
    try:
        selected_date = date.fromisoformat(date_str) if date_str else date.today()
    except ValueError:
        selected_date = date.today()

    workers = Worker.objects.filter(is_active=True)

    if request.method == 'POST':
        valid_statuses = dict(Attendance.STATUS_CHOICES)
        for worker in workers:
            status = request.POST.get(f'status_{worker.pk}')
            if status in valid_statuses:
                Attendance.objects.update_or_create(
                    worker=worker,
                    date=selected_date,
                    defaults={'site': site, 'status': status},
                )
        messages.success(request, 'Attendance saved')
        return redirect(f"{request.path}?date={selected_date.isoformat()}")

    existing = {
        a.worker_id: a.status
        for a in Attendance.objects.filter(date=selected_date)
    }
    rows = [{'worker': w, 'status': existing.get(w.pk, 'present')} for w in workers]

    return render(request, 'labour/attendance_form.html', {
        'site': site,
        'rows': rows,
        'selected_date': selected_date,
        'status_choices': Attendance.STATUS_CHOICES,
    })
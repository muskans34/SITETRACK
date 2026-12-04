from datetime import date
from decimal import Decimal

import pytest
from django.db import IntegrityError
from django.urls import reverse

from labour.models import Worker, Attendance
from materials.models import Supplier, MaterialPurchase
from .models import Site, Expense, Payment

D = date(2026, 1, 1)


@pytest.fixture
def site(db):
    return Site.objects.create(
        name='Test site',
        client_name='Client',
        contract_value=Decimal('1000000'),
        budget=Decimal('800000'),
        start_date=D,
    )


def make_worker(daily_wage='1000'):
    return Worker.objects.create(name='Worker', daily_wage=Decimal(daily_wage))


def make_purchase(site, quantity='50', rate='380', paid='10000'):
    supplier = Supplier.objects.create(name='Supplier')
    return MaterialPurchase.objects.create(
        site=site, supplier=supplier, item='cement', quantity=Decimal(quantity),
        unit='bag', rate=Decimal(rate), amount_paid=Decimal(paid), date=D,
    )


def test_attendance_wage_for_full_half_and_absent(site):
    worker = make_worker()
    full = Attendance.objects.create(worker=worker, site=site, date=date(2026, 1, 1), status='present')
    half = Attendance.objects.create(worker=worker, site=site, date=date(2026, 1, 2), status='half')
    absent = Attendance.objects.create(worker=worker, site=site, date=date(2026, 1, 3), status='absent')
    assert full.wage == Decimal('1000')
    assert half.wage == Decimal('500')
    assert absent.wage == Decimal('0')


def test_worker_cannot_have_two_records_on_same_day(site):
    worker = make_worker()
    Attendance.objects.create(worker=worker, site=site, date=D, status='present')
    with pytest.raises(IntegrityError):
        Attendance.objects.create(worker=worker, site=site, date=D, status='half')


def test_purchase_total_and_due(site):
    purchase = make_purchase(site)
    assert purchase.total == Decimal('19000')
    assert purchase.due == Decimal('9000')


def test_site_total_spent_combines_labour_materials_and_expenses(site):
    worker = make_worker()
    Attendance.objects.create(worker=worker, site=site, date=date(2026, 1, 1), status='present')
    Attendance.objects.create(worker=worker, site=site, date=date(2026, 1, 2), status='half')
    make_purchase(site)
    Expense.objects.create(site=site, category='other', description='misc', amount=Decimal('500'), date=D)
    assert site.labour_cost == Decimal('1500')
    assert site.materials_cost == Decimal('19000')
    assert site.total_spent == Decimal('21000')


def test_site_received_sums_payments(site):
    Payment.objects.create(site=site, amount=Decimal('300000'), date=D, mode='upi')
    Payment.objects.create(site=site, amount=Decimal('200000'), date=D, mode='cash')
    assert site.received == Decimal('500000')


def test_budget_status_moves_from_ok_to_near_to_over(site):
    assert site.budget_status == 'ok'
    Expense.objects.create(site=site, category='other', description='a', amount=Decimal('730000'), date=D)
    assert site.budget_status == 'near'
    Expense.objects.create(site=site, category='other', description='b', amount=Decimal('100000'), date=D)
    assert site.budget_status == 'over'


def test_dashboard_requires_login(client):
    response = client.get(reverse('dashboard'))
    assert response.status_code == 302
    assert '/accounts/login/' in response.url


def test_site_detail_shows_total_spent_when_logged_in(client, django_user_model, site):
    Expense.objects.create(site=site, category='other', description='misc', amount=Decimal('500'), date=D)
    user = django_user_model.objects.create_user(username='tester', password='pass12345')
    client.force_login(user)
    response = client.get(reverse('site_detail', args=[site.pk]))
    assert response.status_code == 200
    assert response.context['site'].total_spent == Decimal('500')
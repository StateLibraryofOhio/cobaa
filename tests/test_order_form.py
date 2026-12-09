import pytest

from orders.forms import OrderCreateForm


def form(name):
    return OrderCreateForm({'inst_name': name, 'amount_requested': '100'})


@pytest.mark.parametrize('name', [
    'Columbus Metropolitan Library',
    "St. Mary's School Library",
    'Ashtabula County District Library (Main Branch)',
    'Knox County Career Center / Learning Commons',
    'Smith-Jones Elementary & Middle School',
    'Public School 21',
    'Bibliothèque Montréal',
    "O’Neill Academy",
])
def test_valid_names(name):
    assert form(name).is_valid(), form(name).errors


@pytest.mark.parametrize('name', [
    'admin@example.com',
    '100% Library',
    "' OR 1=1 --",
    '<script>alert(1)</script>',
    'Library"; DROP TABLE orders_order;--',
    '${jndi:ldap://x}',
    '=HYPERLINK("http://x")',
    '{{7*7}}',
    '12345',
    '-- /',
    'x' * 151,
])
def test_rejected_names(name):
    assert not form(name).is_valid()


def test_whitespace_is_normalized():
    f = form('  Columbus   Metropolitan\tLibrary ')
    assert f.is_valid()
    assert f.cleaned_data['inst_name'] == 'Columbus Metropolitan Library'


@pytest.mark.django_db
def test_export_rejects_bad_name(client, book):
    from django.urls import reverse
    from orders.models import Order
    client.post(reverse('cart:cart_add', args=[book.id]), {'quantity': 1}, HTTP_REFERER='http://testserver/')
    r = client.post(reverse('pdf:books_to_excel'), {'inst_name': 'x@y.com', 'amount_requested': '100'})
    assert r.status_code == 400
    assert Order.objects.count() == 0

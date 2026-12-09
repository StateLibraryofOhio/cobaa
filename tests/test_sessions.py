import logging

import pytest
from django.contrib.sessions.backends.db import SessionStore
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.urls import reverse

from orders.models import Order, OrderItem


def add(client, book, quantity=1):
    return client.post(reverse('cart:cart_add', args=[book.id]),
                       {'quantity': quantity}, HTTP_REFERER='http://testserver/')


def test_browsing_creates_no_session(client, book):
    for url in ['/', reverse('about'), reverse('cart:cart_detail'), reverse('cart:cart_total')]:
        assert client.get(url).status_code == 200
    assert Session.objects.count() == 0
    assert 'sessionid' not in client.cookies


def test_adding_creates_session(client, book):
    add(client, book, 2)
    assert Session.objects.count() == 1
    assert client.session['cart'][str(book.id)]['quantity'] == 2
    # browsing afterwards keeps the cart
    client.get('/')
    assert client.session['cart'][str(book.id)]['quantity'] == 2


def test_removing_last_item_drops_cart(client, book):
    add(client, book)
    client.post(reverse('cart:cart_remove', args=[book.id]))
    assert 'cart' not in client.session


def test_clear_without_cart_is_safe(client, db):
    r = client.post(reverse('cart:cart_clear'))
    assert r.status_code == 302


def test_retrieve_into_new_session(client, book):
    order = Order.objects.create(id='ABCDEF', inst_name='Test Library', amount_requested=10)
    OrderItem.objects.create(order=order, book=book, quantity=3)
    client.post(reverse('cart:cart_retrieve'), {'order_id': 'ABCDEF'})
    assert client.session['cart'][str(book.id)]['quantity'] == 3


def test_cart_page_render_does_not_leak_books_into_session(client, book):
    add(client, book)
    assert client.get(reverse('cart:cart_detail')).status_code == 200
    add(client, book)  # saving the session again must still serialize cleanly
    assert client.session['cart'][str(book.id)] == {'quantity': 2}


def make_session(data):
    s = SessionStore()
    for k, v in data.items():
        s[k] = v
    s.create()
    return s.session_key


@pytest.mark.django_db
def test_purge_empty_sessions():
    empty_cart = make_session({'cart': {}})
    empty = make_session({})
    with_items = make_session({'cart': {'1': {'quantity': 1}}})
    admin = make_session({'_auth_user_id': '1', 'cart': {}})

    call_command('purge_empty_sessions', '--dry-run')
    assert Session.objects.count() == 4

    call_command('purge_empty_sessions')
    assert set(Session.objects.values_list('session_key', flat=True)) == {with_items, admin}
    assert empty_cart and empty


def test_404_not_logged(client, db, caplog):
    with caplog.at_level(logging.WARNING, logger='django.request'):
        client.get('/phpmyadmin/')
    assert not [r for r in caplog.records if r.name == 'django.request']

from django.conf import settings

from books.models import Book


class Cart(object):

    def __init__(self, request):
        """
        Initialise the cart.

        :param request
        """
        self.session = request.session
        # Read only: an empty cart is not written to the session, so browsing
        # without adding titles creates no session row and no session cookie.
        self.cart = self.session.get(settings.CART_SESSION_ID, {})

    def add(self, book, quantity=1, override_quantity=False):
        """
        Add a book to the cart or update its quantity.

        :param book:
        :param quantity:
        :param override_quantity:
        :return:
        """
        # JSON only allows str keys, so convert it
        book_id = str(book.id)

        if book_id not in self.cart:
            self.cart[book_id] = {'quantity': 0}
        if override_quantity:
            self.cart[book_id]['quantity'] = quantity
        else:
            self.cart[book_id]['quantity'] += quantity
        self.save()

    def clear(self):
        # remove cart from session (safe if there never was one)
        self.session.pop(settings.CART_SESSION_ID, None)
        self.cart = {}

    def remove(self, book):
        """
        Remove a book from the cart.
        :return:
        """
        book_id = str(book.id)
        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def retrieve(self, order):
        """
        Re-populate cart with titles from a previous order.
        :param order:
        :return:
        """
        for item in order.items.all():
            book_id = str(item.book_id)
            quantity = item.quantity

            if book_id not in self.cart:
                self.cart[book_id] = {'quantity': quantity}
            self.save()

    def save(self):
        # store the cart in the session (assignment marks it as modified);
        # an emptied cart is removed rather than stored as {}
        if self.cart:
            self.session[settings.CART_SESSION_ID] = self.cart
        else:
            self.session.pop(settings.CART_SESSION_ID, None)

    def get_quantity(self, book_id):
        """
        Return the current quantity for a book in the cart, or 0 if not present.
        """
        return self.cart.get(str(book_id), {}).get('quantity', 0)

    def __iter__(self):
        """
        Iterate over items in cart and get the books from the database.
        :return:
        """
        book_ids = self.cart.keys()
        books = Book.objects.filter(id__in=book_ids)

        # Copy each item so the Book objects added below never end up in the session data.
        cart = {book_id: dict(item) for book_id, item in self.cart.items()}
        for book in books:
            cart[str(book.id)]['book'] = book

        for item in cart.values():
            yield item

    def __len__(self):
        """
        Count all items in cart.
        :return:
        """
        return sum(item['quantity'] for item in self.cart.values())

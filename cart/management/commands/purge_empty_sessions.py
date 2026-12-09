from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        'Delete sessions that hold nothing but an empty cart (left by visitors and bots '
        'before carts were saved only when titles are added). Sessions with titles in the '
        'cart, or with any other data such as an admin login, are kept. '
        'Use --dry-run to only count them.'
    )

    BATCH_SIZE = 500

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true',
                            help='Count the sessions that would be deleted, without deleting.')

    def handle(self, *args, **options):
        total = 0
        to_delete = []
        deleted = 0

        for session in Session.objects.only('session_key', 'session_data').iterator(chunk_size=self.BATCH_SIZE):
            total += 1
            data = session.get_decoded()  # {} if the data can't be decoded
            if set(data) <= {settings.CART_SESSION_ID} and not data.get(settings.CART_SESSION_ID):
                to_delete.append(session.session_key)

        if not options['dry_run']:
            # Delete in small batches to keep each SQLite write transaction short.
            for start in range(0, len(to_delete), self.BATCH_SIZE):
                batch = to_delete[start:start + self.BATCH_SIZE]
                deleted += Session.objects.filter(session_key__in=batch).delete()[0]

        verb = 'Would delete' if options['dry_run'] else 'Deleted'
        count = len(to_delete) if options['dry_run'] else deleted
        self.stdout.write(f'{verb} {count} of {total} sessions; {total - len(to_delete)} kept.')

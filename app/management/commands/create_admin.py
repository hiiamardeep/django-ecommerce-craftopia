from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Create a default admin user'

    def handle(self, *args, **kwargs):
        if not User.objects.filter(username='nandhana').exists():
            User.objects.create_superuser(
                username='nandhana',
                email='nandhana60@gmail.com.com',
                password='nandhana#@7846'
            )
            self.stdout.write(self.style.SUCCESS('Admin user created!'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists.'))

"""
Setup script for Hireon
Run: python manage.py setup_hireon
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    help = 'Setup initial Hireon data'

    def handle(self, *args, **options):
        User = get_user_model()
        
        if not User.objects.filter(email='admin@hireon.com').exists():
            admin = User.objects.create_superuser(
                username='admin@hireon.com',
                email='admin@hireon.com',
                password='admin123',
                first_name='Hireon',
                last_name='Admin',
                is_admin_user=True,
            )
            self.stdout.write(self.style.SUCCESS(
                '✅ Admin user created: admin@hireon.com / admin123'
            ))
        else:
            self.stdout.write('Admin user already exists.')
        
        self.stdout.write(self.style.SUCCESS('🚀 Hireon setup complete!'))

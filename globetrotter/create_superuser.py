#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'globetrotter.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User

def create_superuser():
    username = 'admin'
    password = 'admin@2910'
    email = ''

    if User.objects.filter(username=username).exists():
        print(f'Superuser "{username}" already exists. Updating password...')
        user = User.objects.get(username=username)
        user.set_password(password)
        user.save()
        print('Superuser password updated successfully!')
    else:
        print(f'Creating superuser "{username}"...')
        User.objects.create_superuser(username=username, email=email, password=password)
        print('Superuser created successfully!')

if __name__ == '__main__':
    create_superuser()
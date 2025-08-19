from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group
from accounts.models import CustomUser


class Command(BaseCommand):
    help = 'Create sample users for testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--admin-email',
            default='admin@example.com',
            help='Email for admin user (default: admin@example.com)',
        )
        parser.add_argument(
            '--admin-password',
            default='admin123456',
            help='Password for admin user (default: admin123456)',
        )
        parser.add_argument(
            '--member-email',
            default='member@example.com',
            help='Email for member user (default: member@example.com)',
        )
        parser.add_argument(
            '--member-password',
            default='member123456',
            help='Password for member user (default: member123456)',
        )
        parser.add_argument(
            '--skip-existing',
            action='store_true',
            help='Skip if users already exist',
        )

    def handle(self, *args, **options):
        # Ensure groups exist
        admin_group, _ = Group.objects.get_or_create(name='admin')
        member_group, _ = Group.objects.get_or_create(name='member')

        users_to_create = [
            {
                'email': options['admin_email'],
                'password': options['admin_password'],
                'full_name': 'Admin User',
                'groups': [admin_group],
                'is_staff': True,
            },
            {
                'email': options['member_email'],
                'password': options['member_password'],
                'full_name': 'Member User',
                'groups': [member_group],
                'is_staff': False,
            }
        ]

        created_count = 0
        skipped_count = 0

        for user_data in users_to_create:
            email = user_data['email']
            
            if CustomUser.objects.filter(email=email).exists():
                if options['skip_existing']:
                    self.stdout.write(f'User with email "{email}" already exists. Skipping.')
                    skipped_count += 1
                    continue
                else:
                    self.stdout.write(
                        self.style.WARNING(f'User with email "{email}" already exists. Updating.')
                    )
                    user = CustomUser.objects.get(email=email)
                    user.full_name = user_data['full_name']
                    user.is_staff = user_data['is_staff']
                    user.set_password(user_data['password'])
                    user.save()
            else:
                user = CustomUser.objects.create_user(
                    email=email,
                    password=user_data['password'],
                    full_name=user_data['full_name'],
                    is_staff=user_data['is_staff']
                )
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created user: {email}')
                )

            # Assign groups
            user.groups.clear()
            for group in user_data['groups']:
                user.groups.add(group)
                self.stdout.write(f'  Added to group: {group.name}')

        # Summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write('SAMPLE USERS SETUP COMPLETE')
        self.stdout.write('='*50)
        self.stdout.write(f'Created: {created_count} users')
        self.stdout.write(f'Skipped: {skipped_count} users')
        self.stdout.write('\nTest credentials:')
        self.stdout.write(f'Admin: {options["admin_email"]} / {options["admin_password"]}')
        self.stdout.write(f'Member: {options["member_email"]} / {options["member_password"]}')
        self.stdout.write('')

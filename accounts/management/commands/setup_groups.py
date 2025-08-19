from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from accounts.models import CustomUser


class Command(BaseCommand):
    help = 'Create default user groups (admin, member) with appropriate permissions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--recreate',
            action='store_true',
            help='Delete existing groups and recreate them',
        )

    def handle(self, *args, **options):
        groups_data = [
            {
                'name': 'admin',
                'description': 'Administrators with full access to reports and user management'
            },
            {
                'name': 'member',
                'description': 'Regular members with basic access'
            }
        ]

        if options['recreate']:
            self.stdout.write('Deleting existing groups...')
            Group.objects.filter(name__in=['admin', 'member']).delete()

        for group_info in groups_data:
            group, created = Group.objects.get_or_create(name=group_info['name'])
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created group: {group.name}')
                )
            else:
                self.stdout.write(f'Group already exists: {group.name}')

        # Add some basic permissions to admin group
        admin_group = Group.objects.get(name='admin')
        
        # Get content type for CustomUser
        user_content_type = ContentType.objects.get_for_model(CustomUser)
        
        # Get all permissions for the CustomUser model
        user_permissions = Permission.objects.filter(content_type=user_content_type)
        
        # Add all user permissions to admin group
        admin_group.permissions.set(user_permissions)
        
        self.stdout.write(
            self.style.SUCCESS(f'Added {user_permissions.count()} permissions to admin group')
        )

        # Display summary
        self.stdout.write('\n' + '='*50)
        self.stdout.write('GROUP SETUP COMPLETE')
        self.stdout.write('='*50)
        
        for group in Group.objects.filter(name__in=['admin', 'member']):
            self.stdout.write(f'• {group.name}: {group.permissions.count()} permissions')
        
        self.stdout.write('\nTo assign users to groups, use Django admin or:')
        self.stdout.write('python manage.py assign_user_group <email> <group_name>')
        self.stdout.write('')

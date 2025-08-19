from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Group
from accounts.models import CustomUser


class Command(BaseCommand):
    help = 'Assign a user to a group'

    def add_arguments(self, parser):
        parser.add_argument('email', type=str, help='User email address')
        parser.add_argument('group_name', type=str, help='Group name (admin, member)')
        parser.add_argument(
            '--remove',
            action='store_true',
            help='Remove user from group instead of adding',
        )

    def handle(self, *args, **options):
        email = options['email']
        group_name = options['group_name']
        remove = options['remove']

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            raise CommandError(f'User with email "{email}" does not exist.')

        try:
            group = Group.objects.get(name=group_name)
        except Group.DoesNotExist:
            raise CommandError(f'Group "{group_name}" does not exist.')

        if remove:
            if group in user.groups.all():
                user.groups.remove(group)
                self.stdout.write(
                    self.style.SUCCESS(f'Removed user "{email}" from group "{group_name}"')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'User "{email}" is not in group "{group_name}"')
                )
        else:
            if group not in user.groups.all():
                user.groups.add(group)
                self.stdout.write(
                    self.style.SUCCESS(f'Added user "{email}" to group "{group_name}"')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'User "{email}" is already in group "{group_name}"')
                )

        # Display user's current groups
        current_groups = list(user.groups.values_list('name', flat=True))
        if current_groups:
            self.stdout.write(f'User "{email}" is now in groups: {", ".join(current_groups)}')
        else:
            self.stdout.write(f'User "{email}" is not in any groups')

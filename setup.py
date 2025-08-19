#!/usr/bin/env python3
"""
Django Auth Site Setup Script

This script helps set up the Django authentication project for development.
Run this after creating your virtual environment and installing requirements.
"""

import os
import sys
import subprocess
import getpass


def run_command(command, description):
    """Run a command and print status."""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"Output: {e.stdout}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False


def main():
    print("🚀 Django Auth Site Setup")
    print("=" * 50)
    
    # Check if we're in a virtual environment
    if sys.prefix == sys.base_prefix:
        print("⚠️  Warning: You don't appear to be in a virtual environment.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            print("Please activate your virtual environment and run again.")
            sys.exit(1)
    
    # Check if requirements are installed
    try:
        import django
        print(f"✅ Django {django.get_version()} is installed")
    except ImportError:
        print("❌ Django is not installed. Please run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Check for .env file
    if not os.path.exists('.env'):
        print("📝 Creating .env file from template...")
        if os.path.exists('env.example'):
            subprocess.run('cp env.example .env', shell=True)
            print("✅ .env file created from env.example")
        else:
            print("⚠️  env.example not found. You may need to create .env manually.")
    
    # Database migrations
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        sys.exit(1)
    
    if not run_command("python manage.py migrate", "Applying migrations"):
        sys.exit(1)
    
    # Setup groups
    if not run_command("python manage.py setup_groups", "Setting up user groups"):
        sys.exit(1)
    
    # Ask about creating superuser
    print("\n👤 Superuser Creation")
    create_superuser = input("Would you like to create a superuser account? (Y/n): ")
    if create_superuser.lower() != 'n':
        print("Creating superuser account...")
        subprocess.run("python manage.py createsuperuser", shell=True)
    
    # Ask about sample users
    print("\n🧪 Sample Users")
    create_samples = input("Would you like to create sample test users? (Y/n): ")
    if create_samples.lower() != 'n':
        run_command("python manage.py create_sample_users", "Creating sample users")
    
    # Collect static files (for production readiness)
    run_command("python manage.py collectstatic --noinput", "Collecting static files")
    
    print("\n🎉 Setup Complete!")
    print("=" * 50)
    print("Your Django Auth Site is ready!")
    print("\nTo start the development server, run:")
    print("  python manage.py runserver")
    print("\nThen visit: http://localhost:8000")
    
    if create_samples.lower() != 'n':
        print("\n🔑 Test Account Credentials:")
        print("  Admin: admin@example.com / admin123456")
        print("  Member: member@example.com / member123456")
    
    print("\n📚 For more information, see README.md")


if __name__ == "__main__":
    main()

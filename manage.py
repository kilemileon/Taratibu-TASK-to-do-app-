#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'configuration.settings')
    try:
        from django.core.management import call_command, execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # When launched directly via PyCharm's Run button (no subcommand passed),
    # apply pending migrations and start Waitress automatically.
    if len(sys.argv) == 1:
        import django
        from waitress import serve

        django.setup()
        call_command('makemigrations', interactive=False)
        call_command('migrate', interactive=False)

        from configuration.wsgi import application
        print("Starting Waitress on http://127.0.0.1:8000 ...", flush=True)
        serve(application, host='127.0.0.1', port=8000, threads=4)
        return

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()

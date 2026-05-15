#!/usr/bin/env python
import os
import sys
from pathlib import Path


def main() -> None:
    project_root = Path(__file__).resolve().parent
    django_project_dir = project_root / "whatsapp_django"

    # Permite importar `config` desde whatsapp_django/config
    if str(django_project_dir) not in sys.path:
        sys.path.insert(0, str(django_project_dir))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

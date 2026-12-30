"""Local Python 2 launcher. Never print database URLs or connection errors."""
import os
import socket
import sys
from urlparse import urlparse


def main():
    failed = False
    for name, schemes, default_port in (
        ('MONGO_URI', ('mongodb',), 27017),
        ('POSTGRESQL_URI', ('postgres', 'postgresql'), 5432),
    ):
        try:
            value = os.environ.get(name, '')
            parsed = urlparse(value)
            if (parsed.scheme not in schemes or not parsed.hostname
                    or parsed.path in ('', '/')):
                raise ValueError()
            host = parsed.hostname
            port = parsed.port or default_port
        except ValueError:
            sys.stderr.write('%s: cal una URL valida amb host i base de dades.\n' % name)
            failed = True
            continue
        try:
            connection = socket.create_connection((host, port), timeout=5)
            connection.close()
            sys.stdout.write('%s: connexio TCP disponible.\n' % name)
        except (socket.error, OverflowError):
            sys.stderr.write('%s: connexio TCP fallida; revisa VPN, DNS i port.\n' % name)
            failed = True

    if failed:
        return 1
    if '--check' in sys.argv[1:]:
        return 0
    os.execv(sys.executable, [
        sys.executable, 'run_api.py', '--addr', '0.0.0.0:5000', '--no-debug',
    ])


if __name__ == '__main__':
    sys.exit(main())

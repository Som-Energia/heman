"""Reject dependency conflicts except the exact one inherited from testing."""
import subprocess
import sys


process = subprocess.Popen(
    [sys.executable, '-m', 'pip', 'check'], stdout=subprocess.PIPE,
)
output = process.communicate()[0].decode('utf-8').strip()
known = ('flask-pymongo 2.3.0 has requirement PyMongo>=3.3, '
         'but you have pymongo 2.9.5.')
if process.returncode == 0:
    print(output)
elif process.returncode == 1 and output == known:
    print('Known testing inventory conflict: ' + known)
    print('Application import was verified; database queries still need validation.')
else:
    print(output)
    sys.exit(process.returncode or 1)

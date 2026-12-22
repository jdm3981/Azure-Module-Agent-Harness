"""Confirm that the signed-in Azure identity can read the subscription and can't change it.

    python3 harness/azure_check.py

Sign in with the Azure CLI first. Prints no ids, because pipeline logs are public.
"""
import json
import subprocess
import sys


def write_actions(permissions):
    """Return every granted action that does more than read."""
    granted = []
    for permission in permissions:
        for kind in ("actions", "dataActions"):
            granted += [action for action in permission.get(kind) or [] if not action.lower().endswith("/read")]
    return sorted(set(granted))


def az(*args):
    result = subprocess.run(["az", *args, "--output", "json"], capture_output=True, text=True)
    if result.returncode:
        sys.exit(f"az {args[0]} {args[1]} failed:\n{result.stderr.strip()}")
    return json.loads(result.stdout)


def main():
    subscription = az("account", "show")["id"]
    url = f"/subscriptions/{subscription}/providers/Microsoft.Authorization/permissions?api-version=2022-04-01"
    permissions = az("rest", "--method", "get", "--url", url)["value"]
    if not permissions:
        sys.exit("Signed in, but with no access to the subscription. A new role can take a few minutes to work.")
    excess = write_actions(permissions)
    if excess:
        sys.exit("This identity should only read, but it can also use: " + ", ".join(excess))
    print("Signed in to Azure with read-only access to the test subscription")


if __name__ == "__main__":
    main()

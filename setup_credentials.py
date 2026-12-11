import keyring
from getpass import getpass

SERVICE = "business_intelligence"
USERNAME = "root"

password = getpass("Enter your MySQL password: ")

if not password:
    raise ValueError("Password cannot be empty.")

keyring.set_password(SERVICE, USERNAME, password)

if keyring.get_password(SERVICE, USERNAME) == password:
    print("SUCCESS: Database credentials stored securely.")
else:
    raise RuntimeError("Credential verification failed.")
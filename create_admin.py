
from db import get_db_connection
from werkzeug.security import generate_password_hash
from getpass import getpass

# Ask for Admin User ID
user_id = input("Enter Admin User ID: ")

# Ask for Admin Password
password = getpass("Enter Admin Password: ")

# Convert password into a secure hash
hashed_password = generate_password_hash(password)

# Connect to MySQL
connection = get_db_connection()
cursor = connection.cursor()

# Check whether this User ID already exists
cursor.execute(
    "SELECT admin_id FROM admin WHERE user_id = %s",
    (user_id,)
)

existing_admin = cursor.fetchone()

if existing_admin:
    print("This Admin User ID already exists.")

else:

    cursor.execute(
        "INSERT INTO admin (user_id, password) VALUES (%s, %s)",
        (user_id, hashed_password)
    )

    connection.commit()

    print("Admin account created successfully!")

cursor.close()
connection.close()

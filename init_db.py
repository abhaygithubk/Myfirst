from db import BankDB
import os

dbf = 'atm.db'
db = BankDB(dbf)
# Add sample users (will replace if account already exists)
users = [
    ('1001','Abhay Likhar','1234',5000.0),
    ('1002','Rahul Kumar','4567',3000.0),
    ('1003','Neha Sharma','7890',10000.0),
    ('0987654321','Abhay Likhar','8989',35000.0)
]

for acc,name,pin,balance in users:
    db.add_user(acc,name,pin,balance)

print('Sample users added/updated in', dbf)
db.close()

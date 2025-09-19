from fastapi import FastAPI

app = FastAPI(title="Contact API", description="A simple contact management API")

@app.get("/")
def read_root():
    return {"message": "Hello World! Your FastAPI is working!"}

from fastapi import FastAPI, HTTPException
from typing import List
from datetime import datetime
from .models import Contact, contacts_db, contact_id_counter

app = FastAPI(title="Contact API", description="A simple contact management API", version="0.1.0")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Contact Management API!"}

@app.get("/health")
def health():
    return {"status": "ok"}

# Get all contacts
@app.get("/contacts", response_model=List[Contact])
def get_contacts():
    return contacts_db

# Get a specific contact by ID
@app.get("/contacts/{contact_id}", response_model=Contact)
def get_contact(contact_id: int):
    contact = next((c for c in contacts_db if c.id == contact_id), None)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact

# Create a new contact
@app.post("/contacts", response_model=Contact)
def create_contact(contact: Contact):
    global contact_id_counter
    contact.id = contact_id_counter
    contact.created_at = datetime.now()
    contacts_db.append(contact)
    contact_id_counter += 1
    return contact

# Update an existing contact
@app.put("/contacts/{contact_id}", response_model=Contact)
def update_contact(contact_id: int, updated_contact: Contact):
    contact = next((c for c in contacts_db if c.id == contact_id), None)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    contact.name = updated_contact.name
    contact.email = updated_contact.email
    contact.phone = updated_contact.phone
    return contact

# Delete a contact
@app.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int):
    global contacts_db
    contact = next((c for c in contacts_db if c.id == contact_id), None)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    contacts_db = [c for c in contacts_db if c.id != contact_id]
    return {"message": "Contact deleted successfully"}
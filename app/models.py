from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Contact data model for API requests and responses
class Contact(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    phone: Optional[str] = None
    created_at: Optional[datetime] = None

# In-memory storage for contacts (temporary database)
contacts_db: List[Contact] = []
contact_id_counter = 1

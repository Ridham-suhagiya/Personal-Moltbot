import json
import logging
import platform

# Only import pyobjc if on Mac
if platform.system() == 'Darwin':
    try:
        import AddressBook as ab
    except ImportError:
        ab = None
else:
    ab = None

logger = logging.getLogger(__name__)

def get_mac_contacts(query: str = None) -> str:
    """Fetches contacts from Mac AddressBook. Matches name if query provided."""
    if not ab:
        return "Error: `pyobjc-framework-Contacts` not installed or not on macOS."
    
    results = []
    try:
        address_book = ab.ABAddressBook.sharedAddressBook()
        people = address_book.people()
        
        for person in people:
            first = person.valueForProperty_(ab.kABFirstNameProperty) or ""
            last = person.valueForProperty_(ab.kABLastNameProperty) or ""
            name = f"{first} {last}".strip()
            
            # Simple substring match
            if query and query.lower() not in name.lower():
                continue
                
            phones_mv = person.valueForProperty_(ab.kABPhoneProperty)
            phones = []
            if phones_mv:
                for i in range(phones_mv.count()):
                    label = phones_mv.labelAtIndex_(i) or "Phone"
                    number = phones_mv.valueAtIndex_(i)
                    phones.append(f"{label}: {number}")
            
            emails_mv = person.valueForProperty_(ab.kABEmailProperty)
            emails = []
            if emails_mv:
                 for i in range(emails_mv.count()):
                    label = emails_mv.labelAtIndex_(i) or "Email"
                    email = emails_mv.valueAtIndex_(i)
                    emails.append(f"{label}: {email}")
            
            if name:
                results.append(f"Name: {name}\nPhones: {', '.join(phones)}\nEmails: {', '.join(emails)}")
                
    except Exception as e:
        return f"Error accessing contacts: {e}"
        
    if not results:
        return "No contacts found."
        
    return "\n---\n".join(results[:10]) # Limit to 10 for context window

def get_manual_contact(name_query: str) -> str:
    """Fallback to local JSON if Mac contacts fails."""
    try:
        with open("data/contacts.json", "r") as f:
            data = json.load(f)
            # data structure assumed: [{"name": "John", "phone": "..."}]
            # Implementation pending structure decision
            return str(data)
    except FileNotFoundError:
        return "No manual contacts.json found."

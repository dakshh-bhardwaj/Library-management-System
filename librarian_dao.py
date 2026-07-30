import random
from pymongo_connector import collection_librarian

def findAllLibrarians():
    return list(collection_librarian.find())

def findLibrarianById(librarian_id):
    results = list(collection_librarian.find({"librarian_id": librarian_id}))
    return results[0] if results else None

def generate_librarian_id():
    existing_ids = {l.get("librarian_id") for l in findAllLibrarians()}
    for i in range(101, 999):
        candidate = f"LIB{i}"
        if candidate not in existing_ids:
            return candidate
    return f"LIB{random.randint(1000, 9999)}"

def insertLibrarian(name, email, phone, shift, librarian_id=None):
    if not name or name.strip() == "":
        return False, "Librarian name is required."

    if not librarian_id or librarian_id.strip() == "":
        librarian_id = generate_librarian_id()
    elif collection_librarian.count_documents({"librarian_id": librarian_id}) > 0:
        return False, f"Librarian ID {librarian_id} already exists."

    doc = {
        "librarian_id": librarian_id,
        "name": name.strip(),
        "email": email.strip() if email else "",
        "phone": phone.strip() if phone else "",
        "shift": shift.strip() if shift else "Full-Time"
    }
    collection_librarian.insert_one(doc)
    return True, librarian_id

def updateLibrarian(librarian_id, name, email, phone, shift):
    if collection_librarian.count_documents({"librarian_id": librarian_id}) == 0:
        return False, "Librarian record not found."

    if not name or name.strip() == "":
        return False, "Librarian name is required."

    collection_librarian.update_one(
        {"librarian_id": librarian_id},
        {"$set": {
            "name": name.strip(),
            "email": email.strip() if email else "",
            "phone": phone.strip() if phone else "",
            "shift": shift.strip() if shift else "Full-Time"
        }}
    )
    return True, "Librarian updated successfully."

def deleteLibrarian(librarian_id):
    res = collection_librarian.delete_one({"librarian_id": librarian_id})
    if res.get("deleted_count", 0) > 0:
        return True, "Librarian deleted successfully."
    return False, "Librarian not found."

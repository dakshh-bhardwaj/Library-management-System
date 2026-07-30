from pymongo_connector import collection_publisher

def findAllPublishers():
    return list(collection_publisher.find())

def findPublisherByName(name):
    results = list(collection_publisher.find({"name": name}))
    return results[0] if results else None

def insertPublisher(name, phone=None, city=None):
    if not name or name.strip() == "" or name.strip().lower() == "null":
        return False, "Publisher name can't be null or empty."
    
    name = name.strip()
    phone = phone.strip() if phone and phone.strip().lower() != "null" else None
    city = city.strip() if city and city.strip().lower() != "null" else None

    if collection_publisher.count_documents({'name': name}) > 0:
        return False, "Publisher with that name already exists!"

    collection_publisher.insert_one({"name": name, "phone": phone, "city": city})
    return True, name

def updatePublisher(old_name, name, phone, city):
    if collection_publisher.count_documents({"name": old_name}) == 0:
        return False, "Publisher record not found."
    
    if not name or name.strip() == "":
        return False, "Publisher name is required."

    name = name.strip()
    if old_name != name and collection_publisher.count_documents({"name": name}) > 0:
        return False, f"Publisher with name '{name}' already exists."

    phone = phone.strip() if phone and phone.strip().lower() != "null" else None
    city = city.strip() if city and city.strip().lower() != "null" else None

    collection_publisher.update_one(
        {"name": old_name},
        {"$set": {
            "name": name,
            "phone": phone,
            "city": city
        }}
    )
    return True, "Publisher updated successfully."

def deletePublisher(name):
    res = collection_publisher.delete_one({"name": name})
    if res.get("deleted_count", 0) > 0:
        return True, "Publisher deleted successfully."
    return False, "Publisher not found."

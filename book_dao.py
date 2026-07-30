import publisher_dao
from pymongo_connector import collection_book
from pymongo_connector import collection_publisher

# ---------------- Main Menu Options ------------------

# 1. ---------------- Add a Publisher -----------------

def insertPublisher(name, phone, city):
    success, message = publisher_dao.insertPublisher(name, phone, city)
    if success:
        print("Publisher was successfully added to the database")
    else:
        print(f"Error: {message}")
    return success, message


# 2. ------------------- Add a Book -------------------

def insertBook(ISBN, title, year, published_by, previous_edition, price, quantity=5):
    # Checking if the book already exists:
    if collection_book.count_documents({ "ISBN": ISBN }) > 0:
        print("Error: Book already exists with that ISBN! Returning back to the main menu.")
        return False, "Book already exists with that ISBN."

    # Fixing the null cases
    if not ISBN or ISBN.lower() == "null":
        print("Error: Book ISBN name can't be null.")
        return False, "ISBN is required."
    if title and (title.lower() == "null" or title == ""):
        title = None
    if year and (year.lower() == "null" or year == ""):
        year = None
    if published_by and (published_by.lower() == "null" or published_by == ""):
        published_by = None
    if previous_edition and (previous_edition.lower() == "null" or previous_edition == ""):
        previous_edition = None

    try:
        price_val = float(price) if price and price != "null" else 0.0
    except ValueError:
        price_val = 0.0

    try:
        qty_val = int(quantity) if quantity is not None else 5
        if qty_val < 0:
            qty_val = 0
    except ValueError:
        qty_val = 5

    doc = {
        "ISBN": ISBN,
        "title": title,
        "year": year,
        "published_by": published_by,
        "previous_edition": previous_edition,
        "price": price_val,
        "quantity": qty_val,
        "available_quantity": qty_val
    }
    collection_book.insert_one(doc)
    print("Book was successfully added to the database")
    return True, "Book added successfully."

# 3. ------------------- Edit a Book -------------------

# 3. 1. Change ISBN of a Book
def editBookISBN(oldISBN, newISBN):
    # Checking if the new ISBN already exists:
    if collection_book.count_documents({ "ISBN": newISBN }) > 0:
        print("Error: Book already exists with that ISBN! Returning back to the main menu.")
        return

    # Fixing the null case
    if (newISBN.lower() == "null" or newISBN == ""):
        newISBN = None

    collection_book.update_one(
        { "ISBN" : oldISBN },
        {
            "$set": { "ISBN": newISBN },
        }
    )

    return newISBN

# 3. 2. Change Title of a Book
def editBookTitle(ISBN, title):
    if (title.lower() == "null" or title == ""):
        title = None

    collection_book.update_one(
        { "ISBN" : ISBN },
        {
            "$set": { "title": title },
        }
    )

# 3. 3. Change Year of a Book
def editBookYear(ISBN, year):
    if (year.lower() == "null" or year == ""):
        year = None

    collection_book.update_one(
        { "ISBN" : ISBN },
        {
            "$set": { "year": year },
        }
    )

# 3. 4. Change Publisher of a Book
def editBookPublisher(ISBN, publisher):
    if (publisher.lower() == "null" or publisher == ""):
        publisher = None

    collection_book.update_one(
        { "ISBN" : ISBN },
        {
            "$set": { "published_by": publisher },
        }
    )

# 3. 5. Change Previous Edition of a Book
def editBookPreviousEdition(ISBN, previous_edition):
    if (previous_edition.lower() == "null" or previous_edition == ""):
        previous_edition = None
    
    collection_book.update_one(
        { "ISBN" : ISBN },
        {
            "$set": { "previous_edition": previous_edition },
        }
    )

# 3. 6. Change Price of a Book
def editBookPrice(ISBN, price):
    if (price == "null" or price == ""):
        price = None    

    collection_book.update_one(
        { "ISBN" : ISBN },
        {
            "$set": { "price": float(price) if price else 0.0 },
        }
    )

# 4. ---------------- Delete a Book ------------------

# 4. 1. Delete book by its ISBN
def deleteBookByISBN(ISBN):
    collection_book.delete_one({"ISBN": ISBN})

# 4. 2. Delete book by its Title
def deleteBookByTitle(title):
    collection_book.delete_one({"title": title})

# 5. -------------- Search Menu Options --------------

def _normalize_book(doc):
    if not doc:
        return doc
    if "quantity" not in doc:
        doc["quantity"] = 5
    if "available_quantity" not in doc:
        doc["available_quantity"] = doc["quantity"]
    return doc

# 5. 1. Search all books
def findAll():
    results = collection_book.find()
    for b in results:
        yield _normalize_book(b)

# 5. 2. Search books based on title
def findByTitle(book_title):
    results = collection_book.find({'title': book_title})
    for b in results:
        yield _normalize_book(b)

# 5. 3. Search book by its publisher name
def findByPublisher(publisher_name):
    results = collection_book.find({'published_by': publisher_name})
    for b in results:
        yield _normalize_book(b)

# 5. 4. Search books based on a price range
def findByPriceRange(min, max):
    results = collection_book.find({'price' : {'$gte' : min, '$lte' : max}})
    return [_normalize_book(b) for b in results]

# 5. 5. Search books based on title and publisher
def findByTitlePublisher(book_title, publisher_name):
    results = collection_book.find({"$and": [{"title": book_title}, {"published_by": publisher_name}]})
    for b in results:
        yield _normalize_book(b)

def findBookByISBN(ISBN):
    results = list(collection_book.find({"ISBN": ISBN}))
    return _normalize_book(results[0]) if results else None

def updateBook(old_isbn, isbn, title, year, published_by, price, previous_edition=None, quantity=None):
    existing = findBookByISBN(old_isbn)
    if not existing:
        return False, "Book not found."
    if old_isbn != isbn and collection_book.count_documents({"ISBN": isbn}) > 0:
        return False, f"Book with ISBN {isbn} already exists."
    
    try:
        price_val = float(price) if price else 0.0
    except ValueError:
        return False, "Price must be a valid number."

    old_total = int(existing.get("quantity", 5))
    old_avail = int(existing.get("available_quantity", old_total))

    if quantity is not None and str(quantity).strip() != "":
        try:
            new_total = int(quantity)
            if new_total < 0:
                return False, "Quantity cannot be negative."
        except ValueError:
            return False, "Quantity must be a valid integer."
        
        diff = new_total - old_total
        new_avail = max(0, old_avail + diff)
    else:
        new_total = old_total
        new_avail = old_avail

    collection_book.update_one(
        {"ISBN": old_isbn},
        {"$set": {
            "ISBN": isbn,
            "title": title,
            "year": year,
            "published_by": published_by,
            "previous_edition": previous_edition,
            "price": price_val,
            "quantity": new_total,
            "available_quantity": new_avail
        }}
    )
    return True, "Book updated successfully."

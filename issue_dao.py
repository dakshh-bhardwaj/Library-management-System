import datetime
import random
from pymongo_connector import collection_issue, collection_book, collection_student
import book_dao
import student_dao

def findAllIssues():
    return list(collection_issue.find())

def findIssueById(issue_id):
    results = list(collection_issue.find({"issue_id": issue_id}))
    return results[0] if results else None

def generate_issue_id():
    existing_ids = {i.get("issue_id") for i in findAllIssues()}
    for idx in range(101, 999):
        candidate = f"ISS{idx}"
        if candidate not in existing_ids:
            return candidate
    return f"ISS{random.randint(1000, 9999)}"

def issueBook(student_id, isbn, due_date=None):
    student = student_dao.findStudentById(student_id)
    if not student:
        return False, f"Student with ID '{student_id}' does not exist."

    book = book_dao.findBookByISBN(isbn)
    if not book:
        return False, f"Book with ISBN '{isbn}' does not exist."

    avail_qty = int(book.get("available_quantity", book.get("quantity", 5)))
    if avail_qty <= 0:
        return False, f"Book '{book.get('title')}' is currently out of stock (0 copies available)."

    # Set default due date to 14 days from today if not provided
    if not due_date or str(due_date).strip() == "":
        due_date = str(datetime.date.today() + datetime.timedelta(days=14))

    issue_id = generate_issue_id()
    doc = {
        "issue_id": issue_id,
        "student_id": student_id,
        "student_name": student.get("name", ""),
        "isbn": isbn,
        "book_title": book.get("title", ""),
        "issue_date": str(datetime.date.today()),
        "due_date": str(due_date),
        "return_date": None,
        "status": "Issued"
    }

    collection_issue.insert_one(doc)

    # Decrement available_quantity
    new_avail = max(0, avail_qty - 1)
    collection_book.update_one(
        {"ISBN": isbn},
        {"$set": {"available_quantity": new_avail}}
    )

    return True, issue_id

def returnBook(issue_id):
    issue = findIssueById(issue_id)
    if not issue:
        return False, f"Issue record '{issue_id}' not found."

    if issue.get("status") == "Returned":
        return False, f"Book for issue record '{issue_id}' has already been returned."

    # Update issue record
    collection_issue.update_one(
        {"issue_id": issue_id},
        {"$set": {
            "status": "Returned",
            "return_date": str(datetime.date.today())
        }}
    )

    # Increment available_quantity of the book
    isbn = issue.get("isbn")
    book = book_dao.findBookByISBN(isbn)
    if book:
        total_qty = int(book.get("quantity", 5))
        curr_avail = int(book.get("available_quantity", total_qty))
        new_avail = min(total_qty, curr_avail + 1)
        collection_book.update_one(
            {"ISBN": isbn},
            {"$set": {"available_quantity": new_avail}}
        )

    return True, f"Book '{issue.get('book_title')}' returned successfully."

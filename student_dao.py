import random
from pymongo_connector import collection_student

def findAllStudents():
    return list(collection_student.find())

def findStudentById(student_id):
    results = list(collection_student.find({"student_id": student_id}))
    return results[0] if results else None

def generate_student_id():
    existing_ids = {s.get("student_id") for s in findAllStudents()}
    for i in range(101, 999):
        candidate = f"STU{i}"
        if candidate not in existing_ids:
            return candidate
    return f"STU{random.randint(1000, 9999)}"

def insertStudent(name, email, phone, student_id=None):
    if not name or name.strip() == "":
        return False, "Student name is required."
    
    if not student_id or student_id.strip() == "":
        student_id = generate_student_id()
    elif collection_student.count_documents({"student_id": student_id}) > 0:
        return False, f"Student ID {student_id} already exists."

    doc = {
        "student_id": student_id,
        "name": name.strip(),
        "email": email.strip() if email else "",
        "phone": phone.strip() if phone else ""
    }
    collection_student.insert_one(doc)
    return True, student_id

def updateStudent(student_id, name, email, phone):
    if collection_student.count_documents({"student_id": student_id}) == 0:
        return False, "Student record not found."
    
    if not name or name.strip() == "":
        return False, "Student name is required."

    collection_student.update_one(
        {"student_id": student_id},
        {"$set": {
            "name": name.strip(),
            "email": email.strip() if email else "",
            "phone": phone.strip() if phone else ""
        }}
    )
    return True, "Student updated successfully."

def deleteStudent(student_id):
    res = collection_student.delete_one({"student_id": student_id})
    if res.get("deleted_count", 0) > 0:
        return True, "Student deleted successfully."
    return False, "Student not found."

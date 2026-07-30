import unittest
import app
import student_dao
import librarian_dao
import publisher_dao
import book_dao
import issue_dao

class LMSComprehensiveTestCase(unittest.TestCase):
    def setUp(self):
        app.app.config['TESTING'] = True
        app.app.config['SECRET_KEY'] = 'test_secret_key'
        self.client = app.app.test_client()

    def test_01_student_crud_and_validation(self):
        # Create
        ok, student_id = student_dao.insertStudent("Alice Johnson", "alice@univ.edu", "555-0101")
        self.assertTrue(ok)
        
        # Read
        student = student_dao.findStudentById(student_id)
        self.assertEqual(student['name'], "Alice Johnson")

        # Update
        ok_up, _ = student_dao.updateStudent(student_id, "Alice Smith", "alice.smith@univ.edu", "555-0102")
        self.assertTrue(ok_up)
        updated = student_dao.findStudentById(student_id)
        self.assertEqual(updated['name'], "Alice Smith")
        self.assertEqual(updated['email'], "alice.smith@univ.edu")

        # Delete
        ok_del, _ = student_dao.deleteStudent(student_id)
        self.assertTrue(ok_del)
        self.assertIsNone(student_dao.findStudentById(student_id))

    def test_02_librarian_crud_and_validation(self):
        # Create
        ok, lib_id = librarian_dao.insertLibrarian("Robert Vance", "robert@library.org", "555-0202", "Evening")
        self.assertTrue(ok)

        # Read
        lib = librarian_dao.findLibrarianById(lib_id)
        self.assertEqual(lib['name'], "Robert Vance")
        self.assertEqual(lib['shift'], "Evening")

        # Update
        ok_up, _ = librarian_dao.updateLibrarian(lib_id, "Robert Vance Jr.", "robert.vance@library.org", "555-0203", "Night")
        self.assertTrue(ok_up)
        updated = librarian_dao.findLibrarianById(lib_id)
        self.assertEqual(updated['shift'], "Night")

        # Delete
        ok_del, _ = librarian_dao.deleteLibrarian(lib_id)
        self.assertTrue(ok_del)
        self.assertIsNone(librarian_dao.findLibrarianById(lib_id))

    def test_03_publisher_crud(self):
        pub_name = "Test Publisher House"
        publisher_dao.deletePublisher(pub_name)

        # Create
        ok, msg = publisher_dao.insertPublisher(pub_name, "123-456-7890", "New York")
        self.assertTrue(ok)

        # Read
        pub = publisher_dao.findPublisherByName(pub_name)
        self.assertIsNotNone(pub)
        self.assertEqual(pub['city'], "New York")

        # Update
        ok_up, _ = publisher_dao.updatePublisher(pub_name, pub_name, "999-888-7777", "San Francisco")
        self.assertTrue(ok_up)
        updated = publisher_dao.findPublisherByName(pub_name)
        self.assertEqual(updated['city'], "San Francisco")

        # Delete
        ok_del, _ = publisher_dao.deletePublisher(pub_name)
        self.assertTrue(ok_del)
        self.assertIsNone(publisher_dao.findPublisherByName(pub_name))

    def test_04_book_crud_and_query_operators(self):
        test_isbn = "978-0000000001"
        book_dao.deleteBookByISBN(test_isbn)

        # Create
        book_dao.insertBook(test_isbn, "Test-Driven Development", "2003", "Addison-Wesley", "", "35.50", quantity=3)
        book = book_dao.findBookByISBN(test_isbn)
        self.assertIsNotNone(book)
        self.assertEqual(book['title'], "Test-Driven Development")
        self.assertEqual(book['quantity'], 3)
        self.assertEqual(book['available_quantity'], 3)

        # Range query test ($gte / $lte)
        price_results = book_dao.findByPriceRange(30.0, 40.0)
        self.assertTrue(any(b['ISBN'] == test_isbn for b in price_results))

        # Title and publisher ($and query test)
        combo_results = list(book_dao.findByTitlePublisher("Test-Driven Development", "Addison-Wesley"))
        self.assertTrue(any(b['ISBN'] == test_isbn for b in combo_results))

        # Update
        ok_up, _ = book_dao.updateBook(test_isbn, test_isbn, "TDD by Example", "2003", "Addison-Wesley", "39.99", quantity=4)
        self.assertTrue(ok_up)
        updated = book_dao.findBookByISBN(test_isbn)
        self.assertEqual(updated['title'], "TDD by Example")
        self.assertEqual(updated['price'], 39.99)
        self.assertEqual(updated['quantity'], 4)

        # Delete
        book_dao.deleteBookByISBN(test_isbn)
        self.assertIsNone(book_dao.findBookByISBN(test_isbn))

    def test_05_issue_and_return_book_flow(self):
        # Create student and book for issue test
        _, stu_id = student_dao.insertStudent("Issue Tester", "tester@univ.edu", "555-9999")
        test_isbn = "978-9999999999"
        book_dao.deleteBookByISBN(test_isbn)
        book_dao.insertBook(test_isbn, "Issue Test Book", "2025", "TestPub", "", "15.00", quantity=1)

        book_before = book_dao.findBookByISBN(test_isbn)
        self.assertEqual(book_before['available_quantity'], 1)

        # Issue book
        ok_issue, issue_id = issue_dao.issueBook(stu_id, test_isbn)
        self.assertTrue(ok_issue)

        book_after_issue = book_dao.findBookByISBN(test_isbn)
        self.assertEqual(book_after_issue['available_quantity'], 0)

        # Attempt to issue again when out of stock
        ok_issue_2, msg_2 = issue_dao.issueBook(stu_id, test_isbn)
        self.assertFalse(ok_issue_2)
        self.assertIn("out of stock", msg_2.lower())

        # Return book
        ok_return, msg_ret = issue_dao.returnBook(issue_id)
        self.assertTrue(ok_return)

        book_after_return = book_dao.findBookByISBN(test_isbn)
        self.assertEqual(book_after_return['available_quantity'], 1)

        # Cleanup
        student_dao.deleteStudent(stu_id)
        book_dao.deleteBookByISBN(test_isbn)

    def test_06_web_routes_auth_and_pages(self):
        # Check login page loads
        res_login = self.client.get('/login')
        self.assertEqual(res_login.status_code, 200)

        # Authenticate
        res_auth = self.client.post('/login', data={'username': 'admin', 'password': 'admin123'}, follow_redirects=True)
        self.assertEqual(res_auth.status_code, 200)
        self.assertIn(b'Students Management', res_auth.data)

        # Check pages load
        for page in ['/students', '/books', '/publishers', '/librarians', '/issues']:
            res = self.client.get(page)
            self.assertEqual(res.status_code, 200)

        # Logout
        res_logout = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'You have been logged out', res_logout.data)

if __name__ == '__main__':
    unittest.main()

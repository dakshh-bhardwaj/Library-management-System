from book_dao import insertPublisher, insertBook, findAll

def run():
    insertPublisher('TestPub','123','TestCity')
    insertBook('ISBN123','Test Book','2026','TestPub','','19.99')
    books = list(findAll())
    print('Books in store:')
    for b in books:
        print(b)

if __name__ == '__main__':
    run()

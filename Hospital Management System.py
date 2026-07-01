class Book:
    def __init__(self, book_id, title, author):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.is_borrowed = False

    def __str__(self):
        status = "Borrowed" if self.is_borrowed else "Available"
        return f"ID: {self.book_id} | Title: '{self.title}' | Author: {self.author} | Status: {status}"


class Library:
    def __init__(self):
        self.books = {}

    def add_book(self, book_id, title, author):
        if book_id in self.books:
            print(f"\n⚠️ Error: Book with ID {book_id} already exists!")
        else:
            new_book = Book(book_id, title, author)
            self.books[book_id] = new_book
            print(f"\n✅ Success: '{title}' added to the library.")

    def borrow_book(self, book_id):
        if book_id in self.books:
            book = self.books[book_id]
            if not book.is_borrowed:
                book.is_borrowed = True
                print(f"\n✅ Success: You have borrowed '{book.title}'.")
            else:
                print(f"\n⚠️ Sorry: '{book.title}' is already borrowed.")
        else:
            print("\n❌ Error: Book ID not found!")

    def return_book(self, book_id):
        if book_id in self.books:
            book = self.books[book_id]
            if book.is_borrowed:
                book.is_borrowed = False
                print(f"\n✅ Success: Thank you for returning '{book.title}'.")
            else:
                print(f"\n⚠️ Note: '{book.title}' was not borrowed.")
        else:
            print("\n❌ Error: Book ID not found!")

    def search_book(self, search_term):
        print(f"\n--- Search Results for '{search_term}' ---")
        found = False
        for book in self.books.values():
            if (search_term.lower() in book.title.lower()) or (search_term.lower() in book.author.lower()):
                print(book)
                found = True
        if not found:
            print("No books found matching the search term.")

    def display_books(self):
        print("\n--- Library Books ---")
        if not self.books:
            print("The library is empty.")
        else:
            for book in self.books.values():
                print(book)


# --- Main program loop ---
def main():
    library = Library()

    # কিছু ডেমো বই আগে থেকেই যোগ করে রাখা হলো
    library.add_book("101", "Himu", "Humayun Ahmed")
    library.add_book("102", "Pather Panchali", "Bibhutibhushan Bandyopadhyay")

    while True:
        print("\n=============================")
        print("  LIBRARY MANAGEMENT SYSTEM  ")
        print("=============================")
        print("1. Add Book")
        print("2. Borrow Book")
        print("3. Return Book")
        print("4. Search Book")
        print("5. Display All Books")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()

        if choice == "1":
            book_id = input("Enter Book ID: ").strip()
            title = input("Enter Book Title: ").strip()
            author = input("Enter Author Name: ").strip()
            if book_id and title and author:
                library.add_book(book_id, title, author)
            else:
                print("\n⚠️ Error: All fields are required!")

        elif choice == "2":
            book_id = input("Enter Book ID to borrow: ").strip()
            library.borrow_book(book_id)

        elif choice == "3":
            book_id = input("Enter Book ID to return: ").strip()
            library.return_book(book_id)

        elif choice == "4":
            search_term = input("Enter Book Title or Author to search: ").strip()
            library.search_book(search_term)

        elif choice == "5":
            library.display_books()

        elif choice == "6":
            print("\nThank you for using Library Management System. Goodbye!")
            break
        else:
            print("\n❌ Invalid choice! Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()
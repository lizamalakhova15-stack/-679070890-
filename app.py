import json
import os
import datetime


class Book:
    def __init__(self, id, title, author, year, is_borrowed=False):
        self.id = id
        self.title = title
        self.author = author
        self.year = int(year)
        self.is_borrowed = is_borrowed

    def print_info(self):
        status = "📗 [у бібліотеці]" if not self.is_borrowed else "📕 [видана]"
        print(f"ID: {self.id} | \"{self.title}\" — {self.author} ({self.year} р.) {status}")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "is_borrowed": self.is_borrowed
        }


class Library:
    def __init__(self, filename="library.json"):
        self.filename = filename
        self.books = []
        self.load()

    def load(self):
        """Завантаження книг з файлу"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    self.books = [Book(**item) for item in data]
            except json.JSONDecodeError:
                print("📭 Файл library.json пошкоджено. Створюється новий список.")
                self.books = []

    def save(self):
        """Збереження книг у файл"""
        with open(self.filename, 'w', encoding='utf-8') as file:
            data = [book.to_dict() for book in self.books]
            json.dump(data, file, ensure_ascii=False, indent=4)

    def get_next_id(self):
        """Знайти вільний ID для нової книги"""
        if not self.books:
            return 1
        return max(book.id for book in self.books) + 1

    def find_book_by_id(self, book_id):
        """Знайти книгу за ID або повернути None"""
        for book in self.books:
            if book.id == book_id:
                return book
        return None

    @staticmethod
    def input_year():
        """Введення року з перевіркою"""
        current_year = datetime.datetime.now().year
        while True:
            try:
                year = int(input("Введіть рік видання: "))
                if 1500 <= year <= current_year:
                    return year
                else:
                    print(f"❌ Некоректний рік. Введіть число від 1500 до {current_year}.")
            except ValueError:
                print("❌ Помилка! Введіть число.")

    def add_book(self):
        """Додати книгу (пункт меню 1)"""
        title = input("Введіть назву книги: ").strip()
        author = input("Введіть автора: ").strip()
        year = self.input_year()
        
        new_id = self.get_next_id()
        new_book = Book(id=new_id, title=title, author=author, year=year)
        self.books.append(new_book)
        self.save()
        print(f"✅ Книга \"{title}\" успішно додана (ID: {new_id})!")

    def view_books(self):
        """Переглянути всі книги (пункт меню 2)"""
        if not self.books:
            print("📭 Бібліотека порожня.")
            return
        
        print("\nЯк відсортувати книги?")
        print("1. За назвою")
        print("2. За автором")
        choice = input("Виберіть дію (1-2): ")
        
        sorted_books = list(self.books)
        if choice == '1':
            sorted_books.sort(key=lambda x: x.title.lower())
        elif choice == '2':
            sorted_books.sort(key=lambda x: x.author.lower())
        else:
            print("❌ Невірний вибір. Виводимо без сортування:")
        
        print("\n--- Список книг ---")
        for book in sorted_books:
            book.print_info()

    def delete_book(self):
        """Видалити книгу (пункт меню 3)"""
        try:
            book_id = int(input("Введіть ID книги для видалення: "))
            book = self.find_book_by_id(book_id)
            if book:
                self.books.remove(book)
                self.save()
                print(f"✅ Книгу з ID {book_id} видалено!")
            else:
                print(f"❌ Книгу з ID {book_id} не знайдено.")
        except ValueError:
            print("❌ Помилка! Введіть число.")

    def borrow_book(self):
        """Видати книгу читачеві (пункт меню 4)"""
        try:
            book_id = int(input("Введіть ID книги для видачі: "))
            book = self.find_book_by_id(book_id)
            if book:
                if book.is_borrowed:
                    print(f"❌ Ця книга вже видана читачеві.")
                else:
                    book.is_borrowed = True
                    self.save()
                    print(f"✅ Книгу \"{book.title}\" видано читачу.")
            else:
                print(f"❌ Книгу з ID {book_id} не знайдено.")
        except ValueError:
            print("❌ Помилка! Введіть число.")

    def return_book(self):
        """Повернути книгу (пункт меню 5)"""
        try:
            book_id = int(input("Введіть ID книги для повернення: "))
            book = self.find_book_by_id(book_id)
            if book:
                if not book.is_borrowed:
                    print("ℹ️ Ця книга вже знаходиться в бібліотеці (не видавалась).")
                else:
                    book.is_borrowed = False
                    self.save()
                    print(f"✅ Книгу \"{book.title}\" успішно повернуто до бібліотеки.")
            else:
                print(f"❌ Книгу з ID {book_id} не знайдено.")
        except ValueError:
            print("❌ Помилка! Введіть число.")

    def search_by_author(self):
        """Пошук за автором (пункт меню 6)"""
        query = input("Введіть ім'я автора для пошуку: ").strip().lower()
        found = [b for b in self.books if query in b.author.lower()]
        
        if found:
            print(f"\n--- Книги автора '{query}' ---")
            for book in found:
                book.print_info()
        else:
            print(f"📭 Книг цього автора не знайдено.")

    def search_by_keyword(self):
        """Пошук за ключовим словом (пункт меню 7)"""
        query = input("Введіть ключове слово з назви: ").strip().lower()
        found = [b for b in self.books if query in b.title.lower()]
        
        if found:
            print(f"\n--- Результати пошуку за словом '{query}' ---")
            for book in found:
                book.print_info()
        else:
            print("📭 Книг за таким ключовим словом не знайдено.")

    def main_menu(self):
        while True:
            print("\n--- Бібліотека ---")
            print("1. Додати книгу")
            print("2. Переглянути всі книги")
            print("3. Видалити книгу")
            print("4. Видати книгу")
            print("5. Повернути книгу")
            print("6. Пошук за автором")
            print("7. Пошук за ключовим словом")
            print("8. Вийти")
            
            choice = input("\nВиберіть дію (1-8): ")
            
            if choice == '1':
                self.add_book()
            elif choice == '2':
                self.view_books()
            elif choice == '3':
                self.delete_book()
            elif choice == '4':
                self.borrow_book()
            elif choice == '5':
                self.return_book()
            elif choice == '6':
                self.search_by_author()
            elif choice == '7':
                self.search_by_keyword()
            elif choice == '8':
                print("👋 До побачення!")
                break
            else:
                print("❌ Невірний вибір. Спробуйте ще раз.")


if __name__ == "__main__":
    library = Library()
    library.main_menu()

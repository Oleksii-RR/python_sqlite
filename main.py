import sqlite3
from datetime import date

class ElectronicsDBManager:
    def __init__(self, db_name="electronics.db"):
        self.db_name = db_name
        self.init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Suppliers (
                    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    surname TEXT NOT NULL
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Devices (
                    device_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model TEXT NOT NULL,
                    brand TEXT NOT NULL,
                    price REAL NOT NULL,
                    supplier_id INTEGER,
                    FOREIGN KEY(supplier_id) REFERENCES Suppliers(supplier_id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS Purchases (
                    purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    purchase_date DATE NOT NULL,
                    FOREIGN KEY(device_id) REFERENCES Devices(device_id)
                )
            ''')
            conn.commit()

    def add_supplier(self, name, surname):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Suppliers (name, surname) VALUES (?, ?)",
                (name, surname,)
            )
            conn.commit()
            return cursor.lastrowid

    def add_device(self, model, brand, price, supplier_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Devices (model, brand, price, supplier_id) VALUES (?, ?, ?, ?)",
                (model, brand, price, supplier_id)
            )
            conn.commit()
            return cursor.lastrowid

    def register_purchase(self, device_id, quantity):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            today = date.today().isoformat()

            cursor.execute(
                "INSERT INTO Purchases (device_id, quantity, purchase_date) VALUES (?, ?, ?)",
                (device_id, quantity, today)
            )

            conn.commit()
            return True, "Поставку успішно зареєстровано."

    def get_devices_by_supplier(self, supplier_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT device_id, model, brand, price
                FROM Devices
                WHERE supplier_id = ?
            ''', (supplier_id,))

            return cursor.fetchall()

    def get_total_purchase_sum_by_brand(self, brand):
        with self._get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                SELECT d.brand,
                       SUM(d.price * p.quantity) as total_sum
                FROM Purchases p
                JOIN Devices d ON p.device_id = d.device_id
                WHERE d.brand = ?
                GROUP BY d.brand
            ''', (brand,))

            return cursor.fetchone()

def main():
    db = ElectronicsDBManager()

    menu = """
    1. Додати постачальника
    2. Додати техніку
    3. Зареєструвати поставку
    4. Показати техніку постачальника
    5. Порахувати суму закупівель бренду
    6. Вихід
    """

    while True:
        print(menu)
        choice = input("Оберіть дію: ")

        if choice == '1':
            name = input("Ім'я постачальника: ")
            surname = input("Прізвище постачальника: ")
            s_id = db.add_supplier(name, surname)
            print(f"Постачальника додано! ID: {s_id}")

        elif choice == '2':
            model = input("Модель: ")
            brand = input("Бренд: ")
            price = float(input("Ціна: "))
            supplier_id = int(input("ID постачальника: "))

            d_id = db.add_device(model, brand, price, supplier_id)
            print(f"Техніку додано! ID: {d_id}")

        elif choice == '3':
            d_id = int(input("ID техніки: "))
            quantity = int(input("Кількість: "))

            success, msg = db.register_purchase(d_id, quantity)
            print(msg)

        elif choice == '4':
            s_id = int(input("ID постачальника: "))

            devices = db.get_devices_by_supplier(s_id)

            print(f"\n--- Техніка постачальника #{s_id} ---")

            for d in devices:
                print(f"[{d[0]}] {d[1]} {d[2]} - {d[3]} грн")

        elif choice == '5':
            brand = input("Введіть бренд: ")

            result = db.get_total_purchase_sum_by_brand(brand)

            if result:
                print(f"Загальна сума закупівель бренду {result[0]}: {result[1]} грн")
            else:
                print("Закупівель для цього бренду не знайдено.")

        elif choice == '6':
            print("Роботу завершено.")
            break

        else:
            print("Невідома команда.")


if __name__ == "__main__":
    main()
import os
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

import pyodbc
from PIL import Image, ImageTk


class Database:
    def __init__(self):
        self.server = "."
        self.database = "CarShowroom"
        self.master_conn_str = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            f"SERVER={self.server};"
            "DATABASE=master;"
            "Trusted_Connection=yes;"
        )

        self.db_conn_str = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            "Trusted_Connection=yes;"
        )

        self.conn = None
        self.setup_database()

    def setup_database(self):
        self.create_database()
        self.connect()
        self.create_tables()
        self.create_procedures()

    def connect(self):
        self.conn = pyodbc.connect(self.db_conn_str)

    def create_database(self):
        conn = pyodbc.connect(self.master_conn_str, autocommit=True)
        cursor = conn.cursor()
        cursor.execute(
            f"""
        IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = '{self.database}')
        CREATE DATABASE {self.database}
        """
        )
        conn.close()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute(
            """
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Brand')
        CREATE TABLE Brand (
            BrandID VARCHAR(50) PRIMARY KEY,
            BrandName NVARCHAR(100) NOT NULL
        )
        """
        )

        cursor.execute(
            """
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Model')
        CREATE TABLE Model (
            ModelID VARCHAR(50) PRIMARY KEY,
            BrandID VARCHAR(50) NOT NULL,
            ModelName NVARCHAR(100) NOT NULL,
            Year INT,
            FOREIGN KEY (BrandID) REFERENCES Brand(BrandID)
        )
        """
        )

        cursor.execute(
            """
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Car')
        CREATE TABLE Car (
            CarID VARCHAR(50) PRIMARY KEY,
            ModelID VARCHAR(50) NOT NULL,
            Color NVARCHAR(50),
            Price DECIMAL(18,0) NOT NULL,
            Mileage INT,
            Gearbox NVARCHAR(20),
            FuelType NVARCHAR(20),
            Status NVARCHAR(20) DEFAULT N'موجود',
            Description NVARCHAR(MAX),
            FOREIGN KEY (ModelID) REFERENCES Model(ModelID)
        )
        """
        )

        cursor.execute(
            """
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Customer')
        CREATE TABLE Customer (
            CustomerID VARCHAR(50) PRIMARY KEY,
            FullName NVARCHAR(150),
            Phone NVARCHAR(20),
            NationalCode CHAR(10),
            Address NVARCHAR(300)
        )
        """
        )

        cursor.execute(
            """
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Employee')
        CREATE TABLE Employee (
            EmployeeID VARCHAR(50) PRIMARY KEY,
            FullName NVARCHAR(150),
            Phone NVARCHAR(20),
            Position NVARCHAR(50)
        )
        """
        )

        cursor.execute(
            """
        IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Sale')
        CREATE TABLE Sale (
            SaleID VARCHAR(50) PRIMARY KEY,
            CarID VARCHAR(50),
            CustomerID VARCHAR(50),
            EmployeeID VARCHAR(50),
            SaleDate DATE,
            FinalPrice DECIMAL(18,0),
            PaymentMethod NVARCHAR(50),
            Notes NVARCHAR(MAX),
            FOREIGN KEY (CarID) REFERENCES Car(CarID),
            FOREIGN KEY (CustomerID) REFERENCES Customer(CustomerID),
            FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID)
        )
        """
        )

        self.conn.commit()

    def create_procedures(self):
        cursor = self.conn.cursor()

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE InsertBrand
            @BrandID VARCHAR(50),
            @BrandName NVARCHAR(100)
        AS
        INSERT INTO Brand VALUES (@BrandID, @BrandName)
        """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE UpdateBrand
                @BrandID VARCHAR(50),
                @BrandName NVARCHAR(100)
            AS
            BEGIN
                UPDATE Brand
                SET BrandName = @BrandName
                WHERE BrandID = @BrandID
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE DeleteBrand
                @BrandID VARCHAR(50)
            AS
            BEGIN
                DELETE FROM Brand
                WHERE BrandID = @BrandID
            END
            """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE GetBrandList
        AS
        SELECT BrandID, BrandName FROM Brand ORDER BY BrandName
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE InsertModel
            @ModelID VARCHAR(50),
            @BrandID VARCHAR(50),
            @ModelName NVARCHAR(100),
            @Year INT
        AS
        INSERT INTO Model VALUES (@ModelID, @BrandID, @ModelName, @Year)
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE UpdateModel
            @ModelID VARCHAR(50),
            @BrandID VARCHAR(50),
            @ModelName NVARCHAR(100),
            @Year INT
        AS
        BEGIN
            UPDATE Model
            SET
                BrandID = @BrandID,
                ModelName = @ModelName,
                Year = @Year
            WHERE ModelID = @ModelID
        END
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE DeleteModel
            @ModelID VARCHAR(50)
        AS
        BEGIN
            DELETE FROM Model
            WHERE ModelID = @ModelID
        END
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE GetModelList
        AS
        SELECT m.ModelID, m.ModelName, m.Year, b.BrandName
        FROM Model m
        JOIN Brand b ON m.BrandID = b.BrandID
        ORDER BY b.BrandName, m.ModelName
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE InsertCar
            @CarID VARCHAR(50),
            @ModelID VARCHAR(50),
            @Color NVARCHAR(50),
            @Price DECIMAL(18,0),
            @Mileage INT,
            @Gearbox NVARCHAR(20),
            @FuelType NVARCHAR(20),
            @Status NVARCHAR(20),
            @Description NVARCHAR(MAX)
        AS
        INSERT INTO Car (CarID, ModelID, Color, Price, Mileage, Gearbox, FuelType, Status, Description)
        VALUES (@CarID, @ModelID, @Color, @Price, @Mileage, @Gearbox, @FuelType, @Status, @Description)
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE UpdateCar
            @CarID VARCHAR(50),
            @ModelID VARCHAR(50),
            @Color NVARCHAR(50),
            @Price DECIMAL(18,0),
            @Mileage INT,
            @Gearbox NVARCHAR(20),
            @FuelType NVARCHAR(20),
            @Status NVARCHAR(20),
            @Description NVARCHAR(MAX)
        AS
        BEGIN
            UPDATE Car
            SET
                ModelID = @ModelID,
                Color = @Color,
                Price = @Price,
                Mileage = @Mileage,
                Gearbox = @Gearbox,
                FuelType = @FuelType,
                Status = @Status,
                Description = @Description
            WHERE CarID = @CarID
        END
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE DeleteCar
            @CarID VARCHAR(50)
        AS
        BEGIN
            DELETE FROM Car
            WHERE CarID = @CarID
        END
        """
        )

        cursor.execute(
            """
        CREATE OR ALTER PROCEDURE GetCarList
        AS
        SELECT
            c.CarID,
            b.BrandName + ' ' + m.ModelName + ' ' + CAST(m.Year AS VARCHAR) AS FullName,
            c.Color, c.Price, c.Mileage, c.Status, c.Gearbox, c.FuelType, c.Description
        FROM Car c
        JOIN Model m ON c.ModelID = m.ModelID
        JOIN Brand b ON m.BrandID = b.BrandID
        """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE InsertEmployee
                @EmployeeID VARCHAR(50),
                @FullName NVARCHAR(150),
                @Phone NVARCHAR(20),
                @Position NVARCHAR(50)
            AS
            INSERT INTO Employee (EmployeeID, FullName, Phone, Position)
            VALUES (@EmployeeID, @FullName, @Phone, @Position)
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE UpdateEmployee
                @EmployeeID VARCHAR(50),
                @FullName NVARCHAR(150),
                @Phone NVARCHAR(20),
                @Position NVARCHAR(50)
            AS
            BEGIN
                UPDATE Employee
                SET FullName = @FullName,
                    Phone = @Phone,
                    Position = @Position
                WHERE EmployeeID = @EmployeeID
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE DeleteEmployee
                @EmployeeID VARCHAR(50)
            AS
            BEGIN
                DELETE FROM Employee
                WHERE EmployeeID = @EmployeeID
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE GetEmployeeList
            AS
            SELECT EmployeeID, FullName, Phone, Position
            FROM Employee
            ORDER BY FullName
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE InsertCustomer
                @CustomerID VARCHAR(50),
                @FullName NVARCHAR(150),
                @Phone NVARCHAR(20),
                @NationalCode CHAR(10),
                @Address NVARCHAR(300)
            AS
            INSERT INTO Customer (CustomerID, FullName, Phone, NationalCode, Address)
            VALUES (@CustomerID, @FullName, @Phone, @NationalCode, @Address)
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE UpdateCustomer
                @CustomerID VARCHAR(50),
                @FullName NVARCHAR(150),
                @Phone NVARCHAR(20),
                @NationalCode CHAR(10),
                @Address NVARCHAR(300)
            AS
            BEGIN
                UPDATE Customer
                SET FullName = @FullName,
                    Phone = @Phone,
                    NationalCode = @NationalCode,
                    Address = @Address
                WHERE CustomerID = @CustomerID
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE DeleteCustomer
                @CustomerID VARCHAR(50)
            AS
            BEGIN
                DELETE FROM Customer
                WHERE CustomerID = @CustomerID
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE GetCustomerList
            AS
            SELECT CustomerID, FullName, Phone, NationalCode, Address
            FROM Customer
            ORDER BY FullName
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE InsertSale
                @SaleID VARCHAR(50),
                @CarID VARCHAR(50),
                @CustomerID VARCHAR(50),
                @EmployeeID VARCHAR(50),
                @SaleDate DATE,
                @FinalPrice DECIMAL(18,0),
                @PaymentMethod NVARCHAR(50),
                @Notes NVARCHAR(MAX)
            AS
            BEGIN
                INSERT INTO Sale (SaleID, CarID, CustomerID, EmployeeID, SaleDate, FinalPrice, PaymentMethod, Notes)
                VALUES (@SaleID, @CarID, @CustomerID, @EmployeeID, @SaleDate, @FinalPrice, @PaymentMethod, @Notes);

                -- تغییر وضعیت خودرو به فروخته شده
                UPDATE Car
                SET Status = N'فروخته شده'
                WHERE CarID = @CarID;
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE UpdateSale
                @SaleID VARCHAR(50),
                @CarID VARCHAR(50),
                @CustomerID VARCHAR(50),
                @EmployeeID VARCHAR(50),
                @SaleDate DATE,
                @FinalPrice DECIMAL(18,0),
                @PaymentMethod NVARCHAR(50),
                @Notes NVARCHAR(MAX)
            AS
            BEGIN
                UPDATE Sale
                SET CarID = @CarID,
                    CustomerID = @CustomerID,
                    EmployeeID = @EmployeeID,
                    SaleDate = @SaleDate,
                    FinalPrice = @FinalPrice,
                    PaymentMethod = @PaymentMethod,
                    Notes = @Notes
                WHERE SaleID = @SaleID;
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE DeleteSale
                @SaleID VARCHAR(50)
            AS
            BEGIN
                -- قبل از حذف، وضعیت خودرو را به موجود برگردانید
                DECLARE @CarID VARCHAR(50)
                SELECT @CarID = CarID FROM Sale WHERE SaleID = @SaleID;

                DELETE FROM Sale WHERE SaleID = @SaleID;

                IF @CarID IS NOT NULL
                BEGIN
                    UPDATE Car
                    SET Status = N'موجود'
                    WHERE CarID = @CarID;
                END
            END
            """
        )

        cursor.execute(
            """
            CREATE OR ALTER PROCEDURE GetSaleList
            AS
            SELECT
                s.SaleID,
                s.SaleDate,
                s.FinalPrice,
                c.FullName AS CustomerName,
                e.FullName AS EmployeeName,
                b.BrandName + ' ' + m.ModelName + ' ' + CAST(m.Year AS VARCHAR) AS CarFullName
            FROM Sale s
            JOIN Customer c ON s.CustomerID = c.CustomerID
            JOIN Employee e ON s.EmployeeID = e.EmployeeID
            JOIN Car carTbl ON s.CarID = carTbl.CarID
            JOIN Model m ON carTbl.ModelID = m.ModelID
            JOIN Brand b ON m.BrandID = b.BrandID
            ORDER BY s.SaleDate DESC
            """
        )

        self.conn.commit()

    def execute(self, proc_name, params=()):
        if not self.conn:
            return False
        try:
            cursor = self.conn.cursor()
            placeholders = ", ".join(["?"] * len(params))
            cursor.execute(f"EXEC {proc_name} {placeholders}", params)
            self.conn.commit()
            return True
        except pyodbc.Error as e:
            messagebox.showerror("خطای دیتابیس", str(e))
            return False

    def fetch(self, proc_name, params=()):
        if not self.conn:
            return []
        try:
            cursor = self.conn.cursor()
            cursor.execute("SET NOCOUNT ON;")
            placeholders = ", ".join(["?"] * len(params)) if params else ""
            cursor.execute(f"EXEC {proc_name} {placeholders}", params if params else ())
            columns = [col[0] for col in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
        except pyodbc.Error as e:
            messagebox.showerror("خطای دیتابیس", str(e))
            return []


class CRUDForm:
    def __init__(
        self,
        root,
        db,
        title,
        insert_proc,
        update_proc,
        delete_proc,
        get_proc,
        fields,
        on_save,
    ):
        self.root = root
        self.db = db
        self.title = title
        self.insert_proc = insert_proc
        self.update_proc = update_proc
        self.delete_proc = delete_proc
        self.get_proc = get_proc
        self.fields = fields
        self.on_save = on_save
        self.selected_id = None
        self.combo_data = {}
        self.root.title(title)
        self.root.geometry("900x700")
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        self.entries = {}
        row = 0
        for label, field_type in self.fields.items():
            ttk.Label(frame, text=label + ":").grid(
                row=row, column=1, pady=8, sticky="e"
            )
            if field_type == "combo":
                combo = ttk.Combobox(frame, width=37, state="readonly")
                combo.grid(row=row, column=0, pady=8)
                self.entries[label] = combo
            else:
                entry = ttk.Entry(frame, width=40)
                entry.grid(row=row, column=0, pady=8)
                self.entries[label] = entry
            row += 1

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="ثبت جدید", command=self.insert).pack(
            side=tk.LEFT, padx=10
        )
        ttk.Button(btn_frame, text="ویرایش انتخاب‌شده", command=self.update).pack(
            side=tk.LEFT, padx=10
        )
        ttk.Button(btn_frame, text="حذف انتخاب‌شده", command=self.delete).pack(
            side=tk.LEFT, padx=10
        )
        ttk.Button(btn_frame, text="بستن", command=self.root.destroy).pack(
            side=tk.LEFT, padx=10
        )

        self.tree = ttk.Treeview(frame, height=15)
        self.tree.grid(row=row + 1, column=0, columnspan=2, pady=20, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        frame.grid_rowconfigure(row + 1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        data = self.db.fetch(self.get_proc)
        if not data:
            return
        columns = ["ID"] + list(self.fields.keys())
        self.tree["columns"] = columns[1:]
        for col in columns[1:]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="center")
        for item in data:
            id_val = item[list(item.keys())[0]]
            values = [item.get(k.replace(" ", ""), "") for k in self.fields.keys()]
            self.tree.insert("", "end", values=(id_val,) + tuple(values))
        self.load_combos()

    def load_combos(self):
        pass

    def on_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        self.selected_id = values[0]
        for i, label in enumerate(self.fields.keys()):
            widget = self.entries[label]
            val = values[i] if len(values) > i else ""
            if isinstance(widget, ttk.Combobox):
                widget.set(val)
            else:
                widget.delete(0, tk.END)
                widget.insert(0, val)

    def insert(self):
        params = self.get_params()
        if params and self.db.execute(self.insert_proc, params):
            messagebox.showinfo("موفقیت", "با موفقیت ثبت شد")
            self.clear()
            self.load_data()
            self.on_save()

    def update(self):
        if not self.selected_id:
            messagebox.showwarning("هشدار", "ابتدا یک مورد از لیست انتخاب کنید")
            return
        params = self.get_params(for_update=True)
        if params and self.db.execute(self.update_proc, (self.selected_id,) + params):
            messagebox.showinfo("موفقیت", "با موفقیت ویرایش شد")
            self.clear()
            self.load_data()
            self.on_save()

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("هشدار", "ابتدا یک مورد از لیست انتخاب کنید")
            return
        if messagebox.askyesno("تأیید حذف", "آیا مطمئن هستید؟"):
            if self.db.execute(self.delete_proc, (self.selected_id,)):
                messagebox.showinfo("موفقیت", "با موفقیت حذف شد")
                self.clear()
                self.load_data()
                self.on_save()

    def get_params(self, for_update=False):
        pass

    def clear(self):
        self.selected_id = None
        for widget in self.entries.values():
            if isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, tk.END)


class BrandForm(CRUDForm):
    def __init__(self, root, db, on_save):
        fields = {"شناسه برند": "entry", "نام برند": "entry"}
        super().__init__(
            root,
            db,
            "مدیریت برند",
            "InsertBrand",
            "UpdateBrand",
            "DeleteBrand",
            "GetBrandList",
            fields,
            on_save,
        )

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        data = self.db.fetch(self.get_proc)
        if not data:
            return

        self.tree["columns"] = ("BrandID", "BrandName")
        self.tree.heading("BrandID", text="شناسه برند")
        self.tree.heading("BrandName", text="نام برند")
        self.tree.column("BrandID", width=200, anchor="center")
        self.tree.column("BrandName", width=300, anchor="center")
        for item in data:
            self.tree.insert("", "end", values=(item["BrandID"], item["BrandName"]))

    def get_params(self, for_update=False):
        bid = self.entries["شناسه برند"].get().strip()
        name = self.entries["نام برند"].get().strip()
        if not bid or not name:
            messagebox.showwarning("هشدار", "همه فیلدها اجباری هستند")
            return None
        if for_update:
            return (name,)
        return (bid, name)


class ModelForm(CRUDForm):
    def __init__(self, root, db, on_save):
        fields = {
            "شناسه مدل": "entry",
            "برند": "combo",
            "نام مدل": "entry",
            "سال": "entry",
        }
        super().__init__(
            root,
            db,
            "مدیریت مدل",
            "InsertModel",
            "UpdateModel",
            "DeleteModel",
            "GetModelList",
            fields,
            on_save,
        )

        self.load_combos()

    def load_combos(self):
        brands = self.db.fetch("GetBrandList")
        names = [b["BrandName"] for b in brands]
        self.combo_data["برند"] = {b["BrandName"]: b["BrandID"] for b in brands}
        self.entries["برند"]["values"] = names

    def get_params(self, for_update=False):
        mid = self.entries["شناسه مدل"].get().strip()
        brand_name = self.entries["برند"].get()
        mname = self.entries["نام مدل"].get().strip()
        year_str = self.entries["سال"].get().strip()
        if not all([mid, brand_name, mname]):
            messagebox.showwarning("هشدار", "فیلدهای اصلی اجباری هستند")
            return None
        bid = self.combo_data["برند"][brand_name]
        year = int(year_str) if year_str else None
        if for_update:
            return (bid, mname, year)
        return (mid, bid, mname, year)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        data = self.db.fetch(self.get_proc)
        if not data:
            return

        self.tree["columns"] = (
            "ModelID",
            "BrandName",
            "ModelName",
            "Year",
        )

        headers = {
            "ModelID": "شناسه مدل",
            "BrandName": "برند",
            "ModelName": "نام مدل",
            "Year": "سال",
        }

        for col, text in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, anchor="center", width=180)

        for m in data:
            self.tree.insert(
                "",
                "end",
                values=(
                    m["ModelID"],
                    m["BrandName"],
                    m["ModelName"],
                    m["Year"] if m["Year"] is not None else "",
                ),
            )

        self.load_combos()


class CarForm(CRUDForm):
    def __init__(self, root, db, on_save):
        fields = {
            "شناسه خودرو": "entry",
            "مدل": "combo",
            "رنگ": "entry",
            "قیمت (تومان)": "entry",
            "کارکرد (km)": "entry",
            "گیربکس": "entry",
            "نوع سوخت": "entry",
            "وضعیت": "entry",
            "توضیحات": "entry",
        }
        super().__init__(
            root,
            db,
            "مدیریت خودرو",
            "InsertCar",
            "UpdateCar",
            "DeleteCar",
            "GetCarList",
            fields,
            on_save,
        )
        self.load_combos()

    def load_combos(self):
        models = self.db.fetch("GetModelList")
        if models:
            full_names = [
                f"{m['BrandName']} {m['ModelName']} {m['Year'] or ''}".strip()
                for m in models
            ]
            self.combo_data["مدل"] = {
                name: m["ModelID"] for name, m in zip(full_names, models)
            }
            self.entries["مدل"]["values"] = full_names
        else:
            self.combo_data["مدل"] = {}
            self.entries["مدل"]["values"] = []

    def get_params(self, for_update=False):
        cid = self.entries["شناسه خودرو"].get().strip()
        model_name = self.entries["مدل"].get()
        if not cid or not model_name:
            messagebox.showwarning("هشدار", "شناسه و مدل اجباری هستند")
            return None
        if "مدل" not in self.combo_data or model_name not in self.combo_data["مدل"]:
            messagebox.showwarning("هشدار", "لطفاً یک مدل معتبر انتخاب کنید")
            return None
        mid = self.combo_data["مدل"][model_name]
        color = self.entries["رنگ"].get().strip()
        price = int(self.entries["قیمت (تومان)"].get().replace(",", "").strip() or 0)
        mileage = int(self.entries["کارکرد (km)"].get().replace(",", "").strip() or 0)
        gearbox = self.entries["گیربکس"].get().strip()
        fuel = self.entries["نوع سوخت"].get().strip()
        status = self.entries["وضعیت"].get().strip() or "موجود"
        desc = self.entries["توضیحات"].get()
        if for_update:
            return (mid, color, price, mileage, gearbox, fuel, status, desc)
        return (cid, mid, color, price, mileage, gearbox, fuel, status, desc)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        data = self.db.fetch(self.get_proc)
        if not data:
            return

        self.tree["columns"] = (
            "CarID",
            "FullName",
            "Color",
            "Price",
            "Mileage",
            "Gearbox",
            "FuelType",
            "Status",
            "Description",
        )

        headers = {
            "CarID": "شناسه خودرو",
            "FullName": "نام خودرو",
            "Color": "رنگ",
            "Price": "قیمت",
            "Mileage": "کارکرد",
            "Gearbox": "گیربکس",
            "FuelType": "نوع سوخت",
            "Status": "وضعیت",
            "Description": "توضیحات",
        }

        for col, text in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, anchor="center", width=150)

        for c in data:
            self.tree.insert(
                "",
                "end",
                values=(
                    c["CarID"],
                    c["FullName"],
                    c["Color"],
                    f"{c['Price']:,}",
                    f"{c['Mileage']:,}",
                    c["Gearbox"],
                    c["FuelType"],
                    c["Status"],
                    c["Description"],
                ),
            )


class CustomerForm(CRUDForm):
    def __init__(self, root, db, on_save):
        fields = {
            "شناسه مشتری": "entry",
            "نام کامل": "entry",
            "تلفن": "entry",
            "کد ملی": "entry",
            "آدرس": "entry",
        }
        super().__init__(
            root,
            db,
            "مدیریت مشتری",
            "InsertCustomer",
            "UpdateCustomer",
            "DeleteCustomer",
            "GetCustomerList",
            fields,
            on_save,
        )

    def get_params(self, for_update=False):
        cid = self.entries["شناسه مشتری"].get().strip()
        name = self.entries["نام کامل"].get().strip()
        if not cid or not name:
            messagebox.showwarning("هشدار", "شناسه و نام اجباری هستند")
            return None
        phone = self.entries["تلفن"].get().strip()
        nat = self.entries["کد ملی"].get().strip()
        addr = self.entries["آدرس"].get().strip()
        if for_update:
            return (name, phone, nat, addr)
        return (cid, name, phone, nat, addr)

    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        data = self.db.fetch(self.get_proc)
        if not data:
            return

        self.tree["columns"] = (
            "CustomerID",
            "FullName",
            "Phone",
            "NationalCode",
            "Address",
        )
        headers = {
            "CustomerID": "شناسه مشتری",
            "FullName": "نام کامل",
            "Phone": "تلفن",
            "NationalCode": "کد ملی",
            "Address": "آدرس",
        }

        for col, text in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, anchor="center", width=150)

        for c in data:
            self.tree.insert(
                "",
                "end",
                values=(
                    c["CustomerID"],
                    c["FullName"],
                    c["Phone"],
                    c["NationalCode"],
                    c["Address"],
                ),
            )


class EmployeeForm(CRUDForm):
    def __init__(self, root, db, on_save):
        fields = {
            "شناسه کارمند": "entry",
            "نام کامل": "entry",
            "تلفن": "entry",
            "سمت": "entry",
        }
        super().__init__(
            root,
            db,
            "مدیریت کارمند",
            "InsertEmployee",
            "UpdateEmployee",
            "DeleteEmployee",
            "GetEmployeeList",
            fields,
            on_save,
        )

    def get_params(self, for_update=False):
        eid = self.entries["شناسه کارمند"].get().strip()
        name = self.entries["نام کامل"].get().strip()
        if not eid or not name:
            messagebox.showwarning("هشدار", "شناسه و نام اجباری هستند")
            return None
        phone = self.entries["تلفن"].get().strip()
        pos = self.entries["سمت"].get().strip()
        if for_update:
            return (name, phone, pos)
        return (eid, name, phone, pos)

    def load_data(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        data = self.db.fetch(self.get_proc)
        if not data:
            return

        self.tree["columns"] = ("EmployeeID", "FullName", "Phone", "Position")
        headers = {
            "EmployeeID": "شناسه کارمند",
            "FullName": "نام کامل",
            "Phone": "تلفن",
            "Position": "سمت",
        }

        for col, text in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, anchor="center", width=150)

        for emp in data:
            self.tree.insert(
                "",
                "end",
                values=(
                    emp["EmployeeID"],
                    emp["FullName"],
                    emp["Phone"],
                    emp["Position"],
                ),
            )


class SaleForm:
    def __init__(self, root, db, on_save):
        self.root = root
        self.db = db
        self.on_save = on_save
        self.root.title("ثبت فروش")
        self.root.geometry("700x650")
        self.create_widgets()
        self.load_combos()
        self.load_sales()

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        labels = [
            "شناسه فروش",
            "خودرو (فقط موجود)",
            "مشتری",
            "کارمند",
            "تاریخ فروش (YYYY-MM-DD)",
            "قیمت نهایی",
            "روش پرداخت",
            "یادداشت",
        ]
        self.entries = {}
        for i, label in enumerate(labels):
            ttk.Label(frame, text=label + ":").grid(row=i, column=1, pady=8, sticky="e")
            if label in ["خودرو (فقط موجود)", "مشتری", "کارمند"]:
                combo = ttk.Combobox(frame, width=37, state="readonly")
                combo.grid(row=i, column=0, pady=8)
                self.entries[label] = combo
            else:
                entry = ttk.Entry(frame, width=40)
                entry.grid(row=i, column=0, pady=8)
                self.entries[label] = entry

        self.entries["تاریخ فروش (YYYY-MM-DD)"].insert(0, date.today().isoformat())

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=len(labels), column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="ثبت فروش", command=self.save).pack(
            side=tk.LEFT, padx=20
        )
        ttk.Button(btn_frame, text="بستن", command=self.root.destroy).pack(
            side=tk.LEFT, padx=20
        )

        self.tree = ttk.Treeview(frame, height=10)
        self.tree["columns"] = ("شناسه", "تاریخ", "قیمت", "مشتری", "کارمند", "خودرو")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")
        self.tree.grid(
            row=len(labels) + 1, column=0, columnspan=2, pady=20, sticky="nsew"
        )

    def load_combos(self):
        cars = [c for c in self.db.fetch("GetCarList") if c["Status"] == "موجود"]
        car_names = [c["FullName"] for c in cars]
        self.car_map = {name: c["CarID"] for name, c in zip(car_names, cars)}
        self.entries["خودرو (فقط موجود)"]["values"] = car_names

        customers = self.db.fetch("GetCustomerList")
        cust_names = [c["FullName"] for c in customers]
        self.cust_map = {
            name: c["CustomerID"] for name, c in zip(cust_names, customers)
        }
        self.entries["مشتری"]["values"] = cust_names

        employees = self.db.fetch("GetEmployeeList")
        emp_names = [e["FullName"] for e in employees]
        self.emp_map = {name: e["EmployeeID"] for name, e in zip(emp_names, employees)}
        self.entries["کارمند"]["values"] = emp_names

    def load_sales(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        sales = self.db.fetch("GetSaleList")
        for s in sales:
            self.tree.insert(
                "",
                "end",
                values=(
                    s["SaleID"],
                    s["SaleDate"],
                    f"{s['FinalPrice']:,}",
                    s["CustomerName"],
                    s["EmployeeName"],
                    s["CarFullName"],
                ),
            )

    def save(self):
        sid = self.entries["شناسه فروش"].get().strip()
        car = self.entries["خودرو (فقط موجود)"].get()
        cust = self.entries["مشتری"].get()
        emp = self.entries["کارمند"].get()
        date_str = self.entries["تاریخ فروش (YYYY-MM-DD)"].get().strip()
        price_str = self.entries["قیمت نهایی"].get().replace(",", "").strip()
        method = self.entries["روش پرداخت"].get().strip()
        notes = self.entries["یادداشت"].get()

        if not all([sid, car, cust, emp, date_str, price_str]):
            messagebox.showwarning("هشدار", "فیلدهای اصلی را پر کنید")
            return

        try:
            price = int(price_str)
            sale_date = date.fromisoformat(date_str)
            params = (
                sid,
                self.car_map[car],
                self.cust_map[cust],
                self.emp_map[emp],
                sale_date,
                price,
                method,
                notes,
            )
            if self.db.execute("InsertSale", params):
                messagebox.showinfo("موفقیت", "فروش ثبت شد و وضعیت خودرو تغییر کرد")
                self.load_sales()
                self.load_combos()
                self.on_save()
        except ValueError:
            messagebox.showerror("خطا", "قیمت یا تاریخ نامعتبر است")


class PriceListForm:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.root.title("لیست قیمت خودروها")
        self.root.geometry("700x600")
        self.create_widgets()
        self.load_prices()

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text="لیست قیمت خودروها (از ارزان به گران)",
            font=("Tahoma", 16, "bold"),
        ).pack(pady=10)

        self.tree = ttk.Treeview(
            frame, columns=("FullName", "Price"), show="headings", height=20
        )
        self.tree.heading("FullName", text="نام خودرو")
        self.tree.heading("Price", text="قیمت (تومان)")
        self.tree.column("FullName", width=400, anchor="w")
        self.tree.column("Price", width=200, anchor="e")
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)

    def load_prices(self):
        cars = self.db.fetch("GetCarList")
        cars_sorted = sorted(cars, key=lambda x: x["Price"])

        for item in self.tree.get_children():
            self.tree.delete(item)

        for car in cars_sorted:
            self.tree.insert("", "end", values=(car["FullName"], f"{car['Price']:,}"))


class MainWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("نمایشگاه خودرو لوکس")
        self.root.state("zoomed")
        self.db = Database()
        self.image_folder = os.path.join(os.path.dirname(__file__), "car_images")
        os.makedirs(self.image_folder, exist_ok=True)
        self.create_widgets()
        self.refresh_cars()

    def create_widgets(self):
        header = ttk.Frame(self.root)
        header.pack(fill=tk.X, pady=20)
        ttk.Label(
            header, text="نمایشگاه خودرو لوکس", font=("B Nazanin", 32, "bold")
        ).pack(side=tk.RIGHT, padx=60)

        search_frame = ttk.Frame(header)
        search_frame.pack(side=tk.LEFT, padx=60)
        self.search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_var, width=40, font=14).pack(
            side=tk.LEFT, padx=10
        )
        ttk.Button(search_frame, text="جستجو", command=self.search).pack(side=tk.LEFT)

        menu = ttk.Frame(self.root, width=260, relief="groove")
        menu.pack(side=tk.RIGHT, fill=tk.Y, padx=20, pady=20)
        menu.pack_propagate(False)

        buttons = [
            (
                "مدیریت برند",
                lambda: BrandForm(tk.Toplevel(self.root), self.db, self.refresh_cars),
            ),
            (
                "مدیریت مدل",
                lambda: ModelForm(tk.Toplevel(self.root), self.db, self.refresh_cars),
            ),
            (
                "مدیریت خودرو",
                lambda: CarForm(tk.Toplevel(self.root), self.db, self.refresh_cars),
            ),
            (
                "مدیریت مشتری",
                lambda: CustomerForm(
                    tk.Toplevel(self.root), self.db, self.refresh_cars
                ),
            ),
            (
                "مدیریت کارمند",
                lambda: EmployeeForm(
                    tk.Toplevel(self.root), self.db, self.refresh_cars
                ),
            ),
            (
                "ثبت فروش",
                lambda: SaleForm(tk.Toplevel(self.root), self.db, self.refresh_cars),
            ),
            (
                "لیست قیمت خودروها",
                lambda: PriceListForm(tk.Toplevel(self.root), self.db),
            ),
        ]
        for text, cmd in buttons:
            ttk.Button(menu, text=text, command=cmd, width=24).pack(pady=12, padx=20)

        self.canvas = tk.Canvas(self.root, bg="#f8f8f8")
        scrollbar = ttk.Scrollbar(
            self.root, orient="vertical", command=self.canvas.yview
        )
        self.scroll_frame = ttk.Frame(self.canvas)
        self.scroll_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.images = []

    def refresh_cars(self):
        self.load_cars(self.db.fetch("GetCarList"))

    def load_cars(self, cars):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.images.clear()

        if not cars:
            ttk.Label(
                self.scroll_frame,
                text="هیچ خودرویی موجود نیست",
                font=("Tahoma", 20),
                foreground="gray",
            ).pack(pady=200)
            return

        for i, car in enumerate(cars):
            frame = ttk.Frame(
                self.scroll_frame, relief="raised", padding=20, borderwidth=3
            )
            frame.grid(row=i // 3, column=i % 3, padx=30, pady=30, sticky="nsew")

            img_path = os.path.join(self.image_folder, f"{car['CarID']}.jpg")
            if os.path.exists(img_path):
                try:
                    img = Image.open(img_path).resize((360, 240), Image.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.images.append(photo)
                    ttk.Label(frame, image=photo).pack()
                except:
                    ttk.Label(frame, text="خطا در تصویر", foreground="red").pack(
                        pady=100
                    )
            else:
                ttk.Label(frame, text="بدون تصویر", foreground="gray").pack(pady=100)

            ttk.Label(frame, text=car["FullName"], font=("B Nazanin", 18, "bold")).pack(
                pady=8
            )
            ttk.Label(frame, text=f"رنگ: {car['Color']}").pack()
            ttk.Label(
                frame, text=f"قیمت: {car['Price']:,} تومان", font=("Tahoma", 14, "bold")
            ).pack(pady=5)
            ttk.Label(frame, text=f"کارکرد: {car['Mileage']:,} کیلومتر").pack()
            color = "green" if car["Status"] == "موجود" else "red"
            ttk.Label(
                frame,
                text=f"وضعیت: {car['Status']}",
                foreground=color,
                font=("Tahoma", 14, "bold"),
            ).pack(pady=10)

        for c in range(3):
            self.scroll_frame.grid_columnconfigure(c, weight=1)

    def search(self):
        query = self.search_var.get().strip().lower()
        all_cars = self.db.fetch("GetCarList")
        if query:
            filtered = [
                c
                for c in all_cars
                if query in c["FullName"].lower() or query in str(c["Price"])
            ]
            self.load_cars(filtered)
        else:
            self.load_cars(all_cars)


if __name__ == "__main__":
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()

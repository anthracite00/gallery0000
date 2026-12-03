import customtkinter as ctk
from tkinter import filedialog, messagebox
import json
import os
import time
import random
import string
from PIL import Image

ctk.set_appearance_mode("dark") 
ctk.set_default_color_theme("blue")

CATEGORIES = [
    ("casual", "👕 Повседневное"), ("home", "🏠 Домашнее"), ("formal", "💎 Формальное"),
    ("sport", "🏃‍♀️ Спортивное"), ("sleep", "🛏️ Спальное"), ("underwear", "🎀 Бельё"),
    ("work", "💼 Работа"), ("beach", "⛱️ Пляжное"), ("outer", "🧥 Верхняя"),
    ("vintage", "📦 Винтаж"), ("historical", "🏛️ Историческое"), ("fantasy", "✨ Фэнтези"),
    ("wedding", "💍 Свадебное"), ("other", "🏷️ Другое")
]

class WardrobeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Wardrobe Manager PRO")
        self.geometry("600x800")
        self.resizable(False, False)
        
        self.image_path = None
        self.selected_category = "casual"

        # --- 1. КАРТИНКА ---
        self.btn_image = ctk.CTkButton(self, text="📷 Выбрать картинку", font=("Arial", 16, "bold"), height=40, command=self.load_image)
        self.btn_image.pack(pady=(20, 5), padx=20, fill="x")
        self.lbl_image = ctk.CTkLabel(self, text="Файл не выбран", text_color="gray")
        self.lbl_image.pack()

        # --- 2. НАЗВАНИЕ ---
        ctk.CTkLabel(self, text="Название наряда:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(15, 0))
        
        frame_name = ctk.CTkFrame(self, fg_color="transparent")
        frame_name.pack(fill="x", padx=20, pady=5)
        
        self.entry_name = ctk.CTkEntry(frame_name, font=("Arial", 14), placeholder_text="Красное платье...")
        self.entry_name.pack(side="left", fill="x", expand=True)
        
        # Кнопка "Вставить" для названия
        btn_paste_name = ctk.CTkButton(frame_name, text="📋", width=40, command=lambda: self.paste_to_entry(self.entry_name))
        btn_paste_name.pack(side="right", padx=(5, 0))

        # --- 3. ОПИСАНИЕ ---
        ctk.CTkLabel(self, text="Описание (промпт для нейросети):", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(10, 0))
        
        # Кнопка "Вставить" для описания
        frame_desc = ctk.CTkFrame(self, fg_color="transparent")
        frame_desc.pack(fill="x", padx=20, pady=5)
        
        self.text_desc = ctk.CTkTextbox(frame_desc, font=("Arial", 14), height=100)
        self.text_desc.pack(side="left", fill="both", expand=True)
        
        btn_paste_desc = ctk.CTkButton(frame_desc, text="📋", width=40, command=lambda: self.paste_to_textbox(self.text_desc))
        btn_paste_desc.pack(side="right", anchor="n", padx=(5, 0))

        # --- 4. КАТЕГОРИИ ---
        ctk.CTkLabel(self, text="Категория:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        self.cat_frame = ctk.CTkScrollableFrame(self, height=150)
        self.cat_frame.pack(padx=20, fill="x")
        
        self.cat_buttons = {}
        for i, (cat_id, cat_name) in enumerate(CATEGORIES):
            btn = ctk.CTkButton(self.cat_frame, text=cat_name, fg_color="transparent", border_width=1, 
                                command=lambda c=cat_id: self.select_category(c))
            btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="ew")
            self.cat_buttons[cat_id] = btn
            
        for i in range(3):
            self.cat_frame.grid_columnconfigure(i, weight=1)
        self.select_category("casual")

        # --- 5. ПОЛ ---
        ctk.CTkLabel(self, text="Пол:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(15, 0))
        self.gender_var = ctk.StringVar(value="female")
        gender_frame = ctk.CTkFrame(self, fg_color="transparent")
        gender_frame.pack(anchor="w", padx=20)
        ctk.CTkRadioButton(gender_frame, text="Женский", variable=self.gender_var, value="female").pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(gender_frame, text="Мужской", variable=self.gender_var, value="male").pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(gender_frame, text="Унисекс", variable=self.gender_var, value="unisex").pack(side="left")

        # --- 6. КНОПКА СОХРАНЕНИЯ ---
        self.btn_save = ctk.CTkButton(self, text="💾 ДОБАВИТЬ В КАТАЛОГ", font=("Arial", 18, "bold"), height=50, 
                                      fg_color="#2e7d32", hover_color="#1b5e20", command=self.save_item)
        self.btn_save.pack(pady=20, padx=20, fill="x")

    # --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ДЛЯ ВСТАВКИ ---
    def paste_to_entry(self, entry_widget):
        try:
            text = self.clipboard_get()
            entry_widget.insert("end", text)
        except Exception:
            messagebox.showwarning("Ошибка", "Буфер обмена пуст или текст не скопирован.")

    def paste_to_textbox(self, textbox_widget):
        try:
            text = self.clipboard_get()
            textbox_widget.insert("end", text)
        except Exception:
            messagebox.showwarning("Ошибка", "Буфер обмена пуст или текст не скопирован.")

    def select_category(self, cat_id):
        for cid, btn in self.cat_buttons.items():
            btn.configure(fg_color="transparent", text_color=("black", "white"))
        self.cat_buttons[cat_id].configure(fg_color=("#3B8ED0", "#1F6AA5"), text_color="white")
        self.selected_category = cat_id

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")])
        if file_path:
            self.image_path = file_path
            self.lbl_image.configure(text=os.path.basename(file_path), text_color=("black", "white"))

    def save_item(self):
        if not self.image_path:
            messagebox.showerror("Ошибка", "Сначала выбери картинку!")
            return
        if not self.entry_name.get().strip():
            messagebox.showerror("Ошибка", "Напиши название!")
            return
        if not self.text_desc.get("1.0", "end-1c").strip():
            messagebox.showerror("Ошибка", "Напиши описание!")
            return

        try:
            new_id = ''.join(random.choices(string.hexdigits.lower(), k=14))
            ext = os.path.splitext(self.image_path)[1].lower()
            if ext == '.jpeg': ext = '.jpg'
            item_filename = f"{new_id}{ext}"
            
            dest_item = os.path.join("items", item_filename)
            dest_thumb = os.path.join("thumbs", item_filename)

            img = Image.open(self.image_path)
            if ext in ['.jpg', '.webp'] and img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            img.save(dest_item, quality=95)
            img.thumbnail((300, 300))
            img.save(dest_thumb, quality=85)

            with open("index.json", "r", encoding="utf-8") as f:
                data = json.load(f)

            new_item = {
                "id": new_id,
                "name": self.entry_name.get().strip(),
                "description": self.text_desc.get("1.0", "end-1c").strip(),
                "type": self.selected_category,
                "gender": self.gender_var.get(),
                "image": f"items/{item_filename}",
                "thumb": f"thumbs/{item_filename}",
                "addedAt": int(time.time() * 1000)
            }

            data["items"].insert(0, new_item)
            data["updatedAt"] = int(time.time() * 1000)

            with open("index.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            messagebox.showinfo("Успех", f"Наряд «{new_item['name']}» добавлен!")
            
            self.image_path = None
            self.lbl_image.configure(text="Файл не выбран", text_color="gray")
            self.entry_name.delete(0, "end")
            self.text_desc.delete("1.0", "end")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Что-то пошло не так:\n{e}")

if __name__ == "__main__":
    app = WardrobeApp()
    app.mainloop()
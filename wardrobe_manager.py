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
        self.title("Wardrobe Manager BATCH")
        
        self.geometry("700x700")
        self.minsize(600, 500) 
        
        self.image_paths = [] 
        self.current_index = 0 
        self.selected_category = "casual"

        # --- ГЛАВНЫЙ СКРОЛЛ-КОНТЕЙНЕР ---
        self.main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.main_scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # --- ВЕРХНЯЯ ПАНЕЛЬ (Загрузка) ---
        self.btn_load_folder = ctk.CTkButton(self.main_scroll, text="📁 Выбрать папку с картинками", font=("Arial", 16, "bold"), height=40, command=self.load_folder)
        self.btn_load_folder.pack(pady=(10, 5), padx=20, fill="x")
        
        self.lbl_counter = ctk.CTkLabel(self.main_scroll, text="Картинки не выбраны", font=("Arial", 14), text_color="gray")
        self.lbl_counter.pack()

        # --- БЛОК ПРЕДПРОСМОТРА ---
        self.frame_preview = ctk.CTkFrame(self.main_scroll, height=200, fg_color="#2b2b2b")
        self.frame_preview.pack(pady=10, padx=20, fill="x")
        self.frame_preview.pack_propagate(False) 

        self.lbl_image_preview = ctk.CTkLabel(self.frame_preview, text="")
        self.lbl_image_preview.pack(expand=True, pady=10)

        # --- 2. НАЗВАНИЕ ---
        ctk.CTkLabel(self.main_scroll, text="Название наряда:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(5, 0))
        frame_name = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        frame_name.pack(fill="x", padx=20, pady=5)
        
        self.entry_name = ctk.CTkEntry(frame_name, font=("Arial", 14), placeholder_text="Красное платье...")
        self.entry_name.pack(side="left", fill="x", expand=True)
        
        btn_paste_name = ctk.CTkButton(frame_name, text="📋", width=40, command=lambda: self.paste_to_entry(self.entry_name))
        btn_paste_name.pack(side="right", padx=(5, 0))

        # --- 3. ОПИСАНИЕ ---
        ctk.CTkLabel(self.main_scroll, text="Описание (промпт для нейросети):", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(5, 0))
        frame_desc = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        frame_desc.pack(fill="x", padx=20, pady=5)
        
        self.text_desc = ctk.CTkTextbox(frame_desc, font=("Arial", 14), height=80)
        self.text_desc.pack(side="left", fill="both", expand=True)
        
        btn_paste_desc = ctk.CTkButton(frame_desc, text="📋", width=40, command=lambda: self.paste_to_textbox(self.text_desc))
        btn_paste_desc.pack(side="right", anchor="n", padx=(5, 0))

        # --- 4. КАТЕГОРИИ ---
        ctk.CTkLabel(self.main_scroll, text="Категория:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(5, 5))
        self.cat_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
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
        ctk.CTkLabel(self.main_scroll, text="Пол:", font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(10, 0))
        self.gender_var = ctk.StringVar(value="female")
        gender_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        gender_frame.pack(anchor="w", padx=20, pady=(0, 10))
        
        ctk.CTkRadioButton(gender_frame, text="Женский", variable=self.gender_var, value="female").pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(gender_frame, text="Мужской", variable=self.gender_var, value="male").pack(side="left", padx=(0, 15))
        ctk.CTkRadioButton(gender_frame, text="Унисекс", variable=self.gender_var, value="unisex").pack(side="left")

        # --- 6. КНОПКА СОХРАНЕНИЯ ---
        self.btn_save = ctk.CTkButton(self.main_scroll, text="💾 ДОБАВИТЬ И ПЕРЕЙТИ К СЛЕДУЮЩЕЙ", font=("Arial", 16, "bold"), height=50, 
                                      fg_color="#2e7d32", hover_color="#1b5e20", command=self.save_item)
        self.btn_save.pack(pady=20, padx=20, fill="x")

        # --- ИЗМЕНЕНИЕ: УСКОРЯЕМ ПРОКРУТКУ КОЛЕСИКОМ ---
        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        # event.delta в Windows обычно равен 120 или -120. 
        # Делим на 4 и умножаем на -1, чтобы получить прокрутку в 30 пикселей за щелчок.
        scroll_speed = int(-1 * (event.delta / 4)) 
        self.main_scroll._parent_canvas.yview_scroll(scroll_speed, "units")

    def load_folder(self):
        folder_path = filedialog.askdirectory(title="Выбери папку с картинками нарядов")
        if not folder_path: return

        valid_exts = ('.jpg', '.jpeg', '.png', '.webp')
        files = [f for f in os.listdir(folder_path) if f.lower().endswith(valid_exts)]
        
        if not files:
            messagebox.showwarning("Пусто", "В выбранной папке нет картинок!")
            return

        self.image_paths = [os.path.join(folder_path, f) for f in files]
        self.current_index = 0
        self.update_view()

    def update_view(self):
        if not self.image_paths:
            self.lbl_counter.configure(text="Картинки не выбраны", text_color="gray")
            self.lbl_image_preview.configure(image=None, text="Нет картинки")
            return

        if self.current_index >= len(self.image_paths):
            messagebox.showinfo("Готово", "Все картинки из папки обработаны!")
            self.image_paths = []
            self.lbl_counter.configure(text="Все наряды добавлены", text_color="green")
            self.lbl_image_preview.configure(image=None, text="")
            return

        self.lbl_counter.configure(text=f"Картинка {self.current_index + 1} из {len(self.image_paths)}", text_color="white")
        
        img_path = self.image_paths[self.current_index]
        try:
            pil_img = Image.open(img_path)
            pil_img.thumbnail((400, 250))
            self.ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
            self.lbl_image_preview.configure(image=self.ctk_img, text="")
        except Exception as e:
            self.lbl_image_preview.configure(text=f"Ошибка загрузки: {e}")

        self.entry_name.delete(0, "end")
        self.text_desc.delete("1.0", "end")
        self.entry_name.focus()

    def paste_to_entry(self, entry_widget):
        try:
            entry_widget.insert("end", self.clipboard_get())
        except Exception: pass

    def paste_to_textbox(self, textbox_widget):
        try:
            textbox_widget.insert("end", self.clipboard_get())
        except Exception: pass

    def select_category(self, cat_id):
        for cid, btn in self.cat_buttons.items():
            btn.configure(fg_color="transparent", text_color=("black", "white"))
        self.cat_buttons[cat_id].configure(fg_color=("#3B8ED0", "#1F6AA5"), text_color="white")
        self.selected_category = cat_id

    def save_item(self):
        if not self.image_paths:
            messagebox.showerror("Ошибка", "Сначала выбери папку с картинками!")
            return
        if not self.entry_name.get().strip() or not self.text_desc.get("1.0", "end-1c").strip():
            messagebox.showerror("Ошибка", "Заполни название и описание!")
            return

        try:
            current_path = self.image_paths[self.current_index]
            new_id = ''.join(random.choices(string.hexdigits.lower(), k=14))
            
            ext = os.path.splitext(current_path)[1].lower()
            if ext == '.jpeg': ext = '.jpg'
            item_filename = f"{new_id}{ext}"
            
            dest_item = os.path.join("items", item_filename)
            dest_thumb = os.path.join("thumbs", item_filename)

            img = Image.open(current_path)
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

            self.current_index += 1
            self.update_view()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}")

if __name__ == "__main__":
    app = WardrobeApp()
    app.mainloop()
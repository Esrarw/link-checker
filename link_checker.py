import threading
import customtkinter as ctk
import requests
from tkinter import Menu

# ضبط مظهر الواجهة
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class LinkCheckerApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("برنامج فحص الروابط (Link Checker)")
        self.geometry("600x480")

        # --- عناصر الواجهة ---
        self.title_label = ctk.CTkLabel(
            self,
            text="🔗 أداة التحقق من صحة الروابط",
            font=("Helvetica", 18, "bold"),
        )
        self.title_label.pack(pady=20)

        # حقل إدخال الرابط
        self.url_entry = ctk.CTkEntry(
            self,
            placeholder_text="أدخل الرابط هنا (مثال: https://google.com)",
            width=480,
            height=40,
            font=("Helvetica", 13),
        )
        self.url_entry.pack(pady=10)

        # إنشاء قائمة كليك يمين (Right-Click Context Menu)
        self.context_menu = Menu(self, tearoff=0)
        self.context_menu.add_command(
            label="لصق (Paste)", command=self.paste_from_menu
        )
        self.context_menu.add_command(
            label="نسخ (Copy)", command=self.copy_from_menu
        )
        self.context_menu.add_command(
            label="مسح الكل (Clear)", command=self.clear_entry
        )

        # ربط كليك يمين بالقائمة
        self.url_entry.bind("<Button-3>", self.show_context_menu)

        # ربط أحداث الكيبورد بمجال أوسع (Global Bindings)
        self.bind_all("<Control-v>", self.paste_to_entry)
        self.bind_all("<Control-V>", self.paste_to_entry)

        # زر الفحص
        self.check_btn = ctk.CTkButton(
            self,
            text="فحص الرابط",
            font=("Helvetica", 14, "bold"),
            height=40,
            command=self.start_check,
        )
        self.check_btn.pack(pady=10)

        # نص حالة العملية
        self.status_label = ctk.CTkLabel(
            self,
            text="أدخل رابطاً واضغط على فحص (يمكنك استخدام كليك يمين للصق)",
            font=("Helvetica", 12),
            text_color="gray",
        )
        self.status_label.pack(pady=5)

        # صندوق إظهار النتيجة التفصيلية
        self.result_box = ctk.CTkTextbox(
            self, width=480, height=180, font=("Helvetica", 13)
        )
        self.result_box.pack(pady=15)

    def show_context_menu(self, event):
        """إظهار قائمة كليك يمين في مكان المؤشر"""
        self.context_menu.tk_popup(event.x_root, event.y_root)

    def paste_from_menu(self):
        """الصق عن طريق قائمة كليك يمين"""
        try:
            text = self.clipboard_get()
            self.url_entry.insert("insert", text)
        except Exception:
            pass

    def copy_from_menu(self):
        """نسخ النص المحدد عن طريق قائمة كليك يمين"""
        try:
            if self.url_entry.selection_present():
                text = self.url_entry.selection_get()
                self.clipboard_clear()
                self.clipboard_append(text)
        except Exception:
            pass

    def clear_entry(self):
        """تفريغ مربع الإدخال"""
        self.url_entry.delete(0, "end")

    def paste_to_entry(self, event):
        """دالة اختصار Ctrl+V العالمية"""
        # نتحقق أن التركيز حالياً على مربع الإدخال
        if self.focus_get() == self.url_entry._entry:
            try:
                clipboard_text = self.clipboard_get()
                if self.url_entry.selection_present():
                    self.url_entry.delete("sel.first", "sel.last")
                self.url_entry.insert("insert", clipboard_text)
            except Exception:
                pass
            return "break"

    def start_check(self):
        url = self.url_entry.get().strip()

        if not url:
            self.status_label.configure(
                text="الرجاء إدخال رابط أولاً!", text_color="orange"
            )
            return

        if not url.startswith(("http://", "https://")):
            url = "https://" + url
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, url)

        self.status_label.configure(
            text="جاري فحص الرابط...", text_color="yellow"
        )
        self.check_btn.configure(state="disabled")
        self.result_box.delete("1.0", "end")

        threading.Thread(
            target=self.check_link, args=(url,), daemon=True
        ).start()

    def check_link(self, url):
        # --- التعديل هنا لاختصار الرابط في العرض ---
        display_url = url
        max_length = 40  # أقصى طول للرابط المراد عرضه
        if len(url) > max_length:
            display_url = url[:max_length] + "..."
        # ----------------------------------------

        try:
            # نستخدم الرابط الأصلي الكامل للطلب
            response = requests.head(url, allow_redirects=True, timeout=5)
            status = response.status_code

            self.result_box.delete("1.0", "end")

            if 200 <= status < 300:
                self.status_label.configure(
                    text="الرابط يعمل بنجاح! ✅", text_color="lime"
                )
                self.result_box.insert(
                    "1.0",
                    f"الرابط: {display_url}\nحالة الاستجابة: {status} OK\nالنتيجة: الرابط شغال وسليم 100%.",
                )
            elif 300 <= status < 400:
                self.status_label.configure(
                    text="تم إعادة توجيه الرابط 🔄", text_color="cyan"
                )
                self.result_box.insert(
                    "1.0",
                    f"الرابط: {display_url}\nحالة الاستجابة: {status} Redirect\nالنتيجة: الرابط يعمل ولكنه يحيل لعنوان آخر.",
                )
            else:
                self.status_label.configure(
                    text="الرابط مكسور أو غير متاح ❌", text_color="red"
                )
                # استخدام display_url في العرض
                self.result_box.insert(
                    "1.0",
                    f"الرابط: {display_url}\nرمز الخطأ: {status}\nالنتيجة: (Broken Link).الرابط لا يعمل",
                )

        except requests.exceptions.RequestException as e:
            self.status_label.configure(
                text="فشل الاتصال بالرابط ❌", text_color="red"
            )
            self.result_box.insert(
                "1.0",
                f"الرابط: {display_url}\nتفاصيل الخطأ: لم يتم التمكن من الوصول للنطاق أو انقطعت الاستجابة.\n({e})",
            )

        finally:
            self.check_btn.configure(state="normal")


if __name__ == "__main__":
    app = LinkCheckerApp()
    app.mainloop()
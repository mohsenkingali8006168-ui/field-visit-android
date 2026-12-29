import sqlite3
from datetime import datetime

from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView

CATEGORIES = ["صنعت", "معدن", "دام و طیور", "کشتارگاه"]

class FieldVisitApp(App):
    def build(self):
        self.db = sqlite3.connect("visits.db")
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS visits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                data TEXT,
                created_at TEXT
            )
        """)
        self.db.commit()

        self.root_box = BoxLayout(orientation="vertical", padding=15, spacing=10)
        self.show_home()
        return self.root_box

    def clear(self):
        self.root_box.clear_widgets()

    def show_home(self):
        self.clear()
        self.root_box.add_widget(Label(
            text="سامانه ثبت بازدید میدانی",
            font_size=24,
            size_hint_y=None,
            height=60
        ))

        for category in CATEGORIES:
            btn = Button(text=category, size_hint_y=None, height=55)
            btn.bind(on_release=lambda b, c=category: self.show_form(c))
            self.root_box.add_widget(btn)

        btn = Button(text="مشاهده سوابق", size_hint_y=None, height=55)
        btn.bind(on_release=lambda b: self.show_records())
        self.root_box.add_widget(btn)

    def show_form(self, category):
        self.clear()
        self.root_box.add_widget(Label(
            text="فرم بازدید: " + category,
            font_size=22,
            size_hint_y=None,
            height=55
        ))

        scroll = ScrollView()
        self.fields_box = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=8,
            padding=5
        )
        self.fields_box.bind(minimum_height=self.fields_box.setter("height"))

        self.inputs = {}
        fields = [
            "نام واحد",
            "نام مسئول",
            "استان",
            "شهرستان",
            "نشانی",
            "شماره تماس",
            "توضیحات بازدید"
        ]

        for field in fields:
            self.fields_box.add_widget(Label(
                text=field,
                size_hint_y=None,
                height=30
            ))
            inp = TextInput(
                multiline=(field == "توضیحات بازدید"),
                size_hint_y=None,
                height=90 if field == "توضیحات بازدید" else 45
            )
            self.inputs[field] = inp
            self.fields_box.add_widget(inp)

        scroll.add_widget(self.fields_box)
        self.root_box.add_widget(scroll)

        save_btn = Button(text="ذخیره اطلاعات", size_hint_y=None, height=55)
        save_btn.bind(on_release=lambda b: self.save_visit(category))
        self.root_box.add_widget(save_btn)

        back_btn = Button(text="بازگشت", size_hint_y=None, height=45)
        back_btn.bind(on_release=lambda b: self.show_home())
        self.root_box.add_widget(back_btn)

    def save_visit(self, category):
        data = "\n".join(
            f"{name}: {inp.text}"
            for name, inp in self.inputs.items()
        )
        self.db.execute(
            "INSERT INTO visits (category, data, created_at) VALUES (?, ?, ?)",
            (category, data, datetime.now().isoformat())
        )
        self.db.commit()
        self.show_records()

    def show_records(self):
        self.clear()
        self.root_box.add_widget(Label(
            text="سوابق بازدید",
            font_size=22,
            size_hint_y=None,
            height=55
        ))

        rows = self.db.execute(
            "SELECT id, category, data, created_at FROM visits ORDER BY id DESC"
        ).fetchall()
scroll = ScrollView()
        content = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=10
        )
        content.bind(minimum_height=content.setter("height"))

        for row in rows:
            content.add_widget(Label(
                text=f"شماره: {row[0]} | گروه: {row[1]}\n{row[2]}\nتاریخ: {row[3]}",
                size_hint_y=None,
                height=150
            ))

        scroll.add_widget(content)
        self.root_box.add_widget(scroll)

        back_btn = Button(text="بازگشت", size_hint_y=None, height=50)
        back_btn.bind(on_release=lambda b: self.show_home())
        self.root_box.add_widget(back_btn)


if name == "__main__":
    FieldVisitApp().run()

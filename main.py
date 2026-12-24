
import os
import sqlite3

from kivy.app import App
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.core.window import Window

BLUE = "#246BCE"
DARK = "#17365D"
BG = "#F3F6FB"
WHITE = "#FFFFFF"

class SchoolManager(App):

    def build(self):
        self.title = "My School Manager"

        self.db_path = os.path.join(
            self.user_data_dir, "school.db"
        )

        self.setup_database()

        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        root.add_widget(Label(
            text="[b]MY SCHOOL MANAGER[/b]",
            markup=True,
            font_size=dp(25),
            color=get_color_from_hex(DARK),
            size_hint_y=None,
            height=dp(65)
        ))

        root.add_widget(Label(
            text="Your school, organized.",
            color=get_color_from_hex(DARK),
            size_hint_y=None,
            height=dp(35)
        ))

        grid = GridLayout(
            cols=2,
            spacing=dp(12),
            size_hint_y=None,
            height=dp(160)
        )

        for class_name in ["A", "B", "C", "D"]:
            btn = Button(
                text="CLASS " + class_name,
                background_normal="",
                background_color=get_color_from_hex(BLUE),
                font_size=dp(20)
            )
            btn.bind(
                on_press=lambda instance, c=class_name:
                self.show_students(c)
            )
            grid.add_widget(btn)

        root.add_widget(grid)

        add_btn = Button(
            text="ADD NEW STUDENT",
            background_normal="",
            background_color=get_color_from_hex("#16865C"),
            size_hint_y=None,
            height=dp(55)
        )
        add_btn.bind(on_press=self.add_student)
        root.add_widget(add_btn)

        root.add_widget(Label(
            text="Offline School Management",
            color=get_color_from_hex(DARK)
        ))

        Window.clearcolor = get_color_from_hex(BG)

        return root

    def setup_database(self):
        db = sqlite3.connect(self.db_path)
        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL
            )
        """)
        db.commit()
        db.close()

    def add_student(self, instance):
        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(15)
        )

        name = TextInput(
            hint_text="Student full name",
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )

        class_box = Spinner(
            text="Choose class",
            values=("A", "B", "C", "D"),
            size_hint_y=None,
            height=dp(48)
        )

        save = Button(
            text="SAVE STUDENT",
            size_hint_y=None,
            height=dp(50)
        )

        layout.add_widget(name)
        layout.add_widget(class_box)
        layout.add_widget(save)

        popup = Popup(
            title="Register Student",
            content=layout,
            size_hint=(0.9, 0.5)
        )

        def save_student(instance):
            student_name = name.text.strip()
            student_class = class_box.text

            if not student_name or student_class not in (
                "A", "B", "C", "D"
            ):
                name.hint_text = "Enter name and choose class"
                return

            db = sqlite3.connect(self.db_path)
            db.execute(
                "INSERT INTO students (name, class_name) VALUES (?, ?)",
                (student_name, student_class)
            )
            db.commit()
            db.close()

            popup.dismiss()
            self.show_message("Student saved successfully!")

        save.bind(on_press=save_student)
        popup.open()

    def show_students(self, class_name):
        db = sqlite3.connect(self.db_path)
        cursor = db.execute(
            "SELECT id, name FROM students WHERE class_name=?",
            (class_name,)
        )
        students = cursor.fetchall()
        db.close()

        content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(12)
        )

        if students:
            for student_id, student_name in students:
                content.add_widget(Label(
                    text=f"{student_id}. {student_name}",
                    color=get_color_from_hex(DARK),
                    size_hint_y=None,
                    height=dp(35)
                ))
        else:
            content.add_widget(Label(
                text="No students registered yet.",
                color=get_color_from_hex(DARK)
            ))

        close = Button(
            text="CLOSE",
            size_hint_y=None,
            height=dp(45)
        )
        content.add_widget(close)

        popup = Popup(
            title=f"Class {class_name} Students",
            content=content,
            size_hint=(0.9, 0.7)
        )

        close.bind(on_press=popup.dismiss)
        popup.open()

    def show_message(self, message):
        popup = Popup(
            title="My School Manager",
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )
        popup.open()


if __name__ == "__main__":
    SchoolManager().run()


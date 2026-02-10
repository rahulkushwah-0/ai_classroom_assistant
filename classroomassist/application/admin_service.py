from __future__ import annotations

from classroomassist.infrastructure.admin.class_manager import add_class, list_classes
from classroomassist.infrastructure.admin.subject_manager import add_subject, list_subjects
from classroomassist.infrastructure.admin.chapter_manager import add_chapter


def run_admin_menu() -> None:
    """
    Simple text-based admin menu for managing classes, subjects, and chapters.
    """

    while True:
        print("\nADMIN MENU")
        print("1. Add Class")
        print("2. Add Subject")
        print("3. Add Chapter")
        print("4. View Structure")
        print("0. Exit")

        choice = input("Select: ").strip()

        if choice == "1":
            add_class(input("Class name: "))
        elif choice == "2":
            add_subject(input("Class: "), input("Subject: "))
        elif choice == "3":
            add_chapter(
                input("Class: "),
                input("Subject: "),
                input("Chapter name: "),
                input("Text content:\n"),
            )
        elif choice == "4":
            print("Classes:", list(list_classes()))
        elif choice == "0":
            break


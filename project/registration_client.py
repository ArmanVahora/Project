import sqlite3
import pickle
import datetime

from registration_database import RegistrationDatabase
from data_loader import DataLoader
from enrollment import Enrollment

DATABASE_NAME = 'registration.db'
STUDENTS_FILE = 'data/students.dat'
COURSES_FILE = 'data/courses.dat'


def main():
    # Create the RegistrationDatabase and DataLoader objects
    # Load courses and students data from files to the tables
    # Create a menu loop to allow the user various kinds of operation until exits.
    db = RegistrationDatabase(DATABASE_NAME)
    loader = DataLoader(db)
    try:
        load_students(loader, db)
        load_courses(loader, db)
        while True:
            display_menu()
            choice = read_int('Enter choice: ')
            try:
                if choice == 1:
                    enroll_student(db)
                elif choice == 2:
                    view_all_students(db)
                elif choice == 3:
                    view_all_courses(db)
                elif choice == 4:
                    view_all_enrollments(db)
                elif choice == 5:
                    view_students_in_course(db)
                elif choice == 6:
                    view_courses_for_student(db)
                elif choice == 7:
                    print('Goodbye!')
                    break
                else:
                    print('Invalid choice.')
            except sqlite3.Error as error:
                db.rollback()
                print('Database error:', error)
    finally:
        db.close()


def display_menu():
    # Print the numbered menu of available actions.
    print('\nCollege Registration System')
    print('1. Enroll a student')
    print('2. View all students')
    print('3. View all courses')
    print('4. View all enrollments')
    print('5. View students in a course')
    print('6. View courses for a student')
    print('7. Exit')


def read_int(prompt):
    # A utility function shared by all worker function for interger reading and validation.
    # Prompt the user for input and return it as an int, or None if invalid.
    try:
        return int(input(prompt))
    except ValueError:
        print('Please enter a valid integer.')
        return None


def load_students(loader, db):
    # Load STUDENTS_FILE through loader. Print how many records were added
    # and updated. Use try/except statement to catch various error and roll back transaction in error.
    try:
        added, updated = loader.load_students(STUDENTS_FILE)
        print('Students added:', added, 'Updated:', updated)
    except (OSError, pickle.UnpicklingError, EOFError, sqlite3.Error, TypeError, ValueError) as error:
        db.rollback()
        print('Error loading students:', error)


def load_courses(loader, db):
    # Similar to load_students(loader, db)
    try:
        added, updated = loader.load_courses(COURSES_FILE)
        print('Courses added:', added, 'Updated:', updated)
    except (OSError, pickle.UnpicklingError, EOFError, sqlite3.Error, TypeError, ValueError) as error:
        db.rollback()
        print('Error loading courses:', error)


def enroll_student(db):
    # Show the current students and courses.
    # Read a StudentID and CourseID from the user and verify both exist.
    # Add the enrollment and print status message of transaction.
    view_all_students(db)
    view_all_courses(db)
    student_id = read_int('Enter student ID: ')
    if student_id is None or not db.student_exists(student_id):
        print('Invalid student ID.')
        return
    course_id = read_int('Enter course ID: ')
    if course_id is None or not db.course_exists(course_id):
        print('Invalid course ID.')
        return
    try:
        enrollment = Enrollment(student_id, course_id, datetime.date.today().isoformat())
        db.add_enrollment(enrollment)
        print('Enrollment successful.')
    except sqlite3.IntegrityError:
        db.rollback()
        print('Student is already enrolled in this course.')
    except sqlite3.Error as error:
        db.rollback()
        print('Database error:', error)


def view_all_students(db):
    # Print every student in the database.
    print("\n--- Students ---")
    for student in db.get_all_students():
        print(student.student_id, student.name, student.major)


def view_all_courses(db):
    # Print every course in the database.
    print("\n--- Courses ---")
    for course in db.get_all_courses():
        print(course.course_id, course.title, course.department, course.credits)


def view_all_enrollments(db):
    # Print every enrollment as "Student: ...   Course: ...".
    records = db.get_all_enrollments()
    if not records:
        print('No enrollments found.')
    for name, title in records:
        print('Student:', name, '  Course:', title)


def view_students_in_course(db):
    # Show the courses
    # Read a CourseID from the user
    # Print every student enrolled in that course.
    view_all_courses(db)
    course_id = read_int('Enter course ID: ')
    if course_id is None:
        return
    title, students = db.get_students_in_course(course_id)
    if title is None:
        print('Invalid course ID.')
    else:
        print('Course:', title)
        if not students:
            print('No students enrolled.')
        for name in students:
            print(name)


def view_courses_for_student(db):
    # Show the students
    # Read a StudentID from the user
    # Print every course that the student is enrolled in.
    view_all_students(db)
    student_id = read_int('Enter student ID: ')
    if student_id is None:
        return
    name, courses = db.get_courses_for_student(student_id)
    if name is None:
        print('Invalid student ID.')
    else:
        print('Student:', name)
        if not courses:
            print('No courses enrolled.')
        for title in courses:
            print(title)


# Execute the main function.
if __name__ == '__main__':
    main()

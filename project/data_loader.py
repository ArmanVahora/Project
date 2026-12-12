import pickle

from student import Student
from course import Course


class DataLoader:
    """Reads student and course data from pickled .dat files and loads data into
    the database. Existing rows should be updated and new rows inserted.
    Each file load is committed as a single transaction.
    """

    def __init__(self, db):
        self.__db = db

    def load_students(self, file_path):
        # Unpickle the list of (StudentID, Name, Major) tuples from file_path.
        # Commit once when file is successfully loaded.
        # Return (inserted_count, updated_count).
        with open(file_path, 'rb') as file:
            records = pickle.load(file)
        inserted = 0
        updated = 0
        for row in records:
            student = Student(*row)
            if self.__db.student_exists(student.student_id):
                self.__db.update_student(student)
                updated += 1
            else:
                self.__db.add_student(student)
                inserted += 1
        self.__db.commit()
        return inserted, updated

    def load_courses(self, file_path):
        # Unpickle the list of (CourseID, Title, Department, Credits) tuples
        # from file_path. Commit once after the entire file has been processed. 
        # Return(inserted_count, updated_count).
        with open(file_path, 'rb') as file:
            records = pickle.load(file)
        inserted = 0
        updated = 0
        for row in records:
            course = Course(*row)
            if self.__db.course_exists(course.course_id):
                self.__db.update_course(course)
                updated += 1
            else:
                self.__db.add_course(course)
                inserted += 1
        self.__db.commit()
        return inserted, updated

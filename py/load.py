import subprocess
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
CPP_PROGRAM = ROOT_DIR / "cpp" / "storage.exe"

def cpp_command (command, *args, input_data=None):
    result = subprocess.run (
        [str(CPP_PROGRAM), command, *args],
        capture_output=True,
        text=True,
        input=input_data,
        cwd=ROOT_DIR
    )
    return result


def load_students():
    result = cpp_command("load_students")

    if result.returncode != 0:
        print("Ошибка:", result.stderr)
        return []

    students = []

    for line in result.stdout.splitlines():
        try:
            student = line.split(",")

            if len(student) != 3:
                continue

            student[0] = int(student[0])
            student[2] = int(student[2])

            students.append(student)

        except ValueError:
            print("Пропущена некорректная запись:", line)

    return students


def find_student(student_id):
    result = cpp_command("find", str(student_id))

    if result.returncode != 0:
        print("Ошибка:", result.stderr)
        return None

    try:
        student = result.stdout.strip().split(",")

        if len(student) != 3:
            return None

        return [
            int(student[0]),
            student[1],
            int(student[2])
        ]

    except ValueError:
        return None


def load_grades():
    result = cpp_command("load_grades")

    if result.returncode != 0:
        print("Ошибка:", result.stderr)
        return []

    grades = []

    for line in result.stdout.splitlines():
        try:
            grade = line.split(",")

            if len(grade) != 2:
                continue

            grades.append([int(grade[0]), int(grade[1])])

        except ValueError:
            print("Пропущена некорректная оценка:", line)

    return grades


def save_students(students):
    data ="\n".join(",".join(map(str, student)) for student in students)

    result = cpp_command("save_students", input_data=data)

    if result.returncode != 0:
        print("Ошибка:", result.stderr)
        return False

    return True


def save_grades(grades):
    data = "\n".join(",".join(map(str, grade)) for grade in grades)

    result = cpp_command("save_grades", input_data=data)

    if result.returncode != 0:
        print("Ошибка: ", result.stderr)
        return False
    
    return True


def validate_student(student_id, fio, age, students):
    if not fio.strip():
        return False, "Введите ФИО"

    if not (15 <= age <= 100):
        return False, "Возраст должен быть от 15 до 100 лет"

    for student in students:
        if int(student[0]) == student_id:
            return False, "Студент с таким ID уже существует"

    return True, "Данные корректны"


def add_student(student_id, fio, age):
    students = load_students()

    valid, message = validate_student(
        student_id, fio, age, students
    )

    if not valid:
        return False, message

    students.append([student_id, fio, age])

    if save_students(students):
        return True, "Студент успешно добавлен"

    return False, "Не удалось сохранить студента"


def delete_student(student_id):
    students = load_students()

    for student in students:
        if int(student[0]) == student_id:
            students.remove(student)

            if save_students(students):
                return True, "Студент удалён"

            return False, "Ошибка сохранения"

    return False, "Студент не найден"


def show_students():
    return load_students()


def add_grade(student_id, grade):
    if not (0 <= grade <= 100):
        return False, "Оценка должна быть от 0 до 100"

    students = load_students()

    if not any(int(student[0]) == student_id for student in students):
        return False, "Студент не найден"

    grades = load_grades()
    grades.append([student_id, grade])

    if save_grades(grades):
        return True, "Оценка добавлена"

    return False, "Ошибка сохранения оценки"


def average_grade(student_id):
    grades = load_grades()

    student_grades = [
        int(grade[1])
        for grade in grades
        if int(grade[0]) == student_id
    ]

    if not student_grades:
        return None

    return sum(student_grades) / len(student_grades)


def student_rating():
    students = load_students()
    rating = []

    for student in students:
        avg = average_grade(int(student[0]))

        if avg is not None:
            rating.append([int(student[0]), student[1], avg])

    return sorted(rating, key=lambda x: x[2], reverse=True)


def best_students():
    return student_rating()[:5]


def group_statistics():
    students = load_students()
    rating = student_rating()

    if not students:
        return {
            "total": 0,
            "average": 0
        }

    group_average = (
        sum(item[2] for item in rating) / len(rating)
        if rating else 0
    )

    return {
        "total": len(students),
        "average": round(group_average, 2)
    }

def show_all_grades():
    grades = load_grades()

    if not grades:
        return []

    return grades


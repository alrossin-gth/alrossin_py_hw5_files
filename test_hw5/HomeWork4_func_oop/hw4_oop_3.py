class Student:
    def __init__(self, name, age):
        # Конструктор класса, инициализирует объект при создании
        # Устанавливаем публичный атрибут name
        self.name = name
        # Устанавливаем защищенный атрибут _age 
        self._age = age   
    def get_info(self):
        # Метод возвращает форматированную строку с информацией о студенте
        return f"Студент {self.name}, возраст {self._age}"
    
    def __str__(self):
        # Магический метод для неформального строкового представления
        # Используется функциями str() и print()
        return f"Student(name='{self.name}', age={self._age})"

    def __repr__(self):
        # Магический метод для формального строкового представления
        # Используется функцией repr()  
        return f"Student('{self.name}', {self._age})"
    
class GraduateStudent(Student):
    def __init__(self, name, age, research_topic):
        # Вызываем конструктор родительского класса для инициализации name и age
        super().__init__(name, age)
        # Добавляем защищенный атрибут для темы исследования
        self._research_topic = research_topic
        # Добавляем приватный атрибут для количества публикаций 
        self.__publications = 0

    def add_publication(self):
        # Метод увеличивает количество публикаций на 1
        self.__publications += 1

    def get_publications_count(self):
        # Метод для получения количества публикаций (так как атрибут приватный)
        return self.__publications

    def get_info(self):
        # Переопределяем метод родительского класса
        base_info = super().get_info()  # Получаем базовую информацию от родителя
        # Добавляем информацию о теме исследования
        return f"{base_info}, тема: {self._research_topic}"
    
    def __str__(self):
        # Переопределяем для GraduateStudent
        return f"GraduateStudent(name='{self.name}', age={self._age}, research='{self._research_topic}')"

    def __repr__(self):
        # Переопределяем для GraduateStudent
        return f"GraduateStudent('{self.name}', {self._age}, '{self._research_topic}')"
    
class StudentManager:
    def __init__(self):
        # Конструктор инициализирует пустой список для хранения студентов
        self._students = []

    def add_student(self, student):
        # Метод добавляет студента в коллекцию
        # Принимает любой объект, у которого есть метод get_info() (полиморфизм)
        self._students.append(student)

    def __len__(self):
        # Магический метод, возвращает количество студентов
        # Вызывается функцией len()
        return len(self._students)

    def __getitem__(self, index):
        # Магический метод для доступа по индексу
        # Позволяет использовать manager[index] как с обычным списком
        return self._students[index]

    def print_all_info(self):
        # Полиморфный метод - работает с любыми типами студентов
        # Вызывает get_info() для каждого объекта, независимо от его конкретного типа
        print("=== Информация о всех студентах ===")
        for student in self._students:
            print(student.get_info())
def main():
    """
    Запуск примеров использования классов
    """
    # Пример использования
    manager = StudentManager()

    student1 = Student("Анна", 20)
    student2 = GraduateStudent("Петр", 25, "AI")

    manager.add_student(student1)
    manager.add_student(student2)

    # Тестируем магические методы
    print('Тестируем магические методы')
    print(f' len Количество студентов: {len(manager)}')  
    print(f' manager[0] - Первый студент: {manager[0]}')           
    print(f' manager[1] - Второй студент: {manager[1]}')            

    # Полиморфный метод, который выводит информацию о всех студентах
    print(f' Полиморфный метод, который выводит информацию о всех студентах:')  
    manager.print_all_info()

    # Демонстрация __str__ и __repr__
    print("\n--- Демонстрация __str__ ---")
    print(student1)  # Вызовет __str__
    print(student2)  # Вызовет __str__

    print("\n--- Демонстрация __repr__ ---")
    print(repr(student1))  # Вызовет __repr__
    print(repr(student2))  # Вызовет __repr__

    # Демонстрация итерации по менеджеру
    print("\n--- Итерация по менеджеру ---")
    for i, student in enumerate(manager):
        print(f"Студент {i}: {student}")
    
if __name__ == "__main__":
    main()
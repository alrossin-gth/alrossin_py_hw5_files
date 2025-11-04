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
    
def main():
    """
    Запуск примеров использования классов
    """
    # Пример использования Student
    print(f'Пример использования класса Student:')
    student1 = Student("Анна", 20)
    print(f'Вызов метода get_info: {student1.get_info()}')
    print('-' * 60)
    # Пример использования GraduateStudent
    print(f'Пример использования класса GraduateStudent:')
    grad_student = GraduateStudent("Петр", 25, "Искусственный интеллект")
    print(f'Вызов метода get_info: {grad_student.get_info()}')

    print(f'Добавляем 2 публикации')
    # Добавляем публикации
    grad_student.add_publication()
    grad_student.add_publication()

    # Проверяем количество публикаций  
    print(f"Количество публикаций: {grad_student.get_publications_count()}")  

    print(f'Доступ к атрибутам GraduateStudent: Имя: {grad_student.name} Возраст: {grad_student._age}')
    print('-' * 60)
    
if __name__ == "__main__":
    main()
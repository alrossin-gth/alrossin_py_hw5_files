import random 
import string 
def create_text(i_len_text:int):
    """
    Создание текста
    """
    text = ''.join([random.choice(string.ascii_letters + string.digits) for i in range(i_len_text)]) 
    return text

def split_text_random_spaces(text, n_words):
    """ 
    Разбиение тесктс на слова произвольными пробелами
    """
    words = []
    len_txt = len(text)
    if n_words > len_txt or n_words < 1:
        words.append(text)
        return words
    # Генерация случайны индексов пробелов
    split_index = sorted(random.sample(range(1,len_txt), n_words - 1))

    # Разбиение текста
    start = 0
    for index in split_index:
        words.append(text[start:index])
        start = index
    words.append(text[start:])
    return words

def change_text(text,n_words:int,action):
    """
    Преобразование текста на переданное количество слов,
    применение действий над словами
    """
    # Разбиваем текст на N слов со случайными пробелами
    word_list = split_text_random_spaces(text, n_words)

    print(f'Список полученных слов: {word_list}')
    print(f'Количество слов {len(word_list)}')
    # 
    len_action = len(action)
    for ind_act, item_action in enumerate(action):
        match item_action:
            case 'upper':
                # Применяем upper к каждому len_actions-ому элементу, начиная с ind_act
                word_list[ind_act::len_action]  = map(str.upper, word_list[ind_act::len_action])
            case 'reverse':
                # Применяем reverse к каждому len_actions-ому элементу, начиная с ind_act
                word_list[ind_act::len_action] = map(lambda word : word[::-1], word_list[ind_act::len_action])
            case 'double':
                # Применяем double к каждому len_actions-ому элементу, начиная с ind_act
                word_list[ind_act::len_action] = map(lambda word : word + word, word_list[ind_act::len_action])
            case 'del_digit':
                # Применяем del_digit к каждому len_actions-ому элементу, начиная с ind_act
                # Создаем таблицу переводов для удаления цифр
                digit_trans_table = str.maketrans('', '', '0123456789')
                # Удаляем все цифры через translate()
                word_list[ind_act::len_action] = map(
                    lambda word: word.translate(digit_trans_table),
                    word_list[ind_act::len_action]
                )
            case 'del_even':
                # Оставляем только символы с четными индексами
                word_list[ind_act::len_action] = map(
                    lambda word: ''.join(char for i, char in enumerate(word) if i % 2 == 0),
                    word_list[ind_act::len_action]
                )
            case 'replace':
                # Заменяем цифры словом 'Python'
                word_list[ind_act::len_action] = map(
                    lambda word: ''.join('Python' if char.isdigit() else char for char in word),
                    word_list[ind_act::len_action]
                ) 
    return word_list                 

def main():
    """
    Запуск обработки
    """
    b_error_flag = False
    # Ввод всегда строка
    try:
        s_text, s_n_words = input("Введите длину текста и количество слов через пробел: ").split()
    except:
        print('Ошибка ввода данных')
        return
    # Приведение типов и проверки
    if s_text.isdigit() == False:
        print("Ошибка! Введенная длина: '",s_text,"' не в целое число!")
        b_error_flag = True
    if s_n_words.isdigit() == False:
        print("Ошибка! Введенное количество слов: '",s_n_words,"' не в целое число!")
        b_error_flag = True    

    if b_error_flag == True:
        print('Ошибка! Программа завершена')
        return

    i_len_text = int(s_text)
    i_n_words  = int(s_n_words)
    if i_n_words > i_len_text:
        print(f"Ошибка! Количество слов {i_n_words} больше длины текста {i_len_text} ")
        return 
    #  Создание текста
    text = create_text(i_len_text)
    print(f"Текст до преобразования: {text}")
    actions = ('upper', 'reverse', 'double', 'del_digits', 'del_even', 'replace')
    # Преобразование текста
    change_list = change_text(text, i_n_words, actions)
    print(f'Преобразованный текст: {change_list}')
if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Анализатор структуры файловой системы
Поддерживает экспорт в CSV, JSON, XLSX, DOCX, PDF форматы
"""

import os
import sys
import argparse
from datetime import datetime
import zipfile
import csv
import json
import io

# Проверка наличия дополнительных библиотек для расширенных форматов
try:
    from openpyxl import Workbook  # Библиотека для работы с Excel
    HAS_XLSX = True
except ImportError:
    HAS_XLSX = False

try:
    from docx import Document  # Библиотека для работы с Word
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    # Библиотеки для работы с PDF
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
    from reportlab.lib import colors
    HAS_PDF = True
except ImportError:
    HAS_PDF = False


def analyze_directory(path):
    """
    Рекурсивно анализирует директорию и возвращает список элементов
    
    Args:
        path (str): Путь к анализируемой директории
        
    Returns:
        list: Список кортежей с информацией о файлах и папках
    """
    results = []  # Список для хранения результатов анализа
    
    try:
        # Используем os.scandir() для эффективного чтения содержимого директории
        for entry in os.scandir(path):
            # Пропускаем символические ссылки (требование задания)
            if entry.is_symlink():
                continue
                
            if entry.is_dir():
                # Обрабатываем директорию - добавляем запись с пометкой "ПАПКА"
                results.append((
                    path,  # Путь к родительской директории
                    entry.name,  # Имя текущей директории
                    "ПАПКА",  # Метка для папок
                    # Преобразуем timestamp в читаемую дату
                    datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                ))
                # Рекурсивно анализируем вложенную директорию
                results.extend(analyze_directory(entry.path))
                
            elif entry.is_file():
                # Проверяем, является ли файл ZIP-архивом
                if entry.name.lower().endswith('.zip'):
                    # Обрабатываем ZIP-архив как папку
                    results.append((
                        path,  # Путь к директории, содержащей архив
                        entry.name,  # Имя ZIP-файла
                        "ПАПКА",  # Метка для архивов
                        datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                    ))
                    # Анализируем содержимое архива
                    results.extend(analyze_zip(entry.path))
                else:
                    # Обычный файл - добавляем запись с реальным размером
                    results.append((
                        path,  # Путь к директории, содержащей файл
                        entry.name,  # Имя файла
                        entry.stat().st_size,  # Размер файла в байтах
                        datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                    ))
                    
    except PermissionError:
        # Обрабатываем ошибки доступа (нет прав на чтение)
        print(f"Ошибка доступа: {path}", file=sys.stderr)
    except Exception as e:
        # Обрабатываем все остальные ошибки
        print(f"Ошибка при обработке {path}: {e}", file=sys.stderr)
        
    return results


def analyze_zip(zip_path):
    """
    Анализирует содержимое ZIP-архива, включая вложенные ZIP-архивы
    
    Args:
        zip_path (str): Путь к ZIP-архиву
        
    Returns:
        list: Список кортежей с информацией о содержимом архива
    """
    results = []
    
    try:
        # Открываем ZIP-архив для чтения
        with zipfile.ZipFile(zip_path, 'r') as zf:
            # Проходим по всем элементам в архиве
            for zip_info in zf.infolist():
                # Преобразуем дату из формата ZIP (кортеж) в читаемый формат
                mod_time = datetime(*zip_info.date_time).strftime("%Y-%m-%d %H:%M:%S")
                
                if zip_info.is_dir():
                    # Если элемент - директория в архиве
                    dir_name = zip_info.filename.rstrip('/')  # Убираем завершающий слеш
                    if dir_name:  # Пропускаем корневую директорию (пустое имя)
                        results.append((
                            zip_path,  # Путь указывает на сам архив
                            dir_name,  # Имя директории в архиве
                            "ПАПКА",  # Метка для папок
                            mod_time  # Дата изменения
                        ))
                else:
                    # Если элемент - файл в архиве
                    file_name = zip_info.filename
                    
                    # Проверяем, является ли файл вложенным ZIP-архивом
                    if file_name.lower().endswith('.zip'):
                        # Обрабатываем вложенный ZIP-архив как папку
                        results.append((
                            zip_path,  # Путь указывает на родительский архив
                            file_name,  # Имя вложенного архива
                            "ПАПКА",  # Метка для архивов
                            mod_time  # Дата изменения
                        ))
                        
                        try:
                            # Читаем данные вложенного архива
                            nested_zip_data = zf.read(file_name)
                            
                            # Создаем временный файл в памяти для вложенного архива
                            with zipfile.ZipFile(io.BytesIO(nested_zip_data)) as nested_zip:
                                # Рекурсивно анализируем вложенный архив
                                # Формируем виртуальный путь для отображения вложенности
                                virtual_path = f"{zip_path}/{file_name}"
                                for nested_info in nested_zip.infolist():
                                    nested_mod_time = datetime(*nested_info.date_time).strftime("%Y-%m-%d %H:%M:%S")
                                    
                                    if nested_info.is_dir():
                                        nested_dir_name = nested_info.filename.rstrip('/')
                                        if nested_dir_name:
                                            results.append((
                                                virtual_path,  # Виртуальный путь к вложенному архиву
                                                nested_dir_name,  # Имя директории во вложенном архиве
                                                "ПАПКА",  # Метка для папок
                                                nested_mod_time  # Дата изменения
                                            ))
                                    else:
                                        results.append((
                                            virtual_path,  # Виртуальный путь к вложенному архиву
                                            nested_info.filename,  # Имя файла во вложенном архиве
                                            nested_info.file_size,  # Размер файла во вложенном архиве
                                            nested_mod_time  # Дата изменения
                                        ))
                        except Exception as e:
                            # Обрабатываем ошибки чтения вложенного архива
                            print(f"Ошибка при чтении вложенного архива {file_name} в {zip_path}: {e}", file=sys.stderr)
                    else:
                        # Обычный файл (не архив)
                        results.append((
                            zip_path,  # Путь указывает на сам архив
                            file_name,  # Имя файла в архиве
                            zip_info.file_size,  # Размер файла в архиве
                            mod_time  # Дата изменения
                        ))
                    
    except Exception as e:
        # Обрабатываем ошибки чтения архива (битые архивы и т.д.)
        print(f"Ошибка при чтении архива {zip_path}: {e}", file=sys.stderr)
        
    return results


def write_csv_report(data, report_path):
    """
    Записывает отчет в формате CSV с правильной кодировкой для русских символов
    
    Args:
        data (list): Данные для записи
        report_path (str): Путь к файлу отчета
    """
    # Используем utf-8-sig вместо utf-8 для корректного отображения кириллицы в Excel
    with open(report_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.writer(csvfile)
        # Записываем заголовок с русскими символами
        writer.writerow(["Путь", "Имя", "Размер", "Дата изменения"])
        # Записываем данные
        for item in data:
            writer.writerow(item)


def write_json_report(data, report_path):
    """
    Записывает отчет в формате JSON
    
    Args:
        data (list): Данные для записи
        report_path (str): Путь к файлу отчета
    """
    # Преобразуем данные в список словарей для JSON
    json_data = []
    for item in data:
        json_data.append({
            "path": item[0],
            "name": item[1],
            "size": item[2],
            "modification_date": item[3]
        })
    
    with open(report_path, 'w', encoding='utf-8') as jsonfile:
        # Записываем JSON с форматированием
        json.dump(json_data, jsonfile, ensure_ascii=False, indent=2)


def write_xlsx_report(data, report_path):
    """
    Записывает отчет в формате XLSX (Excel)
    
    Args:
        data (list): Данные для записи
        report_path (str): Путь к файлу отчета
        
    Raises:
        ImportError: Если библиотека openpyxl не установлена
    """
    if not HAS_XLSX:
        raise ImportError("Библиотека openpyxl не установлена")
    
    # Создаем новую книгу Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "File System Report"
    
    # Добавляем заголовки
    ws.append(['Путь', 'Имя', 'Размер', 'Дата изменения'])
    
    # Добавляем данные
    for item in data:
        ws.append([item[0], item[1], item[2], item[3]])
    
    # Сохраняем книгу
    wb.save(report_path)


def write_docx_report(data, report_path):
    """
    Записывает отчет в формате DOCX (Word)
    
    Args:
        data (list): Данные для записи
        report_path (str): Путь к файлу отчета
        
    Raises:
        ImportError: Если библиотека python-docx не установлена
    """
    if not HAS_DOCX:
        raise ImportError("Библиотека python-docx не установлена")
    
    # Создаем новый документ Word
    doc = Document()
    doc.add_heading('File System Report', 0)
    
    # Создаем таблицу
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    
    # Добавляем заголовки таблицы
    header_cells = table.rows[0].cells
    header_cells[0].text = 'Путь'
    header_cells[1].text = 'Имя'
    header_cells[2].text = 'Размер'
    header_cells[3].text = 'Дата изменения'
    
    # Добавляем данные в таблицу
    for item in data:
        row_cells = table.add_row().cells
        row_cells[0].text = str(item[0])
        row_cells[1].text = str(item[1])
        row_cells[2].text = str(item[2])
        row_cells[3].text = str(item[3])
    
    # Сохраняем документ
    doc.save(report_path)


def write_pdf_report(data, report_path):
    """
    Записывает отчет в формате PDF с улучшенным переносом текста для длинных путей
    
    Args:
        data (list): Данные для записи
        report_path (str): Путь к файлу отчета
        
    Raises:
        ImportError: Если библиотека reportlab не установлена
    """
    if not HAS_PDF:
        raise ImportError("Библиотека reportlab не установлена")
    
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import inch
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
    from reportlab.platypus import Paragraph
    
    # Регистрируем шрифт с поддержкой кириллицы
    try:
        pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
        pdfmetrics.registerFont(TTFont('ArialBold', 'arialbd.ttf'))
        font_name = 'Arial'
        bold_font_name = 'ArialBold'
    except:
        try:
            pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))
            pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', 'DejaVuSans-Bold.ttf'))
            font_name = 'DejaVuSans'
            bold_font_name = 'DejaVuSans-Bold'
        except:
            font_name = 'Helvetica'
            bold_font_name = 'Helvetica-Bold'
    
    # Создаем PDF документ с альбомной ориентацией
    doc = SimpleDocTemplate(report_path, pagesize=landscape(A4))
    elements = []
    
    # Создаем кастомные стили с правильными шрифтами
    styles = getSampleStyleSheet()
    
    # Стиль для заголовка
    title_style = styles['Title']
    title_style.fontName = bold_font_name
    title_style.fontSize = 16
    title_style.spaceAfter = 12
    
    # Стиль для обычного текста
    normal_style = styles['Normal']
    normal_style.fontName = font_name
    normal_style.fontSize = 10
    
    # Создаем специальные стили для таблицы с лучшим переносом
    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName=bold_font_name,
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.white,
        spaceAfter=6
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName=font_name,
        fontSize=6,
        alignment=TA_LEFT,
        wordWrap='CJK',  # Включаем перенос для длинного текста
        leading=8,  # Межстрочный интервал
    )
    
    # Заголовок отчета
    title = Paragraph("Отчет о структуре файловой системы", title_style)
    elements.append(title)
    
    # Информация о количестве элементов
    info_text = Paragraph(f"Всего элементов: {len(data)}", normal_style)
    elements.append(info_text)
    elements.append(Paragraph("<br/>", normal_style))
    
    # Подготавливаем данные для таблицы с использованием Paragraph для лучшего переноса
    table_data = []
    
    # Заголовки таблицы
    header_row = [
        Paragraph("Путь", table_header_style),
        Paragraph("Имя", table_header_style),
        Paragraph("Размер", table_header_style),
        Paragraph("Дата изменения", table_header_style)
    ]
    table_data.append(header_row)
    
    # Данные таблицы
    for item in data:
        # Обрабатываем данные для лучшего отображения
        path = str(item[0]) if item[0] else ""
        name = str(item[1]) if item[1] else ""
        size = str(item[2]) if item[2] else ""
        date = str(item[3]) if item[3] else ""
        
        # Создаем Paragraph для каждой ячейки для поддержки переноса
        path_para = Paragraph(path, table_cell_style)
        name_para = Paragraph(name, table_cell_style)
        size_para = Paragraph(size, table_cell_style)
        date_para = Paragraph(date, table_cell_style)
        
        table_data.append([path_para, name_para, size_para, date_para])
    
    # Создаем таблицу
    table = Table(table_data, repeatRows=1)
    
    # Настраиваем ширину столбцов с учетом большего пространства для пути
    available_width = landscape(A4)[0] - 2 * inch
    table._argW = [
        available_width * 0.50,  # Путь - увеличенная ширина
        available_width * 0.20,  # Имя
        available_width * 0.10,  # Размер
        available_width * 0.20   # Дата
    ]
    
    # Автоматическая высота строки на основе содержимого
    table.hAlign = 'LEFT'
    
    # Стиль таблицы с правильными шрифтами
    table_style = TableStyle([
        # Заголовок таблицы
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        
        # Данные таблицы
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F8F9FA')),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('ALIGN', (2, 1), (2, -1), 'RIGHT'),  # Размер выравниваем по правому краю
        ('ALIGN', (3, 1), (3, -1), 'CENTER'),  # Дата по центру
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        
        # Сетка таблицы
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        
        # Границы для лучшей читаемости
        ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor('#1A5F7A')),
    ])
    
    table.setStyle(table_style)
    elements.append(table)
    
    # Собираем документ
    doc.build(elements)

def get_report_writer(report_path):
    """
    Определяет формат отчета по расширению файла и возвращает соответствующую функцию
    
    Args:
        report_path (str): Путь к файлу отчета
        
    Returns:
        function: Функция для записи отчета в нужном формате
        
    Raises:
        ValueError: Если формат не поддерживается
    """
    # Извлекаем расширение файла
    _, ext = os.path.splitext(report_path)
    ext = ext.lower()
    
    # Словарь соответствия расширений и функций записи
    format_handlers = {
        '.csv': write_csv_report,
        '.json': write_json_report,
        '.xlsx': write_xlsx_report,
        '.docx': write_docx_report,
        '.pdf': write_pdf_report
    }
    
    if ext in format_handlers:
        return format_handlers[ext]
    else:
        raise ValueError(f"Неподдерживаемый формат отчета: {ext}")


def main():
    """
    Главная функция программы
    Обрабатывает аргументы командной строки и запускает анализ
    """
    # Создаем парсер аргументов командной строки
    parser = argparse.ArgumentParser(description='Анализ структуры файлов и папок')
    # Добавляем обязательный параметр --path
    parser.add_argument('--path', required=True, help='Путь к анализируемой папке')
    # Добавляем обязательный параметр --report
    parser.add_argument('--report', required=True, 
                       help='Путь к файлу отчета (csv, json, xlsx, docx, pdf)')
    
    # Парсим аргументы командной строки
    args = parser.parse_args()
    
    # Проверяем существование указанного пути
    if not os.path.exists(args.path):
        print(f"Ошибка: путь '{args.path}' не существует", file=sys.stderr)
        sys.exit(1)
        
    # Проверяем, что путь ведет к директории, а не файлу
    if not os.path.isdir(args.path):
        print(f"Ошибка: '{args.path}' не является директорией", file=sys.stderr)
        sys.exit(1)
    
    # Проверяем корректность расширения файла отчета
    valid_extensions = ['.csv', '.json', '.xlsx', '.docx', '.pdf']
    _, ext = os.path.splitext(args.report)
    if ext.lower() not in valid_extensions:
        print(f"Ошибка: неподдерживаемый формат отчета '{ext}'. "
              f"Поддерживаемые форматы: {', '.join(valid_extensions)}", 
              file=sys.stderr)
        sys.exit(1)
    
    # Анализируем директорию и получаем данные
    print("Анализ структуры файлов...")
    data = analyze_directory(args.path)
    print(f"Найдено {len(data)} элементов")
    
    # Определяем функцию для записи отчета на основе расширения файла
    try:
        report_writer = get_report_writer(args.report)
    except ValueError as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Записываем отчет
    try:
        print(f"Создание отчета в формате {ext}...")
        report_writer(data, args.report)
        print(f"Отчет успешно сохранен в файл: {args.report}")
    except ImportError as e:
        print(f"Ошибка: {e}. Установите необходимую библиотеку.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка при записи отчета: {e}", file=sys.stderr)
        sys.exit(1)


# Точка входа в программу
if __name__ == "__main__":
    main()
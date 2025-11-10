import csv
import argparse
import sys
from tabulate import tabulate


# Обработка добавления фалов --files произвольного количества и average-report
def parse_arguments():
    parser = argparse.ArgumentParser()

    parser.add_argument('--files', nargs='+', required=True)

    parser.add_argument('--report', required=True)

    return parser.parse_args()


# Чтение данных и запись в файл
def read_csv_files(files):
    all_data = []

    for f in files:
        try:
            with open(f, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    all_data.append(row)
        except FileNotFoundError:
            print(f"Ошибка: Файл {f} не найден")
            sys.exit(1)

    return all_data


# Вывод данных с временной перезаписью с добавлением ID
def tabulate_output(data):
    if not data:
        print("Нет данных для отображения")
        return

    data_with_ids = []
    for i, item in enumerate(data, 1):
        row = [i] + list(item.values())
        data_with_ids.append(row)

    headers = ["ID"] + list(data[0].keys())
    print(tabulate(data_with_ids, headers=headers, tablefmt="grid"))


# Удаление части данных для создания правильного отчёта
def refactor_data(data):
    new_data = []
    fields_to_keep = ['brand', 'rating']

    for row in data:
        new_row = {}
        for field in fields_to_keep:
            if field in row:
                new_row[field] = row[field]
        new_data.append(new_row)
    return new_data


# Считаем среднее значение рейтинга по бренду
def average_rating(mass):
    count = 0
    sum_r = 0
    for i in range(len(mass)):
        sum_r = sum_r + float(mass[i])
        count += 1
    return round(sum_r / count, 2)


# Преобразуем данные в соответствии с требованиями
def data_for_report(data):
    # Блок индивидуальных брендов
    brands = set()
    for row in data:
        brands.add(row['brand'])

    # Блок конечных данных
    new_data = []
    for brand in brands:
        mass = []
        for row in data:
            if row.get('brand') == brand:
                mass.append(row['rating'])
        new_row = {"brand": brand, "rating": average_rating(mass)}
        new_data.append(new_row)

    return new_data


# Сортировка по рейтингу
def sorting(data):
    data.sort(key=lambda x: float(x.get("rating", 0)), reverse=True)
    return data


# Составление отчёта
def average_report(data):
    data = data_for_report(refactor_data(data))
    tabulate_output(sorting(data))


def main():
    args = parse_arguments()
    data = read_csv_files(args.files)
    if args.report == "average-rating":
        average_report(data)


if __name__ == "__main__":
    main()

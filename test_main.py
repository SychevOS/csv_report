import pytest
import csv
import os
import sys
from io import StringIO
from unittest.mock import patch, mock_open
from main import (
    parse_arguments,
    read_csv_files,
    tabulate_output,
    refactor_data,
    average_rating,
    data_for_report,
    sorting,
    average_report
)


# Тест парсинга
class TestParseArguments:
    def test_parse_valid_arguments(self):
        test_args = ['--files', 'products1.csv', 'products2.csv', '--report', 'average-rating']

        with (patch('sys.argv', ['main.py'] + test_args)):
            args = parse_arguments()

            assert args.files == ['products1.csv', 'products2.csv']

            assert args.report == 'average-rating'


# Тест чтения реальных файлов
class TestReadCSVFiles:
    def test_read_real_files(self):
        assert os.path.exists('products1.csv'), "Файл products1.csv не найден"
        assert os.path.exists('products2.csv'), "Файл products2.csv не найден"

        result = read_csv_files(['products1.csv', 'products2.csv'])
        assert len(result) == 10

        assert result[0]['name'] == 'iphone 15 pro'
        assert result[0]['brand'] == 'apple'
        assert result[0]['price'] == '999'
        assert result[0]['rating'] == '4.9'

        assert result[5]['name'] == 'poco x5 pro'
        assert result[5]['brand'] == 'xiaomi'
        assert result[5]['price'] == '299'
        assert result[5]['rating'] == '4.4'

    def test_read_nonexistent_file(self):
        with pytest.raises(SystemExit):
            read_csv_files(['nonexistent_file.csv'])


# Тесты для функции refactor_data
class TestRefactorData:
    def test_refactor_data_with_real_data(self):
        data = read_csv_files(['products1.csv'])
        result = refactor_data(data)

        # Проверяем что остались только brand и rating
        assert len(result) == 5
        for item in result:
            assert set(item.keys()) == {'brand', 'rating'}

        # Проверяем конкретные значения
        assert result[0] == {'brand': 'apple', 'rating': '4.9'}
        assert result[1] == {'brand': 'samsung', 'rating': '4.8'}
        assert result[2] == {'brand': 'xiaomi', 'rating': '4.6'}


# Тесты для функции average_rating
class TestAverageRating:
    def test_average_rating_calculation(self):
        apple_ratings = ['4.9', '4.7', '4.1', '4.5']
        samsung_ratings = ['4.8', '4.2', '4.6']
        xiaomi_ratings = ['4.6', '4.4', '4.1']

        apple_avg = average_rating(apple_ratings)
        samsung_avg = average_rating(samsung_ratings)
        xiaomi_avg = average_rating(xiaomi_ratings)

        # Проверяем правильность расчетов
        expected_apple = round((4.9 + 4.7 + 4.1 + 4.5) / 4, 2)
        expected_samsung = round((4.8 + 4.2 + 4.6) / 3, 2)
        expected_xiaomi = round((4.6 + 4.4 + 4.1) / 3, 2)

        assert apple_avg == expected_apple
        assert samsung_avg == expected_samsung
        assert xiaomi_avg == expected_xiaomi


# Тесты для функции data_for_report
class TestDataForReport:
    def test_data_for_report_with_real_data(self):
        data = read_csv_files(['products1.csv', 'products2.csv'])
        refactored_data = refactor_data(data)
        result = data_for_report(refactored_data)

        assert len(result) == 3

        brands = [item['brand'] for item in result]
        ratings = [item['rating'] for item in result]

        assert 'apple' in brands
        assert 'samsung' in brands
        assert 'xiaomi' in brands

        # Проверяем что все рейтинги являются числами (float)
        for item in result:
            assert isinstance(item['rating'], float)


# Тесты для функции сортировки
class TestSorting:
    def test_sorting_with_real_data(self):
        data = read_csv_files(['products1.csv', 'products2.csv'])
        refactored_data = refactor_data(data)
        report_data = data_for_report(refactored_data)

        sorted_data = sorting(report_data)

        # Проверяем что данные отсортированы по убыванию
        ratings = [item['rating'] for item in sorted_data]
        assert ratings == sorted(ratings, reverse=True)

        # Apple должен быть первым (самый высокий рейтинг)
        expected_apple_rating = round((4.9 + 4.7 + 4.1 + 4.5) / 4, 2)
        assert sorted_data[0]['brand'] == 'apple'
        assert sorted_data[0]['rating'] == expected_apple_rating


# Тесты для вывода таблицы
class TestTabulateOutput:
    def test_tabulate_output_with_real_report(self):
        data = read_csv_files(['products1.csv', 'products2.csv'])
        refactored_data = refactor_data(data)
        report_data = data_for_report(refactored_data)
        sorted_data = sorting(report_data)

        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            tabulate_output(sorted_data)
            output = mock_stdout.getvalue()

            # Проверяем что вывод содержит все бренды
            assert 'apple' in output
            assert 'samsung' in output
            assert 'xiaomi' in output

            # Проверяем что есть заголовки
            assert 'brand' in output.lower()
            assert 'rating' in output.lower()


# Тесты для функции average_report
class TestAverageReport:
    def test_average_report_integration(self):
        data = read_csv_files(['products1.csv', 'products2.csv'])

        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            average_report(data)
            output = mock_stdout.getvalue()

            # Проверяем что вывод содержит ожидаемые данные
            assert 'apple' in output
            assert 'samsung' in output
            assert 'xiaomi' in output
            assert 'brand' in output.lower()
            assert 'rating' in output.lower()
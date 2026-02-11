# convert_json_csv

Небольшой CLI-проект для конвертации JSON-файла в CSV.

## Возможности
- Принимает JSON-массив объектов.
- Автоматически собирает заголовки CSV из всех ключей в порядке первого появления.
- Поддерживает UTF-8.
- Вложенные структуры (`list`/`dict`) сериализуются в JSON-строку внутри ячейки CSV.

## Установка
```bash
pip install -e .
```

## Структура проекта по умолчанию
В репозитории уже добавлены папки:
- `data` — сюда клади исходный JSON (например, `data/input.json`),
- `result` — сюда будет записываться CSV (например, `result/output.csv`).

`config.json` по умолчанию уже настроен на эти пути, а пример входного файла уже лежит в `data/input.json`.


### Быстрый запуск (без доп. настроек)
Из корня проекта просто выполни:

```bash
python json_to_csv.py --config ./config.json
```

После запуска CSV появится в `result/output.csv`.

## Где указывать путь к файлам
Нужно передать **два пути**:
1. Путь к исходному JSON-файлу.
2. Путь, куда сохранить CSV-файл.

Можно указывать как относительные, так и абсолютные пути.

### Вариант 1: позиционные аргументы
```bash
json-to-csv ./data/input.json ./result/output.csv
```

### Вариант 2: именованные аргументы
```bash
json-to-csv --input ./data/input.json --output ./result/output.csv
```

### Пример с абсолютными путями
```bash
json-to-csv /home/user/data/input.json /home/user/export/output.csv
```

### Вариант 3: JSON-файл конфигурации
Создай файл `config.json` с путями:

```json
{
  "input": "data/input.json",
  "output": "result/output.csv"
}
```

И запусти:

```bash
json-to-csv --config ./config.json
```

CLI-аргументы имеют приоритет над конфигом. Например, можно взять вход из конфига,
а выход переопределить вручную:

```bash
json-to-csv --config ./config.json --output ./another/output.csv
```

> Если папки для выходного файла не существует, она будет создана автоматически.

или напрямую через Python:

```bash
python json_to_csv.py --config ./config.json
```

> Если видишь ошибку `Input file not found`, значит по пути из `config.json` нет JSON-файла.
> Либо положи файл в `data/input.json`, либо поменяй пути в `config.json`.

## Формат входных данных
Корневой элемент должен быть массивом объектов:

```json
[
  {"id": 1, "name": "Alice"},
  {"id": 2, "name": "Bob", "active": true}
]
```

## Тесты
```bash
pytest
```

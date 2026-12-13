# ОКТ · ДЗ 6. Статический анализ и CI

[![Static analysis](https://github.com/vyakovlevv/okt-hw6/actions/workflows/static-analysis.yml/badge.svg)](https://github.com/vyakovlevv/okt-hw6/actions/workflows/static-analysis.yml)

Python-клиент, тесты и учебный Java-сервер. [Аналитическая часть](ANALYSIS.md) содержит разбор дефектов и ссылки на исходные протоколы. Фактическая часть формируется в [GitHub Actions](https://github.com/vyakovlevv/okt-hw6/actions) и доступна в Summary и в артефакте `static-analysis`. В сдаваемом архиве копия артефакта находится в `reports/static-analysis.md`.

## Локальный запуск

Нужны Python 3.12, Java 21 в PATH и свободный порт 7000. Из корня проекта в активированном виртуальном окружении выполните команды по порядку.

```sh
python -m pip install -r requirements-dev.txt
black --check --diff src tests vulture_whitelist.py
flake8 src --extend-ignore=CCR001
flake8 src --max-cognitive-complexity=7 --select=CCR001
pyrefly check
vulture src vulture_whitelist.py
bandit -r src
pytest -q
python .github/audit_tests.py
```

Системная фикстура запускает `server/HomeTask04Java.jar` с зависимостями из той же папки. Если учебный сервер уже работает, переменная `SERVER_URL` позволяет задать его адрес и пропустить только запуск второго процесса. Для воспроизведения CI оставьте эту переменную незаданной.

Последняя команда отдельно проверяет замечания в тестах. При правке тестов сначала изучите новые строки вывода, затем обновите только подтверждённые исключения в `reports/reviewed-tests.txt` и их объяснение в отчёте.

# Инструкция диагностики и восстановления

## 1. Обнаружение проблемы

Открыть Grafana:
http://localhost:3000/d/beetles-monitoring

Проверить доступность приложения и БД,
частоту запросов, ошибки, время ответа,
загрузку CPU, RAM и диска.

Проверить активные предупреждения Prometheus:
http://localhost:9090/alerts

## 2. Диагностика

Проверить состояние контейнеров:

    cd /opt/beetles-staging
    sudo docker compose -f compose.staging.yml ps -a

Проверить журналы приложения и базы данных:

    sudo docker compose -f compose.staging.yml logs --tail=100 app
    sudo docker compose -f compose.staging.yml logs --tail=100 db

Проверить доступность приложения:

    curl -i http://localhost:8000/health

Проверить метрики:

    curl -fsS http://localhost:8000/metrics | grep -E '^(app_up|app_database_up) '

Проверить ресурсы сервера:

    free -h
    df -h
    sudo docker stats --no-stream

## 3. Восстановление

Если остановлена база данных:

    sudo docker compose -f compose.staging.yml start db

Если остановлено приложение:

    sudo docker compose -f compose.staging.yml start app

Если приложение работает некорректно,
после изучения журналов перезапустить его:

    sudo docker compose -f compose.staging.yml restart app

Если проблема возникла после выпуска новой версии,
выполнить откат через GitHub Actions,
указав SHA предыдущей рабочей версии.

Не удалять том PostgreSQL при восстановлении.

## 4. Проверка после восстановления

    sudo docker compose -f compose.staging.yml ps
    curl -fsS http://localhost:8000/health
    curl -fsS http://localhost:8000/version
    curl -fsS http://localhost:8000/metrics | grep '^app_database_up '

Убедиться, что:

- Контейнеры запущены.
- Приложение отвечает HTTP 200.
- Версия приложения соответствует ожидаемой.
- Метрика app_database_up равна 1.
- Правила Prometheus вернулись в состояние Inactive.
- Функциональный smoke-тест проходит успешно.

## 5. Анализ инцидента

Зафиксировать время возникновения проблемы,
симптомы, причину, журналы, метрики,
действия по восстановлению и итоговый результат.

Предложить изменение процесса, позволяющее
обнаружить аналогичную проблему раньше.

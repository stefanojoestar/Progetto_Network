@echo off
echo Fermo i container, ma mantengo il volume Postgres...
docker compose down

echo.
echo I dati restano nel volume Docker pgdata.
echo Per cancellare anche i dati usare:
echo docker compose down -v
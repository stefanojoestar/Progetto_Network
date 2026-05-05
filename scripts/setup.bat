@echo off
echo Avvio dello stack A2...
docker compose up -d --build

echo.
echo Container attivi:
docker compose ps

echo.
echo Health check:
curl http://localhost:8000/health

echo.
echo Inserimento item di test:
curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\"name\":\"alpha\"}"
curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\"name\":\"beta\"}"
curl -X POST http://localhost:8000/items -H "Content-Type: application/json" -d "{\"name\":\"gamma\"}"

echo.
echo Lettura item:
curl http://localhost:8000/items
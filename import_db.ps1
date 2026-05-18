Write-Host "Esperando a que SQL Server inicie completamente..."
Start-Sleep -Seconds 15

Write-Host "Creando base de datos AW-Transact..."
docker exec sqlserver_aw /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "SuperStrongPassword123!" -C -Q "CREATE DATABASE [AW-Transact];"

Write-Host "Importando script.sql (esto puede tardar varios minutos debido a que el archivo pesa ~543MB)..."
docker exec sqlserver_aw /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "SuperStrongPassword123!" -C -i "/docker-entrypoint-initdb.d/script.sql"

Write-Host "¡Proceso de importación finalizado!"

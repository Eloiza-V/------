param([string]$command)

$env:DOCKER_BUILDKIT = "0"
$env:COMPOSE_DOCKER_CLI_BUILD = "0"

switch ($command) {

    "--build" {
        Write-Host "Building all images..."
        docker compose build
        Write-Host "Done."
    }

    "--start" {
        Write-Host "Starting all containers..."
        docker compose up -d
        docker compose ps
    }

    "--stop" {
        Write-Host "Stopping all containers..."
        docker compose down
        Write-Host "Stopped. Data preserved."
    }

    "--code_rebuild" {
        Write-Host "Rebuilding images and restarting (data preserved)..."
        docker compose up -d --build
        docker compose ps
    }

    "--rebuild" {
        # Usage: .\manage.ps1 --rebuild frontend
        # Usage: .\manage.ps1 --rebuild identity-service
        $args2 = $args[0]
        if (-not $args2) {
            Write-Host "Specify a service name: .\manage.ps1 --rebuild <service>"
        } else {
            Write-Host "Rebuilding $args2..."
            docker compose up -d --build $args2
        }
    }

    "--frontend" {
        Write-Host "Rebuilding frontend..."
        docker compose up -d --build frontend
    }

    "--full_rebuild" {
        Write-Host "WARNING: All containers, volumes and local images will be deleted."
        $confirm = Read-Host "Continue? (y/N)"
        if ($confirm -eq "y" -or $confirm -eq "Y") {
            Write-Host "Tearing down everything..."
            docker compose down -v --rmi local --remove-orphans
            Write-Host "Rebuilding from scratch..."
            docker compose up -d --build
            docker compose ps
        } else {
            Write-Host "Aborted."
        }
    }

    default {
        Write-Host "Usage: .\manage.ps1 [COMMAND]"
        Write-Host ""
        Write-Host "  --build          Build all images (no start)"
        Write-Host "  --start          Start all containers"
        Write-Host "  --stop           Stop containers (data preserved)"
        Write-Host "  --code_rebuild   Rebuild images and restart (data preserved)"
        Write-Host "  --rebuild <svc>  Rebuild a single service (e.g. --rebuild frontend)"
        Write-Host "  --frontend       Shortcut: rebuild frontend only"
        Write-Host "  --full_rebuild   Nuke everything and rebuild from scratch"
    }
}

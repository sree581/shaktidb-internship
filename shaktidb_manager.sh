#!/bin/bash
SHAKTI_BIN="/usr/lib/postgresql/17.7.1.1/bin"
SHAKTI_DATA="/data/sdb"
SHAKTI_LOG="/tmp/shakti.log"
BACKUP_DIR="$HOME/shaktidb_backups"
PSQL="sudo -u postgres $SHAKTI_BIN/psql"
PG_CTL="sudo -u postgres $SHAKTI_BIN/pg_ctl"
PG_DUMP="sudo -u postgres $SHAKTI_BIN/pg_dump"
PG_DUMPALL="sudo -u postgres $SHAKTI_BIN/pg_dumpall"
DATE=$(date +"%Y-%m-%d_%H-%M-%S")
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m'
print_header() { echo ""; echo -e "${CYAN}${BOLD}== ShaktiDB Manager v1.0 ==${NC}"; echo ""; }
print_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
print_error() { echo -e "${RED}[ERROR]${NC} $1"; }
print_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
print_section() { echo ""; echo -e "${BOLD}--- $1 ---${NC}"; }
is_running() { $PG_CTL -D "$SHAKTI_DATA" status > /dev/null 2>&1; return $?; }
require_running() { if ! is_running; then print_error "ShaktiDB is not running."; exit 1; fi; }
start_db() { print_section "Starting ShaktiDB"; if is_running; then print_warning "Already running."; return; fi; $PG_CTL -D "$SHAKTI_DATA" -l "$SHAKTI_LOG" start; sleep 2; if is_running; then print_success "Started."; else print_error "Failed. Check $SHAKTI_LOG"; fi; }
stop_db() { print_section "Stopping ShaktiDB"; if ! is_running; then print_warning "Not running."; return; fi; $PG_CTL -D "$SHAKTI_DATA" stop; print_success "Stopped."; }
restart_db() { print_section "Restarting ShaktiDB"; stop_db; sleep 1; start_db; }
status_db() { print_section "ShaktiDB Status"; $PG_CTL -D "$SHAKTI_DATA" status; if is_running; then print_success "RUNNING."; else print_error "STOPPED."; fi; }
show_version() { print_section "Version"; require_running; $PSQL -c "SELECT version();" 2>/dev/null; }
list_databases() { print_section "Databases"; require_running; $PSQL -c "\l" 2>/dev/null; }
create_database() { print_section "Create Database"; require_running; read -rp "Database name: " dbname; [ -z "$dbname" ] && print_error "Name empty." && return; $PSQL -c "CREATE DATABASE $dbname;" 2>/dev/null; print_success "Created '$dbname'."; }
drop_database() { print_section "Drop Database"; require_running; list_databases; read -rp "Database to drop: " dbname; [ -z "$dbname" ] && print_error "Name empty." && return; read -rp "Sure? (yes/no): " confirm; if [ "$confirm" == "yes" ]; then $PSQL -c "DROP DATABASE $dbname;" 2>/dev/null; print_success "Dropped '$dbname'."; else print_info "Cancelled."; fi; }
list_users() { print_section "Users"; require_running; $PSQL -c "\du" 2>/dev/null; }
create_user() { print_section "Create User"; require_running; read -rp "Username: " username; read -rsp "Password: " password; echo ""; [ -z "$username" ] || [ -z "$password" ] && print_error "Empty fields." && return; $PSQL -c "CREATE USER $username WITH PASSWORD '$password';" 2>/dev/null; print_success "User '$username' created."; }
backup_database() { print_section "Backup Database"; require_running; mkdir -p "$BACKUP_DIR"; list_databases; read -rp "Database to backup: " dbname; [ -z "$dbname" ] && print_error "Name empty." && return; BACKUP_FILE="$BACKUP_DIR/${dbname}_$DATE.sql"; print_info "Backing up..."; $PG_DUMP "$dbname" > "$BACKUP_FILE" 2>/dev/null; if [ $? -eq 0 ]; then print_success "Saved: $BACKUP_FILE"; else print_error "Backup failed."; fi; }
backup_all() { print_section "Backup All"; require_running; mkdir -p "$BACKUP_DIR"; BACKUP_FILE="$BACKUP_DIR/all_$DATE.sql"; $PG_DUMPALL > "$BACKUP_FILE" 2>/dev/null; if [ $? -eq 0 ]; then print_success "Saved: $BACKUP_FILE"; else print_error "Failed."; fi; }
show_connections() { print_section "Active Connections"; require_running; $PSQL -c "SELECT pid,usename,datname,state FROM pg_stat_activity WHERE state IS NOT NULL;" 2>/dev/null; }
health_check() { print_section "Health Check"; if is_running; then print_success "Status: RUNNING"; else print_error "Status: STOPPED"; return; fi; DB_COUNT=$($PSQL -t -c "SELECT count(*) FROM pg_database WHERE datistemplate=false;" 2>/dev/null | xargs); print_info "User Databases: $DB_COUNT"; UPTIME=$($PSQL -t -c "SELECT now()-pg_postmaster_start_time();" 2>/dev/null | xargs); print_info "Uptime: $UPTIME"; DISK=$(du -sh "$SHAKTI_DATA" 2>/dev/null | cut -f1); print_info "Data Size: $DISK"; CONN=$($PSQL -t -c "SELECT count(*) FROM pg_stat_activity;" 2>/dev/null | xargs); print_info "Connections: $CONN"; print_success "Health check done."; }
show_menu() { print_header; echo " 1. Start   2. Stop   3. Restart   4. Status"; echo " 5. Version   6. List DBs   7. Create DB   8. Drop DB"; echo " 9. List Users   10. Create User"; echo " 11. Backup DB   12. Backup All   13. Connections   14. Health Check"; echo " 0. Exit"; echo ""; read -rp "Choice: " choice; }
while true; do
  show_menu
  case $choice in
    1) start_db ;; 2) stop_db ;; 3) restart_db ;; 4) status_db ;;
    5) show_version ;; 6) list_databases ;; 7) create_database ;; 8) drop_database ;;
    9) list_users ;; 10) create_user ;; 11) backup_database ;; 12) backup_all ;;
    13) show_connections ;; 14) health_check ;;
    0) print_info "Goodbye!"; exit 0 ;;
    *) print_error "Invalid choice." ;;
  esac
  echo ""; read -rp "Press Enter to continue..."
done

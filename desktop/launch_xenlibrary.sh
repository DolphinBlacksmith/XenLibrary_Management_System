#!/usr/bin/env bash
# XenLibrary — Linux Desktop Application Launcher
# 1) MSSQL konteyneri kapaliysa otomatik baslatir ve veritabanini hazirlar
# 2) Streamlit uygulamasini port 8502'de baslatir (8501 kullanan uygulamalarla cakismaz)
# 3) Chrome App modunda adres cubuksuz klasik masaustu penceresi acar
# 4) Pencere kapatildiginda Streamlit sunucusunu otomatik temizler

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "$SCRIPT_DIR/../app.py" ]]; then
    DEFAULT_PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
else
    DEFAULT_PROJECT_DIR="$HOME/Desktop/XenLibrary"
fi

PROJECT_DIR="${XENLIBRARY_PROJECT_DIR:-$DEFAULT_PROJECT_DIR}"
APP_SCRIPT="$PROJECT_DIR/app.py"
INIT_DB_SCRIPT="$PROJECT_DIR/init_db.py"

APP_DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/XenLibrary"
CHROME_PROFILE="$APP_DATA_DIR/chrome-profile"
LOG_FILE="$APP_DATA_DIR/xenlibrary.log"
PID_FILE="$APP_DATA_DIR/server.pid"

if [[ -f "$APP_DATA_DIR/icon.png" ]]; then
    ICON_PATH="$APP_DATA_DIR/icon.png"
else
    ICON_PATH="$SCRIPT_DIR/icon.png"
fi

if [[ -f "$APP_DATA_DIR/splash_window.py" ]]; then
    SPLASH_SCRIPT="$APP_DATA_DIR/splash_window.py"
else
    SPLASH_SCRIPT="$SCRIPT_DIR/splash_window.py"
fi

HOST="127.0.0.1"
PORT="${XENLIBRARY_PORT:-8502}"
APP_URL="http://${HOST}:${PORT}/"
HEALTH_URL="http://${HOST}:${PORT}/_stcore/health"

DB_SERVER="${DB_SERVER:-127.0.0.1}"
DB_PORT="${DB_PORT:-1433}"
DB_NAME="${DB_NAME:-XenLibrary}"
DB_USER="${DB_USER:-sa}"
DB_PASSWORD="${DB_PASSWORD:-YunusMssql123!}"

export PATH="$HOME/.local/bin:$PATH"

mkdir -p "$APP_DATA_DIR"

log() {
    printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$LOG_FILE"
}

notify() {
    local title="$1"
    local body="$2"
    if command -v notify-send >/dev/null 2>&1; then
        notify-send -i "$ICON_PATH" "$title" "$body" 2>/dev/null || true
    fi
}

show_error() {
    local msg="$1"
    log "ERROR: $msg"
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title="XenLibrary - Sahaf & Kütüphane" --text="$msg" --width=440 2>/dev/null || true
    else
        notify "XenLibrary Hatası" "$msg"
    fi
}

is_server_healthy() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsS --max-time 1 "$HEALTH_URL" >/dev/null 2>&1
        return $?
    fi
    python3 -c "import urllib.request; urllib.request.urlopen('$HEALTH_URL', timeout=1)" >/dev/null 2>&1
}

is_mssql_ready() {
    python3 -c "
import pymssql
conn = pymssql.connect(
    server='$DB_SERVER',
    port=int('$DB_PORT'),
    user='$DB_USER',
    password='$DB_PASSWORD',
    database='$DB_NAME',
    login_timeout=2
)
conn.close()
" >/dev/null 2>&1
}

ensure_mssql_running() {
    if is_mssql_ready; then
        log "MSSQL ($DB_NAME) already ready on ${DB_SERVER}:${DB_PORT}."
        return 0
    fi

    log "MSSQL not immediately reachable. Checking Docker containers..."
    if command -v docker >/dev/null 2>&1; then
        for cname in mssql-server xenlibrary-mssql; do
            if docker ps -a --format '{{.Names}}' 2>/dev/null | grep -qx "$cname"; then
                log "Starting Docker container: $cname"
                docker start "$cname" >> "$LOG_FILE" 2>&1 || true
                break
            fi
        done
    fi

    for _ in $(seq 1 35); do
        if is_mssql_ready; then
            log "MSSQL ($DB_NAME) is now ready."
            return 0
        fi
        if python3 -c "import pymssql; c=pymssql.connect(server='$DB_SERVER', port=int('$DB_PORT'), user='$DB_USER', password='$DB_PASSWORD', database='master', login_timeout=2); c.close()" >/dev/null 2>&1; then
            log "MSSQL master reachable; running init_db.py to ensure XenLibrary schema..."
            (cd "$PROJECT_DIR" && python3 "$INIT_DB_SCRIPT") >> "$LOG_FILE" 2>&1 || true
            if is_mssql_ready; then
                return 0
            fi
        fi
        sleep 1
    done

    return 1
}

get_running_pid() {
    if [[ -f "$PID_FILE" ]]; then
        local pid
        pid="$(cat "$PID_FILE" 2>/dev/null || true)"
        if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
            if ps -p "$pid" -o args= 2>/dev/null | grep -q "streamlit"; then
                echo "$pid"
                return 0
            fi
        fi
        rm -f "$PID_FILE"
    fi
    return 1
}

stop_server() {
    local pid
    if pid="$(get_running_pid)"; then
        log "Stopping XenLibrary Streamlit server (PID: $pid)..."
        kill -TERM "$pid" 2>/dev/null || true
        for _ in $(seq 1 20); do
            if ! kill -0 "$pid" 2>/dev/null; then
                break
            fi
            sleep 0.2
        done
        if kill -0 "$pid" 2>/dev/null; then
            kill -KILL "$pid" 2>/dev/null || true
        fi
        rm -f "$PID_FILE"
    fi

    local stray_pids
    stray_pids="$(pgrep -f "streamlit.*$PROJECT_DIR/app.py|streamlit.*--server.port $PORT" 2>/dev/null || true)"
    if [[ -n "$stray_pids" ]]; then
        log "Stopping stray XenLibrary PIDs: $stray_pids"
        kill -TERM $stray_pids 2>/dev/null || true
        sleep 0.4
        kill -KILL $stray_pids 2>/dev/null || true
    fi
}

MODE="${1:---app}"

if [[ "$MODE" == "--stop" ]]; then
    stop_server || true
    notify "XenLibrary" "Arka plan sunucusu durduruldu."
    exit 0
fi

if [[ ! -f "$APP_SCRIPT" ]]; then
    show_error "XenLibrary proje dosyası bulunamadı:\n$APP_SCRIPT"
    exit 1
fi

STREAMLIT_BIN="$(command -v streamlit || echo "$HOME/.local/bin/streamlit")"
if [[ ! -x "$STREAMLIT_BIN" ]]; then
    show_error "Streamlit bulunamadı! Lütfen 'pip install streamlit' ile kurulu olduğundan emin olun."
    exit 1
fi

if [[ -f "$LOG_FILE" ]] && [[ "$(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0)" -gt 2097152 ]]; then
    tail -n 500 "$LOG_FILE" > "${LOG_FILE}.tmp" && mv "${LOG_FILE}.tmp" "$LOG_FILE"
fi

OWNED_SERVER=0
SERVER_PID=""
SPLASH_PID=""

close_splash() {
    if [[ -n "$SPLASH_PID" ]] && kill -0 "$SPLASH_PID" 2>/dev/null; then
        kill -TERM "$SPLASH_PID" 2>/dev/null || true
        sleep 0.25
        kill -KILL "$SPLASH_PID" 2>/dev/null || true
    fi
    SPLASH_PID=""
}

cleanup() {
    close_splash
    if [[ "$OWNED_SERVER" -eq 1 ]] && [[ -n "$SERVER_PID" ]]; then
        log "App window closed. Stopping Streamlit (PID: $SERVER_PID)..."
        if kill -0 "$SERVER_PID" 2>/dev/null; then
            kill -TERM "$SERVER_PID" 2>/dev/null || true
            for _ in $(seq 1 20); do
                if ! kill -0 "$SERVER_PID" 2>/dev/null; then
                    break
                fi
                sleep 0.2
            done
            if kill -0 "$SERVER_PID" 2>/dev/null; then
                kill -KILL "$SERVER_PID" 2>/dev/null || true
            fi
        fi
        rm -f "$PID_FILE"
        log "XenLibrary stopped cleanly."
    fi
}

show_splash() {
    if [[ -f "$SPLASH_SCRIPT" ]] && [[ -n "${DISPLAY:-}" ]]; then
        /usr/bin/python3 "$SPLASH_SCRIPT" >> "$LOG_FILE" 2>&1 &
        SPLASH_PID=$!
    fi
}

start_and_wait_for_app() {
    if is_server_healthy; then
        log "XenLibrary already running on port $PORT."
        return 0
    fi

    show_splash

    if ! ensure_mssql_running; then
        close_splash
        show_error "MSSQL veritabanı sunucusuna (${DB_SERVER}:${DB_PORT}) bağlanılamadı!\n\nDocker'ın çalıştığından emin olun.\nLog: $LOG_FILE"
        return 1
    fi

    local existing_pid
    if existing_pid="$(get_running_pid)"; then
        log "Streamlit already booting (PID: $existing_pid). Waiting..."
    else
        log "=== Starting XenLibrary Streamlit Server on port $PORT ==="
        (
            cd "$PROJECT_DIR"
            export DB_SERVER DB_PORT DB_NAME DB_USER DB_PASSWORD
            exec "$STREAMLIT_BIN" run "$APP_SCRIPT" \
                --server.address "$HOST" \
                --server.port "$PORT" \
                --server.headless true \
                --browser.gatherUsageStats false
        ) >> "$LOG_FILE" 2>&1 &
        SERVER_PID=$!
        echo "$SERVER_PID" > "$PID_FILE"
        OWNED_SERVER=1
        log "Streamlit launched with PID $SERVER_PID."
    fi

    for _ in $(seq 1 120); do
        if is_server_healthy; then
            log "XenLibrary is ready on $APP_URL!"
            return 0
        fi
        if [[ "$OWNED_SERVER" -eq 1 ]] && ! kill -0 "$SERVER_PID" 2>/dev/null; then
            close_splash
            show_error "XenLibrary başlatılamadı!\n\nDetaylar için log:\n$LOG_FILE"
            return 1
        fi
        sleep 0.25
    done

    close_splash
    show_error "XenLibrary 30 saniye içinde yanıt vermedi.\n\nLog:\n$LOG_FILE"
    return 1
}

if [[ "$MODE" == "--browser" ]]; then
    if ! start_and_wait_for_app; then
        exit 1
    fi
    close_splash
    xdg-open "$APP_URL" >/dev/null 2>&1 &
    exit 0
fi

trap cleanup EXIT INT TERM

if ! start_and_wait_for_app; then
    exit 1
fi

mkdir -p "$CHROME_PROFILE/Default"
touch "$CHROME_PROFILE/First Run"
if [[ ! -f "$CHROME_PROFILE/Default/Preferences" ]]; then
    cat > "$CHROME_PROFILE/Default/Preferences" <<'PREFS'
{
  "browser": {
    "check_default_browser": false,
    "has_seen_welcome_page": true
  },
  "translate": {
    "enabled": false
  }
}
PREFS
fi

CHROME_BIN=""
for candidate in /usr/bin/google-chrome-stable /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser; do
    if [[ -x "$candidate" ]]; then
        CHROME_BIN="$candidate"
        break
    fi
done

if [[ -z "$CHROME_BIN" ]]; then
    OWNED_SERVER=0
    close_splash
    xdg-open "$APP_URL" >/dev/null 2>&1 &
    exit 0
fi

if [[ -n "$SPLASH_PID" ]]; then
    (
        sleep 0.8
        kill -TERM "$SPLASH_PID" 2>/dev/null || true
        sleep 0.35
        kill -KILL "$SPLASH_PID" 2>/dev/null || true
    ) &
fi

log "Launching XenLibrary Chrome App Window ($APP_URL)..."

"$CHROME_BIN" \
    --user-data-dir="$CHROME_PROFILE" \
    --app="$APP_URL" \
    --class="xenlibrary" \
    --window-size=1360,860 \
    --no-first-run \
    --no-default-browser-check \
    --disable-features=Translate \
    >> "$LOG_FILE" 2>&1

EXIT_CODE=$?
log "XenLibrary App Window exited with code $EXIT_CODE."
exit 0

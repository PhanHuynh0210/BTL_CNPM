import flet as ft
import requests
import time
import threading

# ── Cấu hình ──────────────────────────────────────────────────────────────────
HOST      = "app.coreiot.io"
EMAIL     = "hoanghuynhvnpt@gmail.com"
PASSWORD  = "huynh0210"
DEVICE_ID = "09ab5340-3288-11f1-9981-cffbb69f5b14"
INTERVAL  = 2          # giây giữa các lần cập nhật

# ── Bảng màu ──────────────────────────────────────────────────────────────────
BG_PAGE   = "#07090F"
BG_CARD   = "#0D1117"
BG_CARD2  = "#111827"
BORDER    = "#1C2333"
MUTED     = "#4A5568"
MUTED2    = "#8892A4"

def temp_color(v: float) -> str:
    if v < 20:  return "#4FC3F7"
    if v < 30:  return "#00E5A0"
    if v < 38:  return "#FFB74D"
    return "#FF5252"

def humi_color(v: float) -> str:
    if v < 30:  return "#FF8A65"
    if v < 60:  return "#4FC3F7"
    return "#7C4DFF"

def temp_label(v: float) -> str:
    if v < 20:  return "LẠNH"
    if v < 30:  return "MÁT MẺ"
    if v < 38:  return "ẤM"
    return "NÓNG"

def humi_label(v: float) -> str:
    if v < 30:  return "KHÔ"
    if v < 60:  return "THOẢI MÁI"
    return "ẨM ƯỚT"


# ── History buffer (last N readings for mini-sparkline) ────────────────────────
MAX_HISTORY = 12

def _spark(values: list[float], color: str, max_val: float) -> ft.Row:
    """Render a simple bar-sparkline from a list of floats."""
    if not values:
        return ft.Row([])
    bars = []
    for v in values[-MAX_HISTORY:]:
        ratio = max(0.05, min(v / max_val, 1.0))
        bars.append(
            ft.Container(
                width=14,
                height=max(4, int(ratio * 40)),
                bgcolor=color,
                border_radius=ft.BorderRadius(2, 2, 2, 2),
                opacity=0.35 + 0.65 * ratio,
            )
        )
    return ft.Row(
        bars,
        vertical_alignment=ft.CrossAxisAlignment.END,
        spacing=3,
    )


def main(page: ft.Page):
    page.title        = "CoreIOT Monitor"
    page.theme_mode   = ft.ThemeMode.DARK
    page.bgcolor      = BG_PAGE
    page.padding      = 0
    page.scroll       = ft.ScrollMode.AUTO

    # ── State ──────────────────────────────────────────────────────────────────
    token_holder: list[str | None] = [None]
    is_fetching   = threading.Event()
    temp_history: list[float] = []
    humi_history: list[float] = []

    # ── Controls ───────────────────────────────────────────────────────────────
    txt_temp      = ft.Text("--",   size=60, weight="bold", color="#00E5A0",
                            font_family="monospace")
    txt_humi      = ft.Text("--",   size=60, weight="bold", color="#4FC3F7",
                            font_family="monospace")
    lbl_temp      = ft.Text("--",   size=11, weight="bold", color="#00E5A0",
                            font_family="monospace")
    lbl_humi      = ft.Text("--",   size=11, weight="bold", color="#4FC3F7",
                            font_family="monospace")
    bar_temp      = ft.Container(width=4, height=6, bgcolor="#00E5A0", border_radius=3)
    bar_humi      = ft.Container(width=4, height=6, bgcolor="#4FC3F7", border_radius=3)
    spark_temp    = ft.Row([])
    spark_humi    = ft.Row([])

    dot_status    = ft.Container(width=9, height=9, bgcolor="#FFB74D", border_radius=5)
    txt_status    = ft.Text("ĐANG KẾT NỐI", size=11, color="#FFB74D",
                            weight="bold", font_family="monospace")
    txt_time      = ft.Text("--", color=MUTED, size=11, font_family="monospace")

    # Countdown ring — strokes from 0→1 each INTERVAL seconds
    progress_ring = ft.ProgressRing(
        value=0,
        width=18,
        height=18,
        stroke_width=2.5,
        color=MUTED,
        bgcolor="#1C2333",
    )

    # Refresh button
    btn_refresh = ft.IconButton(
        icon=ft.Icons.REFRESH_ROUNDED,
        icon_color=MUTED2,
        icon_size=20,
        tooltip="Làm mới ngay",
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            bgcolor={"": "#1A2035"},
            overlay_color={"hovered": "#2A3555"},
        ),
        on_click=lambda _: schedule_immediate_refresh(),
    )

    # ── Animate status dot ─────────────────────────────────────────────────────
    _dot_anim_running = [False]

    def pulse_dot_once():
        """Single blink animation for the status dot."""
        if not _dot_anim_running[0]:
            return
        orig = dot_status.bgcolor
        dot_status.opacity = 0.4
        page.update()
        time.sleep(0.25)
        dot_status.opacity = 1.0
        page.update()

    # ── Auth ───────────────────────────────────────────────────────────────────
    def get_jwt_token() -> str | None:
        try:
            res = requests.post(
                f"https://{HOST}/api/auth/login",
                json={"username": EMAIL, "password": PASSWORD},
                timeout=10,
            )
            if res.status_code == 200:
                return res.json().get("token")
        except Exception as e:
            print(f"[AUTH] Lỗi mạng: {e}")
        return None

    # ── Fetch telemetry ────────────────────────────────────────────────────────
    def fetch_telemetry():
        token = token_holder[0]
        if not token:
            set_status("error", "CHƯA ĐĂNG NHẬP")
            page.update()
            return

        url = (
            f"https://{HOST}/api/plugins/telemetry/DEVICE/{DEVICE_ID}"
            "/values/timeseries?keys=temperature,humidity"
        )
        headers = {"X-Authorization": f"Bearer {token}", "Accept": "application/json"}

        try:
            res = requests.get(url, headers=headers, timeout=6)

            if res.status_code == 401:
                # Token hết hạn — lấy lại
                new_token = get_jwt_token()
                if new_token:
                    token_holder[0] = new_token
                    fetch_telemetry()
                else:
                    set_status("error", "SAI TÀI KHOẢN")
                page.update()
                return

            if res.status_code == 200:
                data = res.json()
                print(f"[DATA] {data}")
                _apply_data(data)
                set_status("online", "ONLINE")
            else:
                set_status("error", f"HTTP {res.status_code}")

        except requests.exceptions.Timeout:
            set_status("error", "TIMEOUT")
        except Exception as e:
            print(f"[FETCH] {e}")
            set_status("error", "MẤT KẾT NỐI")

        txt_time.value = f"Cập nhật lúc {time.strftime('%H:%M:%S')}"
        page.update()

    def _apply_data(data: dict):
        if "temperature" in data and data["temperature"]:
            t  = float(data["temperature"][0]["value"])
            tc = temp_color(t)
            txt_temp.value   = f"{t:.1f}"
            txt_temp.color   = tc
            lbl_temp.value   = temp_label(t)
            lbl_temp.color   = tc
            bar_temp.width   = max(4, min(int((t / 50) * 260), 260))
            bar_temp.bgcolor = tc
            temp_history.append(t)
            if len(temp_history) > MAX_HISTORY:
                temp_history.pop(0)
            spark_temp.controls = _spark(temp_history, tc, 50).controls

        if "humidity" in data and data["humidity"]:
            h  = float(data["humidity"][0]["value"])
            hc = humi_color(h)
            txt_humi.value   = f"{h:.1f}"
            txt_humi.color   = hc
            lbl_humi.value   = humi_label(h)
            lbl_humi.color   = hc
            bar_humi.width   = max(4, min(int((h / 100) * 260), 260))
            bar_humi.bgcolor = hc
            humi_history.append(h)
            if len(humi_history) > MAX_HISTORY:
                humi_history.pop(0)
            spark_humi.controls = _spark(humi_history, hc, 100).controls

    # ── Status helper ──────────────────────────────────────────────────────────
    STATUS_COLORS = {
        "online":     "#00E5A0",
        "connecting": "#FFB74D",
        "error":      "#FF5252",
    }

    def set_status(kind: str, text: str):
        c = STATUS_COLORS.get(kind, MUTED2)
        dot_status.bgcolor  = c
        txt_status.value    = text
        txt_status.color    = c

    # ── Countdown ring animation ───────────────────────────────────────────────
    _force_now = threading.Event()

    def schedule_immediate_refresh():
        _force_now.set()

    def _ring_tick(elapsed: float, total: float):
        progress_ring.value = elapsed / total
        page.update()

    # ── Main background loop ───────────────────────────────────────────────────
    def update_loop():
        set_status("connecting", "ĐANG KẾT NỐI")
        page.update()

        token = get_jwt_token()
        if not token:
            set_status("error", "SAI TÀI KHOẢN")
            page.update()
            return
        token_holder[0] = token

        while True:
            progress_ring.value = 0
            fetch_telemetry()

            # Tick countdown ring while waiting
            start = time.time()
            _force_now.clear()
            steps = 20
            for i in range(1, steps + 1):
                if _force_now.is_set():
                    break
                _ring_tick(i / steps, 1.0)
                time.sleep(INTERVAL / steps)

    # ── Card builder ───────────────────────────────────────────────────────────
    def sensor_card(
        icon_name, icon_color, title, unit,
        txt_val, txt_lbl, bar, spark,
    ) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                [
                    # Header row
                    ft.Row(
                        [
                            ft.Container(
                                content=ft.Icon(icon_name, color=icon_color, size=20),
                                width=40, height=40,
                                bgcolor=f"{icon_color}1A",
                                border_radius=12,
                                alignment=ft.alignment.center,
                            ),
                            ft.Column(
                                [
                                    ft.Text(title, color=MUTED2, size=12,
                                            weight="w600", font_family="monospace"),
                                    txt_lbl,
                                ],
                                spacing=1,
                            ),
                        ],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    # Value row
                    ft.Row(
                        [
                            txt_val,
                            ft.Text(unit, color=MUTED, size=22,
                                    weight="w300"),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.END,
                        spacing=4,
                    ),
                    # Progress bar
                    ft.Stack(
                        [
                            ft.Container(
                                width=260, height=6,
                                bgcolor="#1A2035",
                                border_radius=3,
                            ),
                            bar,
                        ]
                    ),
                    # Sparkline label
                    ft.Row(
                        [
                            ft.Text("Lịch sử", color=MUTED, size=10,
                                    font_family="monospace"),
                        ]
                    ),
                    # Sparkline chart
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Container(
                                    content=spark,
                                    height=44,
                                    alignment=ft.alignment.bottom_left,
                                ),
                            ]
                        ),
                        padding=ft.padding.only(top=4),
                    ),
                ],
                spacing=12,
            ),
            padding=ft.padding.symmetric(horizontal=22, vertical=20),
            bgcolor=BG_CARD2,
            border_radius=22,
            border=ft.border.all(1, BORDER),
            shadow=ft.BoxShadow(
                blur_radius=30,
                color="#00000055",
                offset=ft.Offset(0, 10),
            ),
        )

    # ── Page layout ────────────────────────────────────────────────────────────
    page.add(
        ft.Column(
            [
                # ── App bar ────────────────────────────────────────────────────
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text("CORE IOT", size=22, weight="bold",
                                            color="white", font_family="monospace"),
                                    ft.Text("REALTIME DASHBOARD", size=10,
                                            color=MUTED, weight="w600",
                                            font_family="monospace"),
                                ],
                                spacing=2,
                            ),
                            ft.Row(
                                [
                                    dot_status,
                                    txt_status,
                                ],
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.padding.symmetric(horizontal=24, vertical=20),
                ),

                # ── Divider ────────────────────────────────────────────────────
                ft.Container(
                    height=1,
                    bgcolor=BORDER,
                    margin=ft.margin.symmetric(horizontal=20),
                ),

                # ── Sub-header: device info + time + refresh ───────────────────
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.SENSORS_ROUNDED,
                                    color=MUTED, size=14),
                            ft.Text(
                                f"{DEVICE_ID[:8].upper()}…",
                                color=MUTED, size=11,
                                font_family="monospace",
                            ),
                            ft.Container(expand=True),
                            txt_time,
                            ft.Row(
                                [progress_ring, btn_refresh],
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=ft.padding.symmetric(horizontal=20, vertical=10),
                ),

                # ── Sensor cards ───────────────────────────────────────────────
                ft.Container(
                    content=ft.Column(
                        [
                            sensor_card(
                                ft.Icons.THERMOSTAT_ROUNDED,
                                "#FF6B6B",
                                "NHIỆT ĐỘ", "°C",
                                txt_temp, lbl_temp, bar_temp, spark_temp,
                            ),
                            sensor_card(
                                ft.Icons.WATER_DROP_ROUNDED,
                                "#4FC3F7",
                                "ĐỘ ẨM", "%",
                                txt_humi, lbl_humi, bar_humi, spark_humi,
                            ),
                        ],
                        spacing=16,
                    ),
                    padding=ft.padding.symmetric(horizontal=20),
                ),

                # ── Footer ─────────────────────────────────────────────────────
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.AUTORENEW_ROUNDED,
                                    color="#1E2A3A", size=14),
                            ft.Text(
                                f"Tự động cập nhật mỗi {INTERVAL}s",
                                color="#1E2A3A", size=11,
                                font_family="monospace",
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=5,
                    ),
                    padding=ft.padding.only(top=18, bottom=28),
                ),
            ],
            spacing=0,
        )
    )

    threading.Thread(target=update_loop, daemon=True).start()


if __name__ == "__main__":
    ft.app(target=main)

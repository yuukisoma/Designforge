import sys
import os
import asyncio

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QFrame, QScrollArea,
    QGraphicsDropShadowEffect, QSizePolicy
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QTimer, QSize
from PyQt5.QtGui import QColor, QFont, QLinearGradient, QPalette, QIcon, QPixmap, QPainter, QBrush

from parser import parse_prompt
from ux_engine import get_design_spec
from generator import generate_ui as generate_html


class GeneratorThread(QThread):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, prompt):
        super().__init__()
        self.prompt = prompt

    def run(self):
        try:
            parsed = parse_prompt(self.prompt, None, {})
            spec = get_design_spec(parsed)
            html, _ = asyncio.run(generate_html(parsed, spec, {}))
            self.finished.emit(html)
        except Exception as e:
            self.error.emit(str(e))


class AnimatedButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(48)
        self._apply_style(False)

    def _apply_style(self, hovered):
        if hovered:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #C9A84C, stop:1 #E8C97A);
                    color: #0A0A0F;
                    border: none;
                    border-radius: 12px;
                    font-size: 14px;
                    font-weight: 700;
                    letter-spacing: 1px;
                    padding: 0 24px;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #A8843C, stop:1 #C9A84C);
                    color: #0A0A0F;
                    border: none;
                    border-radius: 12px;
                    font-size: 14px;
                    font-weight: 700;
                    letter-spacing: 1px;
                    padding: 0 24px;
                }
            """)

    def enterEvent(self, e):
        self._apply_style(True)
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._apply_style(False)
        super().leaveEvent(e)


class ChipButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(32)
        self._apply_style(False)

    def _apply_style(self, hovered):
        if hovered:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(201, 168, 76, 0.2);
                    color: #C9A84C;
                    border: 1px solid rgba(201, 168, 76, 0.6);
                    border-radius: 16px;
                    font-size: 11px;
                    font-weight: 600;
                    padding: 0 14px;
                    letter-spacing: 0.5px;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(201, 168, 76, 0.08);
                    color: rgba(201, 168, 76, 0.8);
                    border: 1px solid rgba(201, 168, 76, 0.25);
                    border-radius: 16px;
                    font-size: 11px;
                    font-weight: 600;
                    padding: 0 14px;
                    letter-spacing: 0.5px;
                }
            """)

    def enterEvent(self, e):
        self._apply_style(True)
        super().enterEvent(e)

    def leaveEvent(self, e):
        self._apply_style(False)
        super().leaveEvent(e)


class LoadingDots(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dots = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
        self.setStyleSheet("color: #C9A84C; font-size: 13px; background: transparent;")
        self.setAlignment(Qt.AlignCenter)
        self.hide()

    def start(self):
        self.dots = 0
        self.show()
        self.timer.start(400)

    def stop(self):
        self.timer.stop()
        self.hide()
        self.setText("")

    def _tick(self):
        self.dots = (self.dots + 1) % 4
        self.setText("Crafting your design" + "." * self.dots)


class SnapUI(QWidget):
    def __init__(self):
        super().__init__()
        self.thread = None
        self.setWindowTitle("AI UI Designer")
        self.setMinimumSize(1280, 780)
        self.resize(1400, 860)

        # Deep space dark theme
        self.setStyleSheet("""
            QWidget {
                background-color: #08080F;
                color: #E8E0D0;
                font-family: 'Segoe UI', 'SF Pro Display', sans-serif;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 4px;
            }
            QScrollBar::handle:vertical {
                background: rgba(201, 168, 76, 0.3);
                border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── TOP BAR ──────────────────────────────────────────
        topbar = QFrame()
        topbar.setFixedHeight(64)
        topbar.setStyleSheet("""
            QFrame {
                background-color: rgba(12, 12, 20, 0.95);
                border-bottom: 1px solid rgba(201, 168, 76, 0.15);
            }
        """)
        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(28, 0, 28, 0)

        # Logo area
        logo_frame = QFrame()
        logo_frame.setStyleSheet("background: transparent; border: none;")
        logo_layout = QHBoxLayout(logo_frame)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(10)

        diamond = QLabel("✦")
        diamond.setStyleSheet("""
            color: #C9A84C;
            font-size: 20px;
            background: transparent;
            border: none;
        """)

        logo_text = QLabel("DesignForge")
        logo_text.setStyleSheet("""
            color: #E8E0D0;
            font-size: 18px;
            font-weight: 700;
            letter-spacing: 1px;
            background: transparent;
            border: none;
        """)

        logo_sub = QLabel("AI")
        logo_sub.setStyleSheet("""
            color: #C9A84C;
            font-size: 18px;
            font-weight: 300;
            background: transparent;
            border: none;
        """)

        logo_layout.addWidget(diamond)
        logo_layout.addWidget(logo_text)
        logo_layout.addWidget(logo_sub)
        logo_layout.addStretch()

        # Center tagline
        tagline = QLabel("Transform ideas into interfaces")
        tagline.setStyleSheet("""
            color: rgba(232, 224, 208, 0.35);
            font-size: 12px;
            letter-spacing: 2px;
            background: transparent;
            border: none;
        """)
        tagline.setAlignment(Qt.AlignCenter)

        # Status badge
        status_badge = QFrame()
        status_badge.setFixedSize(120, 28)
        status_badge.setStyleSheet("""
            QFrame {
                background-color: rgba(16, 185, 129, 0.1);
                border: 1px solid rgba(16, 185, 129, 0.3);
                border-radius: 14px;
            }
        """)
        badge_layout = QHBoxLayout(status_badge)
        badge_layout.setContentsMargins(10, 0, 10, 0)
        badge_layout.setSpacing(6)

        dot = QLabel("●")
        dot.setStyleSheet("color: #10B981; font-size: 8px; background: transparent; border: none;")
        badge_text = QLabel("Ready")
        badge_text.setStyleSheet("color: #10B981; font-size: 11px; font-weight: 600; background: transparent; border: none;")
        badge_layout.addWidget(dot)
        badge_layout.addWidget(badge_text)

        topbar_layout.addWidget(logo_frame, 1)
        topbar_layout.addWidget(tagline, 2)
        topbar_layout.addStretch(1)
        topbar_layout.addWidget(status_badge)

        root.addWidget(topbar)

        # ── MAIN CONTENT ─────────────────────────────────────
        content = QFrame()
        content.setStyleSheet("background: transparent; border: none;")
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)

        # ── LEFT PANEL ───────────────────────────────────────
        left = QFrame()
        left.setFixedWidth(360)
        left.setStyleSheet("""
            QFrame {
                background-color: rgba(14, 14, 24, 0.8);
                border: 1px solid rgba(201, 168, 76, 0.12);
                border-radius: 20px;
            }
        """)

        # Glow effect on left panel
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(40)
        glow.setColor(QColor(201, 168, 76, 30))
        glow.setOffset(0, 0)
        left.setGraphicsEffect(glow)

        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(28, 28, 28, 28)
        left_layout.setSpacing(0)

        # Section header
        input_header = QLabel("DESCRIBE YOUR UI")
        input_header.setStyleSheet("""
            color: rgba(201, 168, 76, 0.7);
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 3px;
            background: transparent;
        """)
        left_layout.addWidget(input_header)
        left_layout.addSpacing(12)

        # Text input
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "e.g. A dark fintech dashboard with sidebar navigation, "
            "revenue charts, transaction table and user profile..."
        )
        self.text_input.setFixedHeight(160)
        self.text_input.setStyleSheet("""
            QTextEdit {
                background-color: rgba(8, 8, 15, 0.9);
                border: 1px solid rgba(201, 168, 76, 0.2);
                border-radius: 12px;
                color: #E8E0D0;
                padding: 14px;
                font-size: 13px;
                line-height: 1.6;
                selection-background-color: rgba(201, 168, 76, 0.3);
            }
            QTextEdit:focus {
                border: 1px solid rgba(201, 168, 76, 0.5);
            }
        """)
        left_layout.addWidget(self.text_input)
        left_layout.addSpacing(20)

        # Quick prompts label
        prompts_label = QLabel("QUICK PROMPTS")
        prompts_label.setStyleSheet("""
            color: rgba(232, 224, 208, 0.3);
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 2.5px;
            background: transparent;
        """)
        left_layout.addWidget(prompts_label)
        left_layout.addSpacing(10)

        # Chip buttons grid
        chips_row1 = QHBoxLayout()
        chips_row1.setSpacing(8)
        chips_row2 = QHBoxLayout()
        chips_row2.setSpacing(8)

        examples = [
            ("Fintech Dashboard", "Dark fintech dashboard with charts, sidebar and transaction table"),
            ("SaaS Landing", "Modern SaaS landing page with hero, features and pricing"),
            ("Health App", "Clean health app UI with patient stats and appointment cards"),
            ("E-commerce", "Playful e-commerce product page with cart and reviews"),
            ("Chat App", "Dark social chat app with sidebar contacts and message feed"),
            ("Admin Panel", "Corporate admin panel with data tables and analytics"),
        ]

        for i, (label, prompt) in enumerate(examples):
            btn = ChipButton(label)
            btn.clicked.connect(lambda _, p=prompt: self.text_input.setText(p))
            if i < 3:
                chips_row1.addWidget(btn)
            else:
                chips_row2.addWidget(btn)

        left_layout.addLayout(chips_row1)
        left_layout.addSpacing(8)
        left_layout.addLayout(chips_row2)
        left_layout.addSpacing(24)

        # Divider
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background: rgba(201, 168, 76, 0.1); border: none;")
        left_layout.addWidget(divider)
        left_layout.addSpacing(24)

        # Loading dots
        self.loading_dots = LoadingDots()
        left_layout.addWidget(self.loading_dots)

        # Generate button
        self.generate_btn = AnimatedButton("✦  Generate Design")
        self.generate_btn.clicked.connect(self.handle_generate)
        left_layout.addWidget(self.generate_btn)
        left_layout.addSpacing(16)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("""
            color: rgba(232, 224, 208, 0.4);
            font-size: 11px;
            background: transparent;
        """)
        self.status_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.status_label)

        left_layout.addStretch()

        # Tips section at bottom
        tips_frame = QFrame()
        tips_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(201, 168, 76, 0.05);
                border: 1px solid rgba(201, 168, 76, 0.1);
                border-radius: 10px;
            }
        """)
        tips_layout = QVBoxLayout(tips_frame)
        tips_layout.setContentsMargins(14, 12, 14, 12)
        tips_layout.setSpacing(6)

        tips_title = QLabel("💡  Pro Tips")
        tips_title.setStyleSheet("color: rgba(201, 168, 76, 0.8); font-size: 11px; font-weight: 700; background: transparent;")

        tips = [
            "Mention tone: dark, modern, playful",
            "Specify industry for better colors",
            "List components you need",
        ]
        tips_layout.addWidget(tips_title)
        for tip in tips:
            t = QLabel(f"  · {tip}")
            t.setStyleSheet("color: rgba(232, 224, 208, 0.4); font-size: 10px; background: transparent;")
            tips_layout.addWidget(t)

        left_layout.addWidget(tips_frame)

        # ── RIGHT PANEL ──────────────────────────────────────
        right = QFrame()
        right.setStyleSheet("""
            QFrame {
                background-color: rgba(14, 14, 24, 0.6);
                border: 1px solid rgba(201, 168, 76, 0.1);
                border-radius: 20px;
            }
        """)

        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Preview header bar
        preview_bar = QFrame()
        preview_bar.setFixedHeight(48)
        preview_bar.setStyleSheet("""
            QFrame {
                background-color: rgba(10, 10, 18, 0.9);
                border-bottom: 1px solid rgba(201, 168, 76, 0.1);
                border-top-left-radius: 20px;
                border-top-right-radius: 20px;
                border-bottom-left-radius: 0;
                border-bottom-right-radius: 0;
            }
        """)
        preview_bar_layout = QHBoxLayout(preview_bar)
        preview_bar_layout.setContentsMargins(20, 0, 20, 0)

        # Traffic lights
        for color in ["#FF5F57", "#FFBD2E", "#28C840"]:
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 12px; background: transparent; border: none;")
            preview_bar_layout.addWidget(dot)

        preview_bar_layout.addSpacing(12)

        # URL bar mock
        url_bar = QLabel("  preview://designforge.local  ")
        url_bar.setStyleSheet("""
            background-color: rgba(255, 255, 255, 0.05);
            color: rgba(232, 224, 208, 0.3);
            font-size: 11px;
            border-radius: 6px;
            padding: 4px 12px;
            border: none;
        """)
        preview_bar_layout.addWidget(url_bar)
        preview_bar_layout.addStretch()

        preview_label = QLabel("LIVE PREVIEW")
        preview_label.setStyleSheet("""
            color: rgba(201, 168, 76, 0.5);
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 2px;
            background: transparent;
            border: none;
        """)
        preview_bar_layout.addWidget(preview_label)

        right_layout.addWidget(preview_bar)

        # Web view
        self.web_view = QWebEngineView()
        self.web_view.setStyleSheet("border-radius: 0 0 20px 20px; background: #FFFFFF;")

        # Default empty state
        self.web_view.setHtml(self._empty_state_html())

        right_layout.addWidget(self.web_view)

        content_layout.addWidget(left)
        content_layout.addWidget(right, 1)
        root.addWidget(content, 1)

        # ── BOTTOM BAR ───────────────────────────────────────
        bottom = QFrame()
        bottom.setFixedHeight(36)
        bottom.setStyleSheet("""
            QFrame {
                background-color: rgba(8, 8, 15, 0.9);
                border-top: 1px solid rgba(201, 168, 76, 0.08);
            }
        """)
        bottom_layout = QHBoxLayout(bottom)
        bottom_layout.setContentsMargins(28, 0, 28, 0)

        footer_left = QLabel("DesignForge AI  ·  Powered by Groq + Llama 3.3")
        footer_left.setStyleSheet("color: rgba(232, 224, 208, 0.2); font-size: 10px; background: transparent; border: none;")

        footer_right = QLabel("✦  Your ideas, beautifully rendered")
        footer_right.setStyleSheet("color: rgba(201, 168, 76, 0.3); font-size: 10px; background: transparent; border: none;")

        bottom_layout.addWidget(footer_left)
        bottom_layout.addStretch()
        bottom_layout.addWidget(footer_right)

        root.addWidget(bottom)

    def handle_generate(self):
        prompt = self.text_input.toPlainText().strip()
        if not prompt:
            self.status_label.setText("Please describe your UI first")
            return

        self.generate_btn.setText("Generating...")
        self.generate_btn.setEnabled(False)
        self.loading_dots.start()
        self.status_label.setText("")

        self.thread = GeneratorThread(prompt)
        self.thread.finished.connect(self.on_success)
        self.thread.error.connect(self.on_error)
        self.thread.start()

    def on_success(self, html):
        self.web_view.setHtml(html)
        self.loading_dots.stop()
        self.status_label.setText("✓  Design generated successfully")
        self.status_label.setStyleSheet("color: #10B981; font-size: 11px; background: transparent;")
        self.generate_btn.setText("✦  Generate Design")
        self.generate_btn.setEnabled(True)

    def on_error(self, msg):
        self.web_view.setHtml(f"""
            <html><body style='background:#08080F;display:flex;align-items:center;
            justify-content:center;height:100vh;font-family:sans-serif'>
            <div style='text-align:center'>
                <div style='color:#C9A84C;font-size:32px;margin-bottom:16px'>⚠</div>
                <div style='color:#E8E0D0;font-size:16px;margin-bottom:8px'>Generation Failed</div>
                <div style='color:rgba(232,224,208,0.4);font-size:12px'>{msg}</div>
            </div></body></html>
        """)
        self.loading_dots.stop()
        self.status_label.setText("Generation failed — check your API key")
        self.status_label.setStyleSheet("color: #EF4444; font-size: 11px; background: transparent;")
        self.generate_btn.setText("✦  Generate Design")
        self.generate_btn.setEnabled(True)

    def _empty_state_html(self):
        return """
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                background: #08080F;
                display: flex;
                align-items: center;
                justify-content: center;
                height: 100vh;
                font-family: 'Segoe UI', sans-serif;
                overflow: hidden;
            }
            .container {
                text-align: center;
                animation: fadeIn 1s ease;
            }
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(20px); }
                to { opacity: 1; transform: translateY(0); }
            }
            .icon {
                font-size: 48px;
                margin-bottom: 24px;
                display: block;
                animation: pulse 3s ease-in-out infinite;
            }
            @keyframes pulse {
                0%, 100% { opacity: 0.6; transform: scale(1); }
                50% { opacity: 1; transform: scale(1.05); }
            }
            h2 {
                color: rgba(232, 224, 208, 0.7);
                font-size: 22px;
                font-weight: 300;
                letter-spacing: 2px;
                margin-bottom: 12px;
            }
            p {
                color: rgba(232, 224, 208, 0.25);
                font-size: 13px;
                letter-spacing: 1px;
                line-height: 1.8;
            }
            .accent { color: #C9A84C; }
            .grid {
                position: fixed;
                inset: 0;
                background-image:
                    linear-gradient(rgba(201,168,76,0.03) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(201,168,76,0.03) 1px, transparent 1px);
                background-size: 40px 40px;
                pointer-events: none;
            }
            .glow {
                position: fixed;
                width: 400px;
                height: 400px;
                background: radial-gradient(circle, rgba(201,168,76,0.04) 0%, transparent 70%);
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                pointer-events: none;
            }
        </style>
        </head>
        <body>
        <div class="grid"></div>
        <div class="glow"></div>
        <div class="container">
            <span class="icon">✦</span>
            <h2>Your canvas <span class="accent">awaits</span></h2>
            <p>Describe your interface on the left<br>and watch it come to life</p>
        </div>
        </body>
        </html>
        """


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # App-wide dark palette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(8, 8, 15))
    palette.setColor(QPalette.WindowText, QColor(232, 224, 208))
    palette.setColor(QPalette.Base, QColor(14, 14, 24))
    palette.setColor(QPalette.Text, QColor(232, 224, 208))
    palette.setColor(QPalette.Button, QColor(20, 20, 32))
    palette.setColor(QPalette.ButtonText, QColor(232, 224, 208))
    palette.setColor(QPalette.Highlight, QColor(201, 168, 76))
    palette.setColor(QPalette.HighlightedText, QColor(8, 8, 15))
    app.setPalette(palette)

    window = SnapUI()
    window.show()
    sys.exit(app.exec_())
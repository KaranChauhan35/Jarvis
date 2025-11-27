from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget,
    QLineEdit, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QSizePolicy, QFrame
)
from PyQt5.QtGui import QIcon, QMovie, QColor, QTextCharFormat, QFont, QPixmap, QTextBlockFormat
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
import sys
import os

# ---------- PATH FIXES ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

env_vars = dotenv_values(os.path.join(PROJECT_ROOT, ".env"))
Assistantname = env_vars.get("Assistantname")

old_chat_message = ""

TempDirPath = os.path.join(BASE_DIR, "Files")
GraphicsDirPath = os.path.join(BASE_DIR, "Graphics")


def GraphicsDirectoryPath(Filename):
    return os.path.join(GraphicsDirPath, Filename)


def TempDirectoryPath(Filename):
    return os.path.join(TempDirPath, Filename)


# ---------- SAFE FILE READ ----------
def safe_read(path, default=""):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return default


def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    return '\n'.join(non_empty_lines)


def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "what", "who", "where", "when", "why",
                      "which", "whose", "whom", "can you", "what's",
                      "where's", "how's"]

    if any(word + ' ' in new_query for word in question_words):
        if query_words and query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words and query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."

    return new_query.capitalize()


def SetMicrophoneStatus(Command):
    with open(TempDirectoryPath("Mic.data"), "w", encoding='utf-8') as file:
        file.write(Command)


def GetMicrophoneStatus():
    return safe_read(TempDirectoryPath("Mic.data"), "False")


def SetAssistantStatus(Status):
    with open(TempDirectoryPath("Status.data"), "w", encoding='utf-8') as file:
        file.write(Status)


def GetAssistantStatus():
    return safe_read(TempDirectoryPath("Status.data"), "")


def MicButtonInitialed():
    SetMicrophoneStatus("False")


def MicButtonClosed():
    SetMicrophoneStatus("True")


def ShowTextToScreen(Text):
    with open(TempDirectoryPath("Responses.data"), "w", encoding='utf-8') as file:
        file.write(Text)


# ---------- CHAT SECTION ----------
class ChatSection(QWidget):
    def __init__(self):
        super(ChatSection, self).__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 40, 40, 100)

        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)
        layout.addWidget(self.chat_text_edit)

        self.gif_label = QLabel()
        movie = QMovie(GraphicsDirectoryPath('Jarvis.gif'))
        movie.setScaledSize(QSize(480, 270))
        self.gif_label.setMovie(movie)
        movie.start()
        layout.addWidget(self.gif_label)

        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size:16px; margin-right: 195px;")
        self.label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.label)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(150)

    def loadMessages(self):
        global old_chat_message
        messages = safe_read(TempDirectoryPath('Responses.data'), "")

        if messages and messages != old_chat_message:
            self.addMessage(messages, "White")
            old_chat_message = messages

    def SpeechRecogText(self):
        messages = GetAssistantStatus()
        self.label.setText(messages)

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()
        fmt = QTextCharFormat()
        block = QTextBlockFormat()

        fmt.setForeground(QColor(color))
        block.setTopMargin(10)
        block.setLeftMargin(10)

        cursor.setBlockFormat(block)
        cursor.setCharFormat(fmt)
        cursor.insertText(message + "\n")
        self.chat_text_edit.setTextCursor(cursor)


# ---------- INITIAL SCREEN (FULLSCREEN + MIC JUST BELOW ANIMATION) ----------
class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setStyleSheet("background-color: black;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 20)
        main_layout.setSpacing(0)

        # Container for GIF + overlays
        self.container = QWidget(self)
        self.container.setStyleSheet("background-color: black;")
        main_layout.addWidget(self.container)

        # GIF centered and scaled
        self.gif_label = QLabel(self.container)
        self.gif_label.setAlignment(Qt.AlignCenter)

        self.movie = QMovie(GraphicsDirectoryPath('Jarvis.gif'))
        self.gif_label.setMovie(self.movie)
        self.movie.start()

        # Mic button (below orb)
        self.icon_size = 70
        self.icon_label = QLabel(self.container)
        self.icon_label.setFixedSize(self.icon_size, self.icon_size)
        self.icon_label.setPixmap(
            QPixmap(GraphicsDirectoryPath('Mic_on.png')).scaled(
                self.icon_size, self.icon_size,
                Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )
        self.icon_label.setStyleSheet("background: transparent;")

        self.toggled = True
        MicButtonInitialed()
        self.icon_label.mousePressEvent = self.toggle_icon

        # Status label under mic
        self.label = QLabel(self.container)
        self.label.setStyleSheet("color: white; font-size:16px;")
        self.label.setAlignment(Qt.AlignCenter)

        # Timer for status text
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(150)

        self.position_overlays()

    def position_overlays(self):
        """Center GIF, put mic clearly below the animation, keep everything on-screen."""
        w = self.container.width()
        h = self.container.height()
        if w <= 0 or h <= 0:
            return

        # Make GIF fill most of the height but leave room at bottom for mic + text
        gif_height = int(h * 0.7)   # 70% of height for GIF area
        gif_width = w

        self.gif_label.setGeometry(0, 0, gif_width, gif_height)
        self.movie.setScaledSize(self.gif_label.size())

        # Mic is centered horizontally, just below GIF area (not overlapping)
        mic_x = (w - self.icon_size) // 2
        mic_y = gif_height + 5  # 5px gap under animation
        # clamp bottom
        mic_y = min(mic_y, h - self.icon_size - 30)
        self.icon_label.move(mic_x, mic_y)

        # Status label under mic
        self.label.adjustSize()
        text_x = (w - self.label.width()) // 2
        text_y = self.icon_label.y() + self.icon_size + 5
        if text_y + self.label.height() > h:
            text_y = h - self.label.height() - 5
        self.label.move(text_x, max(0, text_y))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.position_overlays()

    def SpeechRecogText(self):
        messages = GetAssistantStatus()
        self.label.setText(messages)
        self.position_overlays()

    def toggle_icon(self, event=None):
        if self.toggled:
            self.icon_label.setPixmap(
                QPixmap(GraphicsDirectoryPath('Mic_off.png')).scaled(
                    self.icon_size, self.icon_size,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation
                )
            )
            MicButtonClosed()
        else:
            self.icon_label.setPixmap(
                QPixmap(GraphicsDirectoryPath('Mic_on.png')).scaled(
                    self.icon_size, self.icon_size,
                    Qt.KeepAspectRatio, Qt.SmoothTransformation
                )
            )
            MicButtonInitialed()

        self.toggled = not self.toggled


# ---------- MESSAGE SCREEN ----------
class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout()
        layout.addWidget(QLabel(""))
        layout.addWidget(ChatSection())
        self.setLayout(layout)
        self.setStyleSheet("background-color: black;")


# ---------- TOP BAR ----------
class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.stacked_widget = stacked_widget
        self.offset = None
        self.initUI()

    def initUI(self):
        layout = QHBoxLayout(self)

        home_button = QPushButton(" Home")
        home_button.setIcon(QIcon(GraphicsDirectoryPath("Home.png")))
        home_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))

        chat_button = QPushButton(" Chat")
        chat_button.setIcon(QIcon(GraphicsDirectoryPath("Chats.png")))
        chat_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))

        close_button = QPushButton()
        close_button.setIcon(QIcon(GraphicsDirectoryPath("Close.png")))
        close_button.clicked.connect(self.closeWindow)

        layout.addWidget(home_button)
        layout.addWidget(chat_button)
        layout.addWidget(close_button)

    def closeWindow(self):
        self.parent().close()

    def mousePressEvent(self, event):
        self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.offset:
            self.parent().move(event.globalPos() - self.offset)


# ---------- MAIN WINDOW ----------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)

        stacked = QStackedWidget()
        stacked.addWidget(InitialScreen())
        stacked.addWidget(MessageScreen())

        self.setCentralWidget(stacked)
        self.setMenuWidget(CustomTopBar(self, stacked))


def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()   # fullscreen / maximized
    sys.exit(app.exec_())


if __name__ == "__main__":
    GraphicalUserInterface()

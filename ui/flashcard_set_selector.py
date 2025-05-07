from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem, QScrollArea, QPushButton, QSplitter, QMessageBox, QFrame
from PySide6.QtCore import Qt
from database import create_connection


class FlashcardSetSelector(QWidget):
    def __init__(self, user_id, start_quiz_callback):
        super().__init__()
        self.setWindowTitle("Flashcard Sets and History")
        self.setFixedSize(1500, 800)
        self.user_id = user_id
        self.start_quiz_callback = start_quiz_callback

        self.splitter = QSplitter()

        self.list_widget = QListWidget()
        self.list_widget.setMinimumHeight(600)
        self.list_widget.setMaximumHeight(1200)
        self.list_widget.itemClicked.connect(self.show_history)
        self.load_sets()

        self.history_scroll_area = QScrollArea()
        self.history_scroll_area.setWidgetResizable(True)
        self.history_container = QWidget()
        self.history_layout = QVBoxLayout(self.history_container)
        self.history_layout.setContentsMargins(10, 10, 10, 10)
        self.history_layout.setSpacing(15)
        self.history_scroll_area.setWidget(self.history_container)

        self.splitter.addWidget(self.list_widget)
        self.splitter.addWidget(self.history_scroll_area)
        self.splitter.setSizes([400, 900])

        self.layout = QVBoxLayout()
        self.layout.addWidget(QLabel("Available Flashcard Sets (Order by Created Date):"))
        self.layout.addWidget(self.splitter)

        self.start_btn = QPushButton("Start Quiz Again")
        self.start_btn.setStyleSheet("""
            padding: 10px 20px; 
            background-color: #007bff; 
            color: white; 
            border-radius: 5px; 
            font-weight: bold;
            margin-top: 15px;
        """)
        self.start_btn.clicked.connect(self.select_set)
        self.layout.addWidget(self.start_btn)

        self.setLayout(self.layout)

    def load_sets(self):
        conn = create_connection()
        if not conn:
            return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM flashcard_sets ORDER BY created_at DESC")
            sets = cursor.fetchall()
            for row in sets:
                item = QListWidgetItem(f"{row[2]}")
                item.setData(256, row[0])  # Store flashcard_set_id in UserRole (256)
                self.list_widget.addItem(item)
        finally:
            cursor.close()
            conn.close()

    def show_history(self, item):
        flashcard_set_id = item.data(256)
        conn = create_connection()
        if not conn:
            QMessageBox.warning(self, "Error", "Failed to connect to the database.")
            return
        try:
            cursor = conn.cursor()
            query = """
                SELECT f.question, ua.selected_option, f.correct_option, ua.is_correct
                FROM user_answers ua
                JOIN flashcards f ON ua.flashcard_id = f.id
                WHERE f.set_id = %s
                ORDER BY ua.id DESC
            """
            cursor.execute(query, (flashcard_set_id,))
            history = cursor.fetchall()
            
            # Clear previous history
            for i in reversed(range(self.history_layout.count())): 
                widget = self.history_layout.itemAt(i).widget()
                if widget is not None:
                    widget.deleteLater()

            # Add Flashcard Set Title
            title_label = QLabel(f"Flashcard Set: {item.text()}")
            title_label.setStyleSheet("font-weight: bold; font-size: 20px; background-color: #f0f0f0; padding: 10px; border-radius: 5px; margin-bottom: 15px;")
            self.history_layout.addWidget(title_label)

            # Add each history item
            for row in history:
                question, selected_option, correct_option, is_correct = row
                status = "✅ Correct" if is_correct == 1 else "❌ Incorrect"
                
                # Create history card
                card_widget = QWidget()
                card_layout = QVBoxLayout(card_widget)
                card_layout.setContentsMargins(15, 15, 15, 15)

                # Question
                question_label = QLabel(f"Q: {question}")
                question_label.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 5px;")
                card_layout.addWidget(question_label)

                # Your Answer and Correct Answer
                answer_label = QLabel(f"Your Answer: {selected_option} | Correct Answer: {correct_option}")
                answer_label.setStyleSheet("font-size: 14px; margin-bottom: 5px;")
                card_layout.addWidget(answer_label)

                # Status
                status_label = QLabel(f"Status: {status}")
                status_label.setStyleSheet(
                    "font-weight: bold; font-size: 14px; color: green;" if is_correct == 1 else 
                    "font-weight: bold; font-size: 14px; color: red;"
                )
                card_layout.addWidget(status_label)

                # Set card style
                card_widget.setStyleSheet("""
                    background-color: #f8f9fa;
                    border: 1px solid #dee2e6;
                    border-radius: 15px;
                    padding: 15px;
                    margin-bottom: 15px;
                """)

                # Add card to history panel
                self.history_layout.addWidget(card_widget)

        finally:
            cursor.close()
            conn.close()

    def select_set(self):
        selected = self.list_widget.currentItem()
        if not selected:
            QMessageBox.warning(self, "Warning", "Please select a flashcard set.")
            return
        
        flashcard_set_id = selected.data(256)  # 256 = Qt.UserRole
        self.start_quiz_callback(flashcard_set_id)

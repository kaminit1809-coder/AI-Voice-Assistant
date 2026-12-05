
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QComboBox,
    QScrollArea,
    QFrame,
)
from PySide6.QtCore import Qt
from config.settings import load_settings


class Sidebar(QWidget):

    def __init__(self):
        super().__init__()

        self.setFixedWidth(280)

        # Main Sidebar Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # App Title
        title = QLabel("🤖  Voice Assistant AI")
        title.setObjectName("sidebarTitle")
        layout.addWidget(title)

        # New Chat Button
        self.new_chat_button = QPushButton("✏️  + New Chat")
        self.new_chat_button.setObjectName("newChatButton")
        layout.addWidget(self.new_chat_button)

        # Chat History Heading
        history_title = QLabel("Your Chats")
        history_title.setObjectName("sectionTitle")
        layout.addWidget(history_title)

        # Search Chats
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search chats...")
        self.search_input.textChanged.connect(self.filter_chats)
        layout.addWidget(self.search_input)

        # Category Filter
        self.category_filter = QComboBox()
        self.category_filter.addItem("All Categories")
        self.category_filter.currentTextChanged.connect(
            self.filter_chats
        )
        layout.addWidget(self.category_filter)

        # Chat History List
        self.chat_list = QListWidget()
        self.chat_list.setMinimumHeight(160)
        self.chat_list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        layout.addWidget(self.chat_list, 1)

        # Tools Toggle Button
        self.tools_toggle_button = QPushButton("🛠  Tools  ▼")
        self.tools_toggle_button.setObjectName("toolsToggle")
        self.tools_toggle_button.clicked.connect(
            self.toggle_tools
        )
        layout.addWidget(self.tools_toggle_button)

        # Scrollable Tools Area
        self.tools_scroll = QScrollArea()
        self.tools_scroll.setWidgetResizable(True)
        self.tools_scroll.setMaximumHeight(340)
        self.tools_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.tools_container = QWidget()
        self.tools_layout = QVBoxLayout(self.tools_container)
        self.tools_layout.setContentsMargins(4, 4, 4, 4)
        self.tools_layout.setSpacing(7)

        self.tools_scroll.setWidget(self.tools_container)
        layout.addWidget(self.tools_scroll)

        # -------------------------
        # CHAT ACTIONS
        # -------------------------
        self.add_section_title("CHAT ACTIONS")

        self.move_chat_button = self.add_tool_button(
            "📂  Move Chat to Folder"
        )

        self.delete_chat_button = self.add_tool_button(
            "🗑️  Delete Selected Chat"
        )

        self.rename_chat_button = self.add_tool_button(
            "✏️  Rename Selected Chat"
        )

        self.pin_chat_button = self.add_tool_button(
            "📌  Pin / Unpin Chat"
        )

        self.archive_chat_button = self.add_tool_button(
            "📦  Archive / Unarchive Chat"
        )

        self.category_button = self.add_tool_button(
            "📂  Change Chat Category"
        )

        self.show_archived_button = self.add_tool_button(
            "📦  Show Archived Chats"
        )

        self.show_archived = False
        self.show_archived_button.clicked.connect(
            self.toggle_archived_view
        )

        # -------------------------
        # DATA MANAGEMENT
        # -------------------------
        self.add_section_title("DATA MANAGEMENT")

        self.export_chat_button = self.add_tool_button(
            "📤  Export Chat"
        )

        self.import_chat_button = self.add_tool_button(
            "📥  Import Chat"
        )

        self.backup_button = self.add_tool_button(
            "💾  Backup All Chats"
        )

        self.restore_button = self.add_tool_button(
            "🔄  Restore All Chats"
        )

        self.statistics_button = self.add_tool_button(
            "📊  Chat Statistics"
        )

        # -------------------------
        # FOLDER MANAGEMENT
        # -------------------------
        self.add_section_title("FOLDER MANAGEMENT")

        self.create_folder_button = self.add_tool_button(
            "📁  Create Custom Folder"
        )

        self.delete_folder_button = self.add_tool_button(
            "🗑️  Delete Custom Folder"
        )

        self.rename_folder_button = self.add_tool_button(
            "✏️  Rename Custom Folder"
        )

        # Initially show Tools
        self.tools_scroll.setVisible(True)

        self.apply_theme()

    # Add section heading inside Tools
    def add_section_title(self, text):
        heading = QLabel(text)
        heading.setObjectName("toolsSectionTitle")
        self.tools_layout.addWidget(heading)

    # Create a Tools button
    def add_tool_button(self, text):
        button = QPushButton(text)
        button.setMinimumHeight(38)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.tools_layout.addWidget(button)
        return button

    # Show / Hide Tools
    def toggle_tools(self):
        visible = self.tools_scroll.isVisible()
        self.tools_scroll.setVisible(not visible)

        if visible:
            self.tools_toggle_button.setText("🛠  Tools  ▶")
        else:
            self.tools_toggle_button.setText("🛠  Tools  ▼")

    # Apply Dark / Light Theme
    def apply_theme(self):
        settings = load_settings()
        theme = settings.get("theme", "Dark")

        if theme == "Light":
            self.setStyleSheet("""
                QWidget {
                    background-color: #f5f5f5;
                    color: #222222;
                    font-size: 13px;
                }

                QLabel#sidebarTitle {
                    background-color: #e5e7eb;
                    color: #111827;
                    font-size: 19px;
                    font-weight: bold;
                    padding: 12px;
                    border-radius: 8px;
                }

                QLabel#sectionTitle {
                    background-color: #e5e7eb;
                    color: #111827;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 7px;
                }

                QLabel#toolsSectionTitle {
                    color: #64748b;
                    font-size: 11px;
                    font-weight: bold;
                    padding: 8px 3px 3px 3px;
                }

                QPushButton {
                    background-color: #e5e7eb;
                    color: #222222;
                    border: 1px solid #d1d5db;
                    padding: 9px;
                    border-radius: 9px;
                    text-align: left;
                }

                QPushButton:hover {
                    background-color: #dbeafe;
                }

                QPushButton#newChatButton {
                    background-color: #6d4aff;
                    color: white;
                    font-weight: bold;
                    padding: 12px;
                    text-align: center;
                }

                QPushButton#newChatButton:hover {
                    background-color: #5b3bd6;
                }

                QPushButton#toolsToggle {
                    font-weight: bold;
                    padding: 12px;
                }

                QLineEdit, QComboBox {
                    background-color: #ffffff;
                    color: #222222;
                    border: 1px solid #d1d5db;
                    padding: 10px;
                    border-radius: 9px;
                }

                QListWidget {
                    background-color: #f5f5f5;
                    color: #222222;
                    border: none;
                    outline: none;
                }

                QListWidget::item {
                    padding: 12px 8px;
                    border-radius: 7px;
                }

                QListWidget::item:hover {
                    background-color: #e5e7eb;
                }

                QListWidget::item:selected {
                    background-color: #dbeafe;
                    color: #111827;
                }

                QScrollArea {
                    border: none;
                    background-color: transparent;
                }
            """)

        else:
            self.setStyleSheet("""
                QWidget {
                    background-color: #1e1e1e;
                    color: #ffffff;
                    font-size: 13px;
                }

                QLabel#sidebarTitle {
                    background-color: #171821;
                    color: #ffffff;
                    font-size: 19px;
                    font-weight: bold;
                    padding: 12px;
                    border-radius: 8px;
                }

                QLabel#sectionTitle {
                    background-color: #171821;
                    color: #ffffff;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 7px;
                }

                QLabel#toolsSectionTitle {
                    color: #9ca3af;
                    font-size: 11px;
                    font-weight: bold;
                    padding: 8px 3px 3px 3px;
                }

                QPushButton {
                    background-color: #272936;
                    color: #ffffff;
                    border: 1px solid #3b3d4b;
                    padding: 9px;
                    border-radius: 9px;
                    text-align: left;
                }

                QPushButton:hover {
                    background-color: #383a4a;
                }

                QPushButton#newChatButton {
                    background-color: #6d4aff;
                    color: white;
                    font-weight: bold;
                    padding: 12px;
                    text-align: center;
                    border: none;
                }

                QPushButton#newChatButton:hover {
                    background-color: #5b3bd6;
                }

                QPushButton#toolsToggle {
                    font-weight: bold;
                    padding: 12px;
                }

                QLineEdit, QComboBox {
                    background-color: #272936;
                    color: #ffffff;
                    border: 1px solid #3b3d4b;
                    padding: 10px;
                    border-radius: 9px;
                }

                QListWidget {
                    background-color: #1e1e1e;
                    color: #ffffff;
                    border: none;
                    outline: none;
                }

                QListWidget::item {
                    padding: 12px 8px;
                    border-radius: 7px;
                }

                QListWidget::item:hover {
                    background-color: #272936;
                }

                QListWidget::item:selected {
                    background-color: #343541;
                    color: #ffffff;
                }

                QScrollArea {
                    border: none;
                    background-color: transparent;
                }

                QScrollBar:vertical {
                    background: #1e1e1e;
                    width: 7px;
                    margin: 0px;
                }

                QScrollBar::handle:vertical {
                    background: #555766;
                    border-radius: 3px;
                    min-height: 25px;
                }

                QScrollBar::add-line:vertical,
                QScrollBar::sub-line:vertical {
                    height: 0px;
                }
            """)

    # Refresh Chat List
    def refresh_chat_list(self, conversation_manager):
        self.conversation_manager = conversation_manager

        # Refresh category dropdown
        selected_category = self.category_filter.currentText()

        self.category_filter.blockSignals(True)
        self.category_filter.clear()
        self.category_filter.addItem("All Categories")

        for folder in conversation_manager.get_folders():
            self.category_filter.addItem(folder)

        if selected_category:
            self.category_filter.setCurrentText(selected_category)

        self.category_filter.blockSignals(False)

        self.chat_list.clear()

        all_chats = conversation_manager.get_all_chats()

        if self.show_archived:
            chats = [
                chat for chat in all_chats
                if chat.get("archived", False)
            ]
        else:
            chats = [
                chat for chat in all_chats
                if not chat.get("archived", False)
            ]

        # Newest chats first
        chats = list(reversed(chats))

        # Pinned chats first
        chats.sort(
            key=lambda chat: chat.get("pinned", False),
            reverse=True
        )

        for chat in chats:
            title = chat.get("title", "New Chat")
            category = chat.get("category", "Personal")

            display_title = f"[{category}] {title}"

            if chat.get("pinned", False):
                display_title = "📌 " + display_title

            item = QListWidgetItem(display_title)
            item.setData(
                Qt.ItemDataRole.UserRole,
                chat["id"]
            )
            self.chat_list.addItem(item)

        self.filter_chats()

    # Toggle Active / Archived Chats
    def toggle_archived_view(self):
        self.show_archived = not self.show_archived

        if self.show_archived:
            self.show_archived_button.setText(
                "↩️  Show Active Chats"
            )
        else:
            self.show_archived_button.setText(
                "📦  Show Archived Chats"
            )

        if hasattr(self, "conversation_manager"):
            self.refresh_chat_list(self.conversation_manager)

    # Search and Filter Chats
    def filter_chats(self, text=""):
        if not hasattr(self, "conversation_manager"):
            return

        search_text = self.search_input.text().strip().casefold()
        selected_category = self.category_filter.currentText()

        for index in range(self.chat_list.count()):
            item = self.chat_list.item(index)
            chat_id = item.data(Qt.ItemDataRole.UserRole)

            chat = self.conversation_manager.conversations.get(
                chat_id, {}
            )

            category = chat.get("category", "Personal")

            category_matches = (
                selected_category == "All Categories"
                or category == selected_category
            )

            title_matches = (
                search_text in item.text().casefold()
            )

            messages = self.conversation_manager.get_messages(
                chat_id
            )

            message_matches = any(
                search_text in str(
                    message.get("content", "")
                ).casefold()
                for message in messages
            )

            search_matches = (
                not search_text
                or title_matches
                or message_matches
            )

            item.setHidden(
                not (category_matches and search_matches)
            )

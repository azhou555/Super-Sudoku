from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTextEdit, QTabWidget,
                             QWidget, QMessageBox, QCheckBox, QComboBox,
                             QGroupBox, QRadioButton)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from config import config
from api_service import api_service

class SettingsDialog(QDialog):
    """Settings dialog for configuring API keys and other preferences"""
    
    def __init__(self, parent=None, theme_manager=None):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.setWindowTitle("Super Sudoku Settings")
        self.setModal(True)
        self.setFixedSize(550, 500)
        self.setup_ui()
        self.load_current_settings()
        self.apply_theme()
        
        # Connect tab change to update button text
        self.tab_widget.currentChanged.connect(self.update_save_button_text)
        self.update_save_button_text()
    
    def setup_ui(self):
        """Set up the user interface"""
        layout = QVBoxLayout()
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        
        # API Configuration tab
        api_tab = self.create_api_tab()
        self.tab_widget.addTab(api_tab, "API Configuration")
        
        # Appearance tab
        appearance_tab = self.create_appearance_tab()
        self.tab_widget.addTab(appearance_tab, "Appearance")
        
        # About tab
        about_tab = self.create_about_tab()
        self.tab_widget.addTab(about_tab, "About")
        
        layout.addWidget(self.tab_widget)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.test_button = QPushButton("Test API Key")
        self.test_button.clicked.connect(self.test_api_key)
        button_layout.addWidget(self.test_button)
        
        button_layout.addStretch()
        
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.save_settings)
        self.save_button.setDefault(True)
        button_layout.addWidget(self.save_button)
        
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def create_api_tab(self):
        """Create the API configuration tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Connection Mode
        mode_group = QGroupBox("Connection Mode")
        mode_layout = QVBoxLayout()
        
        self.api_mode_radio = QRadioButton("API Mode (Connect to Flask backend)")
        self.local_mode_radio = QRadioButton("Local Mode (Standalone operation)")
        
        mode_layout.addWidget(self.api_mode_radio)
        mode_layout.addWidget(self.local_mode_radio)
        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)
        
        # API Configuration
        api_group = QGroupBox("API Configuration")
        api_layout = QVBoxLayout()
        
        # API URL input
        api_url_label = QLabel("Flask API URL:")
        api_layout.addWidget(api_url_label)
        
        self.api_url_input = QLineEdit()
        self.api_url_input.setPlaceholderText("http://localhost:5000/api")
        api_layout.addWidget(self.api_url_input)
        
        # API Test button
        self.test_connection_button = QPushButton("Test API Connection")
        self.test_connection_button.clicked.connect(self.test_api_connection)
        api_layout.addWidget(self.test_connection_button)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        # OpenAI Configuration
        openai_group = QGroupBox("OpenAI Configuration (Local Mode)")
        openai_layout = QVBoxLayout()
        
        # Description
        desc = QLabel(
            "For local AI features, provide your OpenAI API key.\n"
            "Get one from: https://platform.openai.com/api-keys"
        )
        desc.setWordWrap(True)
        desc.setObjectName("api_desc")
        openai_layout.addWidget(desc)
        
        # API Key input
        api_key_label = QLabel("OpenAI API Key:")
        openai_layout.addWidget(api_key_label)
        
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("sk-...")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        openai_layout.addWidget(self.api_key_input)
        
        openai_group.setLayout(openai_layout)
        layout.addWidget(openai_group)
        
        # Connect radio button changes to enable/disable groups
        self.api_mode_radio.toggled.connect(self.on_mode_changed)
        self.local_mode_radio.toggled.connect(self.on_mode_changed)
        
        # Show/Hide API key checkbox
        self.show_key_checkbox = QCheckBox("Show API key")
        self.show_key_checkbox.toggled.connect(self.toggle_key_visibility)
        layout.addWidget(self.show_key_checkbox)
        
        # Status info
        self.status_label = QLabel()
        self.status_label.setStyleSheet("margin-top: 10px;")
        layout.addWidget(self.status_label)
        
        # Info box
        info_text = (
            "Note: Your API key is stored securely on your local machine and is never "
            "shared with anyone except OpenAI's servers for processing your requests."
        )
        info_label = QLabel(info_text)
        info_label.setWordWrap(True)
        info_label.setObjectName("api_info")
        layout.addWidget(info_label)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_appearance_tab(self):
        """Create the appearance tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Theme selection
        theme_label = QLabel("Theme:")
        theme_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        if self.theme_manager:
            themes = self.theme_manager.get_available_themes()
            for theme_key, theme_name in themes.items():
                self.theme_combo.addItem(theme_name, theme_key)
            # Connect to preview theme changes
            self.theme_combo.currentTextChanged.connect(self.preview_theme)
        layout.addWidget(self.theme_combo)
        
        # Theme description
        theme_desc = QLabel("Choose a color scheme for the application interface.")
        theme_desc.setWordWrap(True)
        theme_desc.setObjectName("theme_desc")
        layout.addWidget(theme_desc)
        
        # Theme preview info
        preview_info = QLabel("""
<b>Theme Features:</b><br>
• Changes background colors<br>
• Updates cell and text colors<br>
• Adjusts success/error overlay colors<br>
• Modifies AI chat interface colors<br>
• Updates button and input field styling
        """)
        preview_info.setWordWrap(True)
        preview_info.setObjectName("preview_info")
        layout.addWidget(preview_info)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_about_tab(self):
        """Create the about tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Super Sudoku")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Version info
        version_label = QLabel("Version 1.0.0")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setObjectName("version_label")
        layout.addWidget(version_label)
        
        # Description
        about_text = QTextEdit()
        about_text.setReadOnly(True)
        about_text.setMaximumHeight(200)
        about_text.setHtml("""
        <p><b>Super Sudoku</b> is an advanced Sudoku puzzle game featuring an AI assistant named Arlo.</p>
        
        <p><b>Features:</b></p>
        <ul>
        <li>Multiple difficulty levels</li>
        <li>Classic and Autocheck game modes</li>
        <li>AI-powered hints and assistance</li>
        <li>Intuitive keyboard and mouse controls</li>
        <li>Beautiful, responsive interface</li>
        </ul>
        
        <p><b>AI Assistant:</b> Arlo uses advanced reasoning to provide helpful hints and explanations 
        based on standard Sudoku solving techniques.</p>
        """)
        layout.addWidget(about_text)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def toggle_key_visibility(self, show):
        """Toggle API key visibility"""
        if show:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
    
    def load_current_settings(self):
        """Load current settings into the dialog"""
        # Load API configuration
        api_mode = config.get_api_mode()
        if api_mode:
            self.api_mode_radio.setChecked(True)
        else:
            self.local_mode_radio.setChecked(True)
        
        # Load API URL
        api_url = config.get_api_base_url()
        self.api_url_input.setText(api_url)
        
        # Load OpenAI API key
        api_key = config.get_openai_api_key()
        if api_key:
            self.api_key_input.setText(api_key)
            self.status_label.setText("✓ API key configured")
            self.status_label.setStyleSheet("color: green; margin-top: 10px;")
        else:
            self.status_label.setText("⚠ No API key configured - AI features disabled")
            self.status_label.setStyleSheet("color: orange; margin-top: 10px;")
        
        # Update UI based on mode
        self.on_mode_changed()
        
        # Load theme setting
        if self.theme_manager and hasattr(self, 'theme_combo'):
            current_theme = self.theme_manager.get_current_theme_name()
            for i in range(self.theme_combo.count()):
                if self.theme_combo.itemData(i) == current_theme:
                    self.theme_combo.setCurrentIndex(i)
                    break
    
    def test_api_key(self):
        """Test the API key validity"""
        api_key = self.api_key_input.text().strip()
        if not api_key:
            QMessageBox.warning(self, "Test API Key", "Please enter an API key first.")
            return
        
        # Simple validation - check format
        if not api_key.startswith('sk-') or len(api_key) < 20:
            QMessageBox.warning(
                self, "Test API Key", 
                "API key format appears invalid. OpenAI API keys typically start with 'sk-' and are longer."
            )
            return
        
        # For now, just show a success message
        # In a real implementation, you might want to make a test API call
        QMessageBox.information(
            self, "Test API Key", 
            "API key format looks valid. The key will be tested when you use AI features."
        )
    
    def save_settings(self):
        """Save settings for the current tab only"""
        current_tab_index = self.tab_widget.currentIndex()
        
        if current_tab_index == 0:  # API Configuration tab
            self.save_api_settings()
        elif current_tab_index == 1:  # Appearance tab
            self.save_appearance_settings()
        else:  # About tab (index 2) has no settings to save
            self.accept()  # Just close dialog
    
    def save_api_settings(self):
        """Save API configuration settings"""
        # Save connection mode
        api_mode = self.api_mode_radio.isChecked()
        config.set_api_mode(api_mode)
        
        # Save API URL
        api_url = self.api_url_input.text().strip()
        if api_url:
            config.set_api_base_url(api_url)
            # Update the API service URL
            api_service.base_url = api_url
        
        # Save OpenAI API key
        api_key = self.api_key_input.text().strip()
        if api_key:
            if not api_key.startswith('sk-'):
                reply = QMessageBox.question(
                    self, "Save API Settings",
                    "The API key doesn't appear to follow OpenAI's format (starting with 'sk-'). "
                    "Are you sure you want to save it?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.No:
                    return
            
            config.set_openai_api_key(api_key)
        else:
            # Clear the API key
            config.set_openai_api_key("")
        
        QMessageBox.information(self, "API Settings Saved", "Settings have been saved successfully!")
        self.accept()  # Close dialog after successful save
    
    def save_appearance_settings(self):
        """Save appearance settings"""
        if self.theme_manager and hasattr(self, 'theme_combo'):
            selected_theme = self.theme_combo.currentData()
            if selected_theme:
                self.theme_manager.set_theme(selected_theme)
                QMessageBox.information(self, "Appearance Settings Saved", 
                                      f"Theme has been changed to {self.theme_combo.currentText()}!")
            else:
                QMessageBox.information(self, "Appearance Settings", "No theme changes to save.")
        
        self.accept()  # Close dialog after successful save
    
    def preview_theme(self):
        """Preview theme change in dialog"""
        if not self.theme_manager or not hasattr(self, 'theme_combo'):
            return
        
        selected_theme = self.theme_combo.currentData()
        if selected_theme:
            # Temporarily change theme for preview
            old_theme = self.theme_manager.get_current_theme_name()
            self.theme_manager._current_theme = self.theme_manager.THEMES[selected_theme] if hasattr(self.theme_manager, 'THEMES') else None
            if not self.theme_manager._current_theme:
                from themes import THEMES
                self.theme_manager._current_theme = THEMES[selected_theme]
            
            # Apply the theme to this dialog
            self.apply_theme()
    
    def update_save_button_text(self):
        """Update save button text based on current tab"""
        current_tab_index = self.tab_widget.currentIndex()
        
        if current_tab_index == 0:  # API Configuration tab
            self.save_button.setText("Save API Settings")
            self.test_button.setVisible(True)
        elif current_tab_index == 1:  # Appearance tab  
            self.save_button.setText("Save Theme")
            self.test_button.setVisible(False)
        else:  # About tab
            self.save_button.setText("Close")
            self.test_button.setVisible(False)
    
    def on_mode_changed(self):
        """Handle mode selection changes"""
        api_mode = self.api_mode_radio.isChecked()
        
        # Enable/disable API configuration based on mode
        self.api_url_input.setEnabled(api_mode)
        self.test_connection_button.setEnabled(api_mode)
        
        # Enable/disable OpenAI configuration based on mode
        self.api_key_input.setEnabled(not api_mode or True)  # Allow both modes to configure
    
    def test_api_connection(self):
        """Test connection to Flask API"""
        api_url = self.api_url_input.text().strip()
        if not api_url:
            QMessageBox.warning(self, "Test Connection", "Please enter an API URL first.")
            return
        
        # Temporarily update API service URL for testing
        old_url = api_service.base_url
        api_service.base_url = api_url
        
        # Test the connection
        self.test_connection_button.setText("Testing...")
        self.test_connection_button.setEnabled(False)
        
        if api_service.test_connection():
            ai_status = "with AI features" if api_service.is_ai_available() else "without AI features"
            QMessageBox.information(
                self, "Connection Test", 
                f"✓ Successfully connected to Flask API {ai_status}!"
            )
        else:
            QMessageBox.warning(
                self, "Connection Test", 
                "✗ Failed to connect to Flask API. Please check:\n\n"
                "• API URL is correct\n"
                "• Flask API is running\n"
                "• No firewall blocking connection"
            )
        
        # Restore original URL and button state
        api_service.base_url = old_url
        self.test_connection_button.setText("Test API Connection")
        self.test_connection_button.setEnabled(True)
    
    def apply_theme(self):
        """Apply current theme to dialog"""
        if not self.theme_manager:
            return
            
        theme = self.theme_manager.get_current_theme()
        
        # Apply dialog styling
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {theme.dialog_background};
                color: {theme.dialog_text};
            }}
            QLabel {{
                color: {theme.dialog_text};
            }}
            QPushButton {{
                background-color: {theme.button_background};
                color: {theme.button_text};
                border: 1px solid {theme.input_border};
                padding: 8px 16px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background-color: {theme.button_hover};
            }}
            QPushButton:default {{
                border: 2px solid {theme.ai_status_success};
            }}
            QLineEdit {{
                background-color: {theme.input_background};
                color: {theme.input_text};
                border: 1px solid {theme.input_border};
                padding: 5px;
                border-radius: 3px;
            }}
            QTextEdit {{
                background-color: {theme.input_background};
                color: {theme.input_text};
                border: 1px solid {theme.input_border};
                border-radius: 3px;
            }}
            QComboBox {{
                background-color: {theme.input_background};
                color: {theme.input_text};
                border: 1px solid {theme.input_border};
                padding: 8px 12px;
                border-radius: 3px;
                min-height: 20px;
            }}
            QComboBox::drop-down {{
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left: 1px solid {theme.input_border};
                background-color: {theme.button_background};
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid {theme.input_text};
                width: 0px;
                height: 0px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {theme.input_background};
                color: {theme.input_text};
                border: 1px solid {theme.input_border};
                selection-background-color: {theme.cell_selected};
                selection-color: {theme.text_selected};
                outline: none;
            }}
            QComboBox QAbstractItemView::item {{
                padding: 8px;
                border: none;
            }}
            QComboBox QAbstractItemView::item:selected {{
                background-color: {theme.cell_selected};
                color: {theme.text_selected};
            }}
            QComboBox QAbstractItemView::item:hover {{
                background-color: {theme.button_hover};
                color: {theme.button_text};
            }}
            QTabWidget::pane {{
                background-color: {theme.dialog_background};
                border: 1px solid {theme.input_border};
            }}
            QTabBar::tab {{
                background-color: {theme.button_background};
                color: {theme.button_text};
                padding: 8px 16px;
                border: 1px solid {theme.input_border};
                border-bottom: none;
            }}
            QTabBar::tab:selected {{
                background-color: {theme.dialog_background};
                border-bottom: 1px solid {theme.dialog_background};
            }}
            QLabel#theme_desc {{
                color: {theme.ai_status_normal};
                margin-bottom: 20px;
            }}
            QLabel#preview_info {{
                background-color: {theme.input_background};
                color: {theme.input_text};
                padding: 10px;
                border-radius: 5px;
                border: 1px solid {theme.input_border};
                margin-top: 10px;
            }}
            QLabel#api_desc {{
                color: {theme.ai_status_normal};
                margin-bottom: 10px;
            }}
            QLabel#version_label {{
                color: {theme.ai_status_normal};
                margin-bottom: 20px;
            }}
            QLabel#api_info {{
                background-color: {theme.cell_selected};
                color: {theme.text_selected};
                padding: 10px;
                border-radius: 5px;
                border: 1px solid {theme.input_border};
                margin-top: 10px;
            }}
        """)
    
    @staticmethod
    def show_settings(parent=None):
        """Show the settings dialog"""
        dialog = SettingsDialog(parent)
        return dialog.exec()
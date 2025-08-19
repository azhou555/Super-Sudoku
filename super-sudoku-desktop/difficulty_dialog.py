from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QSlider, QLineEdit, QTextEdit, QGroupBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QDoubleValidator

class DifficultyDialog(QDialog):
    """Custom difficulty selection dialog"""
    
    def __init__(self, parent=None, theme_manager=None):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.selected_difficulty = 0.5  # Default to medium
        self.setWindowTitle("Custom Difficulty")
        self.setModal(True)
        self.setFixedSize(450, 400)
        self.setup_ui()
        self.apply_theme()
    
    def setup_ui(self):
        """Set up the user interface"""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Custom Difficulty Generator")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Difficulty slider group
        slider_group = QGroupBox("Difficulty Level")
        slider_layout = QVBoxLayout()
        
        # Difficulty explanation
        explanation = QLabel(
            "Choose how many clues to start with. Lower values = fewer clues = harder puzzle."
        )
        explanation.setWordWrap(True)
        explanation.setObjectName("explanation_text")
        slider_layout.addWidget(explanation)
        
        # Slider with labels
        slider_container = QVBoxLayout()
        
        # Labels for difficulty levels
        labels_layout = QHBoxLayout()
        labels_layout.addWidget(QLabel("Extreme\n(15-20 clues)"))
        labels_layout.addStretch()
        labels_layout.addWidget(QLabel("Hard\n(25-30 clues)"))
        labels_layout.addStretch() 
        labels_layout.addWidget(QLabel("Medium\n(30-35 clues)"))
        labels_layout.addStretch()
        labels_layout.addWidget(QLabel("Easy\n(40-50 clues)"))
        
        # Difficulty slider
        self.difficulty_slider = QSlider(Qt.Orientation.Horizontal)
        self.difficulty_slider.setRange(1, 9)  # 0.1 to 0.9 in increments of 0.1
        self.difficulty_slider.setValue(5)  # Default to 0.5 (medium)
        self.difficulty_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.difficulty_slider.setTickInterval(1)
        self.difficulty_slider.valueChanged.connect(self.update_difficulty_info)
        
        slider_container.addLayout(labels_layout)
        slider_container.addWidget(self.difficulty_slider)
        slider_layout.addLayout(slider_container)
        
        # Current difficulty display
        difficulty_info_layout = QHBoxLayout()
        difficulty_info_layout.addWidget(QLabel("Selected difficulty:"))
        self.difficulty_value_label = QLabel("0.5 (Medium)")
        self.difficulty_value_label.setObjectName("difficulty_value")
        difficulty_info_layout.addWidget(self.difficulty_value_label)
        difficulty_info_layout.addStretch()
        slider_layout.addLayout(difficulty_info_layout)
        
        slider_group.setLayout(slider_layout)
        layout.addWidget(slider_group)
        
        # Advanced options group
        advanced_group = QGroupBox("Advanced Options")
        advanced_layout = QVBoxLayout()
        
        # Precise difficulty input
        precise_layout = QHBoxLayout()
        precise_layout.addWidget(QLabel("Precise difficulty (0.0 - 1.0):"))
        self.precise_input = QLineEdit()
        self.precise_input.setText("0.5")
        self.precise_input.setMaximumWidth(100)
        
        # Set up validator for decimal values between 0.0 and 1.0
        validator = QDoubleValidator(0.0, 1.0, 10)  # 10 decimal places max
        validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.precise_input.setValidator(validator)
        self.precise_input.textChanged.connect(self.sync_text_to_slider)
        
        precise_layout.addWidget(self.precise_input)
        precise_layout.addStretch()
        advanced_layout.addLayout(precise_layout)
        
        # Difficulty guide
        guide_text = QTextEdit()
        guide_text.setReadOnly(True)
        guide_text.setMaximumHeight(100)
        guide_text.setHtml("""
        <b>Difficulty Guide:</b><br>
        • Lower values have more clues and are easier
        • Higher values have fewer clues and are harder
        """)
        guide_text.setObjectName("guide_text")
        advanced_layout.addWidget(guide_text)
        
        advanced_group.setLayout(advanced_layout)
        layout.addWidget(advanced_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        generate_button = QPushButton("Generate Puzzle")
        generate_button.clicked.connect(self.accept)
        generate_button.setDefault(True)
        button_layout.addWidget(generate_button)
        
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def update_difficulty_info(self, value):
        """Update difficulty information when slider changes"""
        difficulty = value / 10.0
        self.selected_difficulty = difficulty
        
        # Update label
        if difficulty <= 0.2:
            level = "Extreme"
        elif difficulty <= 0.4:
            level = "Hard"
        elif difficulty <= 0.6:
            level = "Medium"
        else:
            level = "Easy"
            
        self.difficulty_value_label.setText(f"{difficulty} ({level})")
        
        # Sync with text input
        self.precise_input.blockSignals(True)
        self.precise_input.setText(str(difficulty))
        self.precise_input.blockSignals(False)
    
    def sync_text_to_slider(self, text):
        """Sync text input changes to slider"""
        try:
            value = float(text) if text else 0.5
            # Clamp value between 0.0 and 1.0
            value = max(0.0, min(1.0, value))
            # Convert to slider scale (1-9)
            slider_value = max(1, min(9, round(value * 9)))
            
            self.difficulty_slider.blockSignals(True)
            self.difficulty_slider.setValue(slider_value)
            self.difficulty_slider.blockSignals(False)
            
            # Update selected difficulty
            self.selected_difficulty = value
            # Update label directly since slider won't emit signal
            self.update_difficulty_label(value)
        except (ValueError, TypeError):
            pass  # Ignore invalid input
    
    def update_difficulty_label(self, difficulty):
        """Update just the difficulty label without changing other controls"""
        if difficulty <= 0.2:
            level = "Extreme"
        elif difficulty <= 0.4:
            level = "Hard"
        elif difficulty <= 0.6:
            level = "Medium"
        else:
            level = "Easy"
            
        self.difficulty_value_label.setText(f"{difficulty} ({level})")
    
    def get_difficulty(self):
        """Get the selected difficulty value"""
        # Try to get value from text input first (most precise)
        try:
            text_value = float(self.precise_input.text())
            if 0.0 <= text_value <= 1.0:
                return text_value
        except (ValueError, TypeError):
            pass
        
        # Fall back to selected difficulty from slider
        return self.selected_difficulty
    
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
            QLabel#explanation_text {{
                color: {theme.ai_status_normal};
                font-style: italic;
                margin: 10px 0px;
            }}
            QLabel#difficulty_value {{
                color: {theme.ai_status_success};
                font-weight: bold;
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
            QTextEdit#guide_text {{
                background-color: {theme.cell_selected};
                color: {theme.text_selected};
                border: 1px solid {theme.input_border};
            }}
            QGroupBox {{
                color: {theme.dialog_text};
                border: 1px solid {theme.input_border};
                border-radius: 5px;
                margin: 10px 0px;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                color: {theme.ai_status_success};
                font-weight: bold;
                padding: 0px 10px;
            }}
            QSlider::groove:horizontal {{
                border: 1px solid {theme.input_border};
                height: 6px;
                background: {theme.input_background};
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                background: {theme.ai_status_success};
                border: 1px solid {theme.input_border};
                width: 16px;
                height: 16px;
                margin: -6px 0px;
                border-radius: 8px;
            }}
            QSlider::handle:horizontal:hover {{
                background: {theme.button_hover};
            }}
        """)
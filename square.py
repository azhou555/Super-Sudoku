from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

class Cell (QWidget):
    cellSelected = pyqtSignal(int, int)
    cellRightClicked = pyqtSignal(int, int)
    
    def __init__(self, num, row=0, col=0, is_given=True, theme_manager=None):
        super().__init__()
        self.selected = False
        self.row = row
        self.col = col
        self.value = num
        self.is_given = is_given and num != 0  # Given numbers are pre-filled
        self.has_error = False
        self.is_highlighted = False  # For number highlighting
        self.is_hint = False  # For AI hint cells
        self.theme_manager = theme_manager
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.label = QLabel(str(num) if num != 0 else "")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Set font and styling
        font = QFont("Arial", 16, QFont.Weight.Bold)
        self.label.setFont(font)
        
        layout.addWidget(self.label)
        self.setLayout(layout)
        
        self.setFixedSize(55, 55)
        self.update_style()
    
    def setFixedSize(self, width, height):
        """Override to update font size based on cell size"""
        super().setFixedSize(width, height)
        # Adjust font size based on cell size
        font_size = max(12, min(width // 3, height // 3))
        font = QFont("Arial", font_size, QFont.Weight.Bold)
        self.label.setFont(font)
    
    def get_border_style(self):
        """Get border style based on position in 3x3 grid"""
        # Get theme colors
        if self.theme_manager:
            theme = self.theme_manager.get_current_theme()
            thick_color = theme.border_thick
            thin_color = theme.border_thin
        else:
            thick_color = "#333"
            thin_color = "#333"
        
        # Thick borders for outer edges of 3x3 boxes
        top = f"2px solid {thick_color}" if self.row % 3 == 0 else f"0.5px solid {thin_color}"
        bottom = f"2px solid {thick_color}" if self.row % 3 == 2 else f"0.5px solid {thin_color}" 
        left = f"2px solid {thick_color}" if self.col % 3 == 0 else f"0.5px solid {thin_color}"
        right = f"2px solid {thick_color}" if self.col % 3 == 2 else f"0.5px solid {thin_color}"
        
        return f"border-top: {top}; border-bottom: {bottom}; border-left: {left}; border-right: {right};"
    
    def update_style(self):
        """Update cell styling"""
        border_style = self.get_border_style()
        
        # Get theme colors
        if self.theme_manager:
            theme = self.theme_manager.get_current_theme()
        else:
            # Fallback to default colors if no theme manager
            from themes import THEMES
            theme = THEMES['classic']
        
        # Determine colors based on state
        if self.has_error:
            bg_color = theme.cell_error
            text_color = theme.text_error
        elif self.selected:
            bg_color = theme.cell_selected
            text_color = theme.text_selected
        elif self.is_highlighted:
            bg_color = theme.cell_highlighted
            text_color = theme.text_highlighted
        elif self.is_hint:
            bg_color = theme.cell_hint
            text_color = theme.text_hint
        else:
            bg_color = theme.cell_normal
            text_color = theme.text_given if self.is_given else theme.text_user
        
        style = f"""
            QWidget {{
                {border_style}
                background-color: {bg_color};
            }}
            QLabel {{
                color: {text_color};
                font-weight: {'bold' if (self.is_given or self.is_hint) else 'normal'};
            }}
        """
        self.setStyleSheet(style)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.cellSelected.emit(self.row, self.col)
        elif event.button() == Qt.MouseButton.RightButton:
            # Emit right-click signal for erasing
            self.cellRightClicked.emit(self.row, self.col)
    
    def set_selected(self, selected):
        self.selected = selected
        self.update_style()
    
    def set_value(self, value, is_user_input=True):
        self.value = value
        if is_user_input:
            self.is_given = False
        self.label.setText(str(value) if value != 0 else "")
        self.update_style()
    
    def set_error(self, has_error):
        """Set error state for the cell"""
        self.has_error = has_error
        self.update_style()
    
    def set_highlighted(self, highlighted):
        """Set number highlighting state"""
        self.is_highlighted = highlighted
        self.update_style()
    
    def set_hint(self, is_hint):
        """Set hint state for the cell"""
        self.is_hint = is_hint
        self.update_style()
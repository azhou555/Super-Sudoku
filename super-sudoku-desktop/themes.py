"""
Theme system for Super Sudoku
Defines color schemes and provides theme management functionality
"""

from dataclasses import dataclass
from typing import Dict, Any
import json
import os

@dataclass
class ThemeColors:
    """Color scheme for a theme"""
    # Main background
    main_background: str
    widget_background: str
    
    # Cell colors
    cell_normal: str
    cell_selected: str
    cell_highlighted: str
    cell_hint: str
    cell_error: str
    
    # Text colors
    text_given: str      # Pre-filled numbers
    text_user: str       # User-entered numbers
    text_selected: str   # Selected cell text
    text_highlighted: str # Highlighted number text
    text_hint: str       # AI hint text
    text_error: str      # Error text
    
    # Border colors
    border_thick: str    # 3x3 box borders
    border_thin: str     # Cell borders
    
    # Overlay colors (with alpha in code)
    success_overlay: tuple # RGB tuple
    error_overlay: tuple   # RGB tuple
    success_text: tuple    # RGB tuple
    error_text: tuple      # RGB tuple
    
    # AI/Chat colors
    ai_label: str
    ai_status_normal: str
    ai_status_error: str
    ai_status_success: str
    ai_status_warning: str
    
    # UI element colors
    button_background: str
    button_text: str
    button_hover: str
    input_background: str
    input_text: str
    input_border: str
    
    # Menu and dialog colors
    dialog_background: str
    dialog_text: str
    menu_background: str
    menu_text: str

# Theme definitions
THEMES = {
    "classic": ThemeColors(
        # Main backgrounds
        main_background="#f0f0f0",
        widget_background="#f0f0f0",
        
        # Cell colors
        cell_normal="white",
        cell_selected="#E3F2FD",
        cell_highlighted="#FFF3E0", 
        cell_hint="#E8F5E8",  # Light green - classic theme
        cell_error="#FFEBEE",
        
        # Text colors
        text_given="#1976D2",
        text_user="#424242",
        text_selected="#1976D2",
        text_highlighted="#F57C00",
        text_hint="#2E7D32",
        text_error="#D32F2F",
        
        # Border colors
        border_thick="#555",  # Medium gray for classic theme
        border_thin="#999",
        
        # Overlay colors
        success_overlay=(46, 125, 50),
        error_overlay=(198, 40, 40),
        success_text=(46, 125, 50),
        error_text=(198, 40, 40),
        
        # AI/Chat colors
        ai_label="#333",
        ai_status_normal="gray",
        ai_status_error="red",
        ai_status_success="green",
        ai_status_warning="orange",
        
        # UI elements
        button_background="#e0e0e0",
        button_text="#333",
        button_hover="#d0d0d0",
        input_background="white",
        input_text="#333",
        input_border="#ccc",
        
        # Menu and dialog colors
        dialog_background="white",
        dialog_text="#333",
        menu_background="#f5f5f5",
        menu_text="#333",
    ),
    
    "dark": ThemeColors(
        # Main backgrounds
        main_background="#2b2b2b",
        widget_background="#2b2b2b",
        
        # Cell colors
        cell_normal="#3c3c3c",
        cell_selected="#1e3a5f",
        cell_highlighted="#4a3728",
        cell_hint="#4a2d4a",  # Purple - distinct in dark theme
        cell_error="#4a2828",
        
        # Text colors
        text_given="#64b5f6",
        text_user="#e0e0e0",
        text_selected="#90caf9",
        text_highlighted="#ffb74d",
        text_hint="#ce93d8",  # Light purple to match hint cell
        text_error="#f48fb1",
        
        # Border colors
        border_thick="#888",  # Light gray for dark theme contrast
        border_thin="#666",
        
        # Overlay colors
        success_overlay=(76, 175, 80),
        error_overlay=(244, 67, 54),
        success_text=(76, 175, 80),
        error_text=(244, 67, 54),
        
        # AI/Chat colors
        ai_label="#e0e0e0",
        ai_status_normal="#bbb",
        ai_status_error="#f48fb1",
        ai_status_success="#81c784",
        ai_status_warning="#ffb74d",
        
        # UI elements
        button_background="#404040",
        button_text="#e0e0e0",
        button_hover="#505050",
        input_background="#3c3c3c",
        input_text="#e0e0e0",
        input_border="#666",
        
        # Menu and dialog colors
        dialog_background="#2b2b2b",
        dialog_text="#e0e0e0",
        menu_background="#3c3c3c",
        menu_text="#e0e0e0",
    ),
    
    "ocean": ThemeColors(
        # Main backgrounds
        main_background="#e0f2f1",
        widget_background="#e0f2f1",
        
        # Cell colors
        cell_normal="#ffffff",
        cell_selected="#b2dfdb",
        cell_highlighted="#e0f7fa",
        cell_hint="#ffebcc",  # Light coral/orange - ocean theme accent
        cell_error="#ffcdd2",
        
        # Text colors
        text_given="#00695c",
        text_user="#37474f",
        text_selected="#004d40",
        text_highlighted="#0097a7",
        text_hint="#e65100",  # Orange to match coral hint cell
        text_error="#c62828",
        
        # Border colors
        border_thick="#00838f",  # Ocean blue for borders
        border_thin="#4dd0e1",
        
        # Overlay colors
        success_overlay=(46, 125, 50),
        error_overlay=(198, 40, 40),
        success_text=(46, 125, 50),
        error_text=(198, 40, 40),
        
        # AI/Chat colors
        ai_label="#00695c",
        ai_status_normal="#607d8b",
        ai_status_error="#c62828",
        ai_status_success="#2e7d32",
        ai_status_warning="#f57c00",
        
        # UI elements
        button_background="#b2dfdb",
        button_text="#00695c",
        button_hover="#80cbc4",
        input_background="white",
        input_text="#37474f",
        input_border="#80cbc4",
        
        # Menu and dialog colors
        dialog_background="#f0f8ff",
        dialog_text="#00695c",
        menu_background="#e0f2f1",
        menu_text="#00695c",
    ),
    
    "sunset": ThemeColors(
        # Main backgrounds
        main_background="#fff3e0",
        widget_background="#fff3e0",
        
        # Cell colors
        cell_normal="#ffffff",
        cell_selected="#ffe0b2",
        cell_highlighted="#fff8e1",
        cell_hint="#fce4ec",  # Light pink - sunset theme accent
        cell_error="#ffebee",
        
        # Text colors
        text_given="#e65100",
        text_user="#424242",
        text_selected="#bf360c",
        text_highlighted="#ff6f00",
        text_hint="#c2185b",  # Pink to match hint cell
        text_error="#c62828",
        
        # Border colors
        border_thick="#d84315",  # Burnt orange for sunset borders
        border_thin="#ff8a65",
        
        # Overlay colors
        success_overlay=(139, 195, 74),
        error_overlay=(229, 57, 53),
        success_text=(139, 195, 74),
        error_text=(229, 57, 53),
        
        # AI/Chat colors
        ai_label="#e65100",
        ai_status_normal="#8d6e63",
        ai_status_error="#c62828",
        ai_status_success="#558b2f",
        ai_status_warning="#ff8f00",
        
        # UI elements
        button_background="#ffe0b2",
        button_text="#bf360c",
        button_hover="#ffcc02",
        input_background="#fffdf7",
        input_text="#424242",
        input_border="#ffcc02",
        
        # Menu and dialog colors
        dialog_background="#fffbf2",
        dialog_text="#bf360c",
        menu_background="#fff3e0",
        menu_text="#e65100",
    ),
    
    "purple": ThemeColors(
        # Main backgrounds
        main_background="#f3e5f5",
        widget_background="#f3e5f5",
        
        # Cell colors
        cell_normal="#ffffff",
        cell_selected="#e1bee7",
        cell_highlighted="#f8bbd9",
        cell_hint="#fff3e0",  # Light orange - purple theme accent
        cell_error="#ffebee",
        
        # Text colors
        text_given="#6a1b9a",
        text_user="#424242",
        text_selected="#4a148c",
        text_highlighted="#ad1457",
        text_hint="#f57c00",  # Orange to match hint cell
        text_error="#c62828",
        
        # Border colors
        border_thick="#7b1fa2",  # Medium purple for borders
        border_thin="#ba68c8",
        
        # Overlay colors
        success_overlay=(76, 175, 80),
        error_overlay=(229, 57, 53),
        success_text=(76, 175, 80),
        error_text=(229, 57, 53),
        
        # AI/Chat colors
        ai_label="#6a1b9a",
        ai_status_normal="#8e24aa",
        ai_status_error="#c62828",
        ai_status_success="#2e7d32",
        ai_status_warning="#ff8f00",
        
        # UI elements
        button_background="#e1bee7",
        button_text="#4a148c",
        button_hover="#ce93d8",
        input_background="#fefeff",
        input_text="#424242",
        input_border="#ce93d8",
        
        # Menu and dialog colors
        dialog_background="#faf8fc",
        dialog_text="#4a148c",
        menu_background="#f3e5f5",
        menu_text="#6a1b9a",
    ),
    
    "botanica": ThemeColors(
        # Main backgrounds - Black and green botanical theme
        main_background="#0d0d0d",
        widget_background="#0d0d0d",
        
        # Cell colors
        cell_normal="#1a1a1a",
        cell_selected="#1b4332",
        cell_highlighted="#2d5016",
        cell_hint="#4a2c2a",  # Dark golden brown - botanica earthy accent
        cell_error="#4a1a1a",
        
        # Text colors
        text_given="#40916c",
        text_user="#95d5b2",
        text_selected="#52b788",
        text_highlighted="#74c69d",
        text_hint="#ddbea9",  # Light earth tone for hint text
        text_error="#ff6b6b",
        
        # Border colors  
        border_thick="#a0522d",  # Sienna brown - botanical earth tones
        border_thin="#cd853f",
        
        # Overlay colors
        success_overlay=(45, 106, 79),
        error_overlay=(198, 40, 40),
        success_text=(45, 106, 79),
        error_text=(198, 40, 40),
        
        # AI/Chat colors
        ai_label="#95d5b2",
        ai_status_normal="#74c69d",
        ai_status_error="#ff6b6b",
        ai_status_success="#40916c",
        ai_status_warning="#f4a261",
        
        # UI elements
        button_background="#1b4332",
        button_text="#95d5b2",
        button_hover="#2d6a4f",
        input_background="#1a1a1a",
        input_text="#95d5b2",
        input_border="#2d6a4f",
        
        # Menu and dialog colors
        dialog_background="#0d0d0d",
        dialog_text="#95d5b2",
        menu_background="#1a1a1a",
        menu_text="#95d5b2",
    ),
    
    "garden": ThemeColors(
        # Main backgrounds - White and green garden theme
        main_background="#fefffe",
        widget_background="#fefffe",
        
        # Cell colors
        cell_normal="#ffffff",
        cell_selected="#d8f3dc",
        cell_highlighted="#e8f8e9",
        cell_hint="#f3e8ff",  # Light lavender - garden accent color
        cell_error="#ffebee",
        
        # Text colors
        text_given="#2d6a4f",
        text_user="#495057",
        text_selected="#1b4332",
        text_highlighted="#40916c",
        text_hint="#7b68ee",  # Medium slate blue for hint text
        text_error="#c62828",
        
        # Border colors
        border_thick="#388e3c",  # Forest green for garden borders
        border_thin="#81c784",
        
        # Overlay colors
        success_overlay=(45, 106, 79),
        error_overlay=(198, 40, 40),
        success_text=(45, 106, 79),
        error_text=(198, 40, 40),
        
        # AI/Chat colors
        ai_label="#2d6a4f",
        ai_status_normal="#52b788",
        ai_status_error="#c62828",
        ai_status_success="#40916c",
        ai_status_warning="#e76f51",
        
        # UI elements
        button_background="#d8f3dc",
        button_text="#2d6a4f",
        button_hover="#b7e4c7",
        input_background="#ffffff",
        input_text="#495057",
        input_border="#95d5b2",
        
        # Menu and dialog colors
        dialog_background="#f8fff9",
        dialog_text="#2d6a4f",
        menu_background="#f1fdf2",
        menu_text="#2d6a4f",
    ),
    
    "daydream": ThemeColors(
        # Main backgrounds - Dark purple and pink daydream theme
        main_background="#1a0d1f",
        widget_background="#1a0d1f",
        
        # Cell colors
        cell_normal="#2d1b3d",
        cell_selected="#5d2a5d",
        cell_highlighted="#4a2c4a",
        cell_hint="#2a4d5d",  # Dark teal - daydream cool accent
        cell_error="#5d2a3d",
        
        # Text colors
        text_given="#d896ff",
        text_user="#e8a4ff",
        text_selected="#ff88cc",
        text_highlighted="#ff99dd",
        text_hint="#87ceeb",  # Light cyan for hint text
        text_error="#ff6b8a",
        
        # Border colors
        border_thick="#9c27b0",  # Bright magenta - daydream borders
        border_thin="#e91e63",
        
        # Overlay colors
        success_overlay=(187, 119, 255),
        error_overlay=(255, 107, 138),
        success_text=(187, 119, 255),
        error_text=(255, 107, 138),
        
        # AI/Chat colors
        ai_label="#e8a4ff",
        ai_status_normal="#d896ff",
        ai_status_error="#ff6b8a",
        ai_status_success="#bb77ff",
        ai_status_warning="#ffa726",
        
        # UI elements
        button_background="#5d2a5d",
        button_text="#e8a4ff",
        button_hover="#7c3aed",
        input_background="#2d1b3d",
        input_text="#e8a4ff",
        input_border="#7c3aed",
        
        # Menu and dialog colors
        dialog_background="#1a0d1f",
        dialog_text="#e8a4ff",
        menu_background="#2d1b3d",
        menu_text="#e8a4ff",
    ),
    
    "cyber": ThemeColors(
        # Main backgrounds - Dark teal and neon green cyber theme
        main_background="#0a0f0d",
        widget_background="#0a0f0d",
        
        # Cell colors
        cell_normal="#0f2027",
        cell_selected="#134e4a",
        cell_highlighted="#164e63",
        cell_hint="#4d1f4d",  # Dark magenta/pink - cyber accent
        cell_error="#4c1d1d",
        
        # Text colors
        text_given="#00ff88",
        text_user="#4ade80",
        text_selected="#00ffa0",
        text_highlighted="#22d3ee",
        text_hint="#ff00aa",  # Neon pink for hint text - cyber theme
        text_error="#ff4757",
        
        # Border colors
        border_thick="#00bcd4",  # Cyan - cyber complementary color
        border_thin="#26c6da",
        
        # Overlay colors
        success_overlay=(16, 185, 129),
        error_overlay=(255, 71, 87),
        success_text=(16, 185, 129),
        error_text=(255, 71, 87),
        
        # AI/Chat colors
        ai_label="#4ade80",
        ai_status_normal="#22d3ee",
        ai_status_error="#ff4757",
        ai_status_success="#00ff88",
        ai_status_warning="#ffab00",
        
        # UI elements
        button_background="#134e4a",
        button_text="#4ade80",
        button_hover="#0f766e",
        input_background="#0f2027",
        input_text="#4ade80",
        input_border="#00ff88",
        
        # Menu and dialog colors
        dialog_background="#0a0f0d",
        dialog_text="#4ade80",
        menu_background="#0f2027",
        menu_text="#4ade80",
    )
}

class ThemeManager:
    """Manages theme selection and application"""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self._current_theme = None
        self._theme_change_callbacks = []
    
    def get_current_theme_name(self) -> str:
        """Get the currently selected theme name"""
        theme_name = self.config.get_setting('theme', 'classic')
        if theme_name not in THEMES:
            theme_name = 'classic'
        return theme_name
    
    def get_current_theme(self) -> ThemeColors:
        """Get the current theme colors"""
        if self._current_theme is None:
            theme_name = self.get_current_theme_name()
            self._current_theme = THEMES[theme_name]
        return self._current_theme
    
    def set_theme(self, theme_name: str):
        """Set the current theme"""
        if theme_name not in THEMES:
            raise ValueError(f"Unknown theme: {theme_name}")
        
        self.config.set_setting('theme', theme_name)
        self._current_theme = THEMES[theme_name]
        
        # Notify all registered callbacks
        for callback in self._theme_change_callbacks:
            callback(self._current_theme)
    
    def get_available_themes(self) -> Dict[str, str]:
        """Get list of available themes with display names"""
        return {
            'classic': 'Classic Light',
            'dark': 'Dark Mode',
            'ocean': 'Ocean Blue',
            'sunset': 'Warm Sunset',
            'purple': 'Purple Dream',
            'botanica': 'Botanica',
            'garden': 'Garden',
            'daydream': 'Daydream',
            'cyber': 'Cyber'
        }
    
    def register_theme_change_callback(self, callback):
        """Register a callback to be called when theme changes"""
        self._theme_change_callbacks.append(callback)
    
    def unregister_theme_change_callback(self, callback):
        """Unregister a theme change callback"""
        if callback in self._theme_change_callbacks:
            self._theme_change_callbacks.remove(callback)
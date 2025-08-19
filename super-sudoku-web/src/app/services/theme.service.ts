import { Injectable } from '@angular/core';
import { BehaviorSubject } from 'rxjs';
import { Theme, ThemeColors } from '../models/sudoku.model';

@Injectable({
  providedIn: 'root'
})
export class ThemeService {
  private currentThemeSubject = new BehaviorSubject<Theme>(this.getThemeByName('classic'));
  public currentTheme$ = this.currentThemeSubject.asObservable();

  private themes: { [key: string]: Theme } = {
    classic: {
      name: 'classic',
      displayName: 'Classic Light',
      colors: {
        mainBackground: '#f0f0f0',
        widgetBackground: '#f0f0f0',
        cellNormal: 'white',
        cellSelected: '#E3F2FD',
        cellHighlighted: '#FFF3E0',
        cellHint: '#E8F5E8',
        cellError: '#FFEBEE',
        textGiven: '#1976D2',
        textUser: '#424242',
        textSelected: '#1976D2',
        textHighlighted: '#F57C00',
        textHint: '#2E7D32',
        textError: '#D32F2F',
        borderThick: '#555',
        borderThin: '#999',
        successOverlay: 'rgba(46, 125, 50, 0.1)',
        errorOverlay: 'rgba(198, 40, 40, 0.1)',
        successText: '#2E7D32',
        errorText: '#C62828',
        aiLabel: '#333',
        aiStatusNormal: 'gray',
        aiStatusError: 'red',
        aiStatusSuccess: 'green',
        aiStatusWarning: 'orange',
        buttonBackground: '#e0e0e0',
        buttonText: '#333',
        buttonHover: '#d0d0d0',
        inputBackground: 'white',
        inputText: '#333',
        inputBorder: '#ccc',
        dialogBackground: 'white',
        dialogText: '#333',
        menuBackground: '#f5f5f5',
        menuText: '#333'
      }
    },
    dark: {
      name: 'dark',
      displayName: 'Dark Mode',
      colors: {
        mainBackground: '#2b2b2b',
        widgetBackground: '#2b2b2b',
        cellNormal: '#3c3c3c',
        cellSelected: '#1e3a5f',
        cellHighlighted: '#4a3728',
        cellHint: '#4a2d4a',
        cellError: '#4a2828',
        textGiven: '#64b5f6',
        textUser: '#e0e0e0',
        textSelected: '#90caf9',
        textHighlighted: '#ffb74d',
        textHint: '#ce93d8',
        textError: '#f48fb1',
        borderThick: '#888',
        borderThin: '#666',
        successOverlay: 'rgba(76, 175, 80, 0.1)',
        errorOverlay: 'rgba(244, 67, 54, 0.1)',
        successText: '#4CAF50',
        errorText: '#F44336',
        aiLabel: '#e0e0e0',
        aiStatusNormal: '#bbb',
        aiStatusError: '#f48fb1',
        aiStatusSuccess: '#81c784',
        aiStatusWarning: '#ffb74d',
        buttonBackground: '#404040',
        buttonText: '#e0e0e0',
        buttonHover: '#505050',
        inputBackground: '#3c3c3c',
        inputText: '#e0e0e0',
        inputBorder: '#666',
        dialogBackground: '#2b2b2b',
        dialogText: '#e0e0e0',
        menuBackground: '#3c3c3c',
        menuText: '#e0e0e0'
      }
    },
    ocean: {
      name: 'ocean',
      displayName: 'Ocean Blue',
      colors: {
        mainBackground: '#e0f2f1',
        widgetBackground: '#e0f2f1',
        cellNormal: '#ffffff',
        cellSelected: '#b2dfdb',
        cellHighlighted: '#e0f7fa',
        cellHint: '#ffebcc',
        cellError: '#ffcdd2',
        textGiven: '#00695c',
        textUser: '#37474f',
        textSelected: '#004d40',
        textHighlighted: '#0097a7',
        textHint: '#e65100',
        textError: '#c62828',
        borderThick: '#00838f',
        borderThin: '#4dd0e1',
        successOverlay: 'rgba(46, 125, 50, 0.1)',
        errorOverlay: 'rgba(198, 40, 40, 0.1)',
        successText: '#2E7D32',
        errorText: '#C62828',
        aiLabel: '#00695c',
        aiStatusNormal: '#607d8b',
        aiStatusError: '#c62828',
        aiStatusSuccess: '#2e7d32',
        aiStatusWarning: '#f57c00',
        buttonBackground: '#b2dfdb',
        buttonText: '#00695c',
        buttonHover: '#80cbc4',
        inputBackground: 'white',
        inputText: '#37474f',
        inputBorder: '#80cbc4',
        dialogBackground: '#f0f8ff',
        dialogText: '#00695c',
        menuBackground: '#e0f2f1',
        menuText: '#00695c'
      }
    }
    // Add other themes as needed
  };

  constructor() {
    // Load theme from localStorage
    const savedTheme = localStorage.getItem('super_sudoku_theme');
    if (savedTheme && this.themes[savedTheme]) {
      this.setTheme(savedTheme);
    }
  }

  getThemeByName(themeName: string): Theme {
    return this.themes[themeName] || this.themes['classic'];
  }

  getCurrentTheme(): Theme {
    return this.currentThemeSubject.value;
  }

  setTheme(themeName: string): void {
    if (this.themes[themeName]) {
      const theme = this.themes[themeName];
      this.currentThemeSubject.next(theme);
      localStorage.setItem('super_sudoku_theme', themeName);
      this.applyThemeToDocument(theme.colors);
    }
  }

  getAvailableThemes(): Theme[] {
    return Object.values(this.themes);
  }

  private applyThemeToDocument(colors: ThemeColors): void {
    const root = document.documentElement;
    
    // Apply CSS custom properties for the theme
    root.style.setProperty('--main-background', colors.mainBackground);
    root.style.setProperty('--widget-background', colors.widgetBackground);
    root.style.setProperty('--cell-normal', colors.cellNormal);
    root.style.setProperty('--cell-selected', colors.cellSelected);
    root.style.setProperty('--cell-highlighted', colors.cellHighlighted);
    root.style.setProperty('--cell-hint', colors.cellHint);
    root.style.setProperty('--cell-error', colors.cellError);
    root.style.setProperty('--text-given', colors.textGiven);
    root.style.setProperty('--text-user', colors.textUser);
    root.style.setProperty('--text-selected', colors.textSelected);
    root.style.setProperty('--text-highlighted', colors.textHighlighted);
    root.style.setProperty('--text-hint', colors.textHint);
    root.style.setProperty('--text-error', colors.textError);
    root.style.setProperty('--border-thick', colors.borderThick);
    root.style.setProperty('--border-thin', colors.borderThin);
    root.style.setProperty('--success-overlay', colors.successOverlay);
    root.style.setProperty('--error-overlay', colors.errorOverlay);
    root.style.setProperty('--success-text', colors.successText);
    root.style.setProperty('--error-text', colors.errorText);
    root.style.setProperty('--ai-label', colors.aiLabel);
    root.style.setProperty('--ai-status-normal', colors.aiStatusNormal);
    root.style.setProperty('--ai-status-error', colors.aiStatusError);
    root.style.setProperty('--ai-status-success', colors.aiStatusSuccess);
    root.style.setProperty('--ai-status-warning', colors.aiStatusWarning);
    root.style.setProperty('--button-background', colors.buttonBackground);
    root.style.setProperty('--button-text', colors.buttonText);
    root.style.setProperty('--button-hover', colors.buttonHover);
    root.style.setProperty('--input-background', colors.inputBackground);
    root.style.setProperty('--input-text', colors.inputText);
    root.style.setProperty('--input-border', colors.inputBorder);
    root.style.setProperty('--dialog-background', colors.dialogBackground);
    root.style.setProperty('--dialog-text', colors.dialogText);
    root.style.setProperty('--menu-background', colors.menuBackground);
    root.style.setProperty('--menu-text', colors.menuText);
  }
}
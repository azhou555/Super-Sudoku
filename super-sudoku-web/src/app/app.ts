import { Component, OnInit, OnDestroy, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterOutlet } from '@angular/router';
import { HttpClientModule } from '@angular/common/http';
import { Subscription } from 'rxjs';

import { SudokuGridComponent } from './components/sudoku-grid/sudoku-grid.component';
import { AiAssistantComponent } from './components/ai-assistant/ai-assistant.component';
import { ApiService } from './services/api.service';
import { ThemeService } from './services/theme.service';
import { Theme } from './models/sudoku.model';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule, 
    RouterOutlet, 
    HttpClientModule, 
    SudokuGridComponent, 
    AiAssistantComponent
  ],
  template: `
    <div class="app-container">
      <!-- Menu Bar -->
      <div class="menu-bar">
        <div class="menu-section">
          <h1>Super Sudoku</h1>
          <div class="menu-group">
            <label>New:</label>
            <button (click)="generatePuzzle(0.2)" [disabled]="isLoading">Easy</button>
            <button (click)="generatePuzzle(0.5)" [disabled]="isLoading">Medium</button>
            <button (click)="generatePuzzle(0.7)" [disabled]="isLoading">Hard</button>
            <button (click)="generatePuzzle(0.85)" [disabled]="isLoading">Expert</button>
          </div>
        </div>
        
        <div class="menu-section">
          <div class="menu-group">
            <label>Mode:</label>
            <button 
              (click)="setGameMode('classic')" 
              [class.active]="gameMode === 'classic'">
              Classic
            </button>
            <button 
              (click)="setGameMode('autocheck')" 
              [class.active]="gameMode === 'autocheck'">
              Autocheck
            </button>
          </div>
          
          <div class="menu-group">
            <label>Theme:</label>
            <select (change)="onThemeChange($event)" [value]="currentTheme.name">
              <option *ngFor="let theme of availableThemes" [value]="theme.name">
                {{ theme.displayName }}
              </option>
            </select>
          </div>
        </div>
      </div>

      <!-- Main Content -->
      <div class="main-content">
        <!-- Sudoku Grid -->
        <div class="sudoku-section">
          <div class="loading-overlay" *ngIf="isLoading">
            <div class="loading-spinner"></div>
            <p>{{ loadingMessage }}</p>
          </div>
          
          <app-sudoku-grid
            [board]="currentBoard"
            [originalBoard]="originalBoard"
            [selectedCell]="selectedCell"
            [selectedNumber]="selectedNumber"
            [hintCells]="hintCells"
            [errorCells]="errorCells"
            [gameMode]="gameMode"
            (cellSelected)="onCellSelected($event)"
            (cellCleared)="onCellCleared($event)"
            (numberEntered)="onNumberEntered($event)"
            (puzzleCompleted)="onPuzzleCompleted($event)">
          </app-sudoku-grid>

          <!-- Number Selection Panel -->
          <div class="number-panel">
            <h4>Select Number:</h4>
            <div class="number-buttons">
              <button 
                *ngFor="let num of [1,2,3,4,5,6,7,8,9]" 
                class="number-button"
                [class.selected]="selectedNumber === num"
                (click)="selectNumber(num)">
                {{ num }}
              </button>
              <button class="number-button clear" (click)="clearNumberSelection()">
                Clear
              </button>
            </div>
          </div>
        </div>

        <!-- AI Assistant -->
        <div class="ai-section">
          <app-ai-assistant></app-ai-assistant>
        </div>
      </div>

      <!-- Status Bar -->
      <div class="status-bar">
        <span>{{ statusMessage }}</span>
        <span *ngIf="completionTime">Time: {{ formatTime(completionTime) }}</span>
      </div>
    </div>
  `,
  styleUrl: './app.scss'
})
export class AppComponent implements OnInit, OnDestroy {
  title = 'Super Sudoku';
  
  // Game State
  currentBoard: number[][] = [];
  originalBoard: number[][] = [];
  selectedCell: {row: number, col: number} | null = null;
  selectedNumber: number | null = null;
  hintCells: Set<string> = new Set();
  errorCells: Set<string> = new Set();
  gameMode: 'classic' | 'autocheck' = 'classic';
  
  // UI State
  isLoading = false;
  loadingMessage = '';
  statusMessage = 'Welcome to Super Sudoku';
  completionTime: number | null = null;
  startTime: number | null = null;
  
  // Theme
  currentTheme: Theme = { name: 'classic', displayName: 'Classic Light', colors: {} as any };
  availableThemes: Theme[] = [];
  
  private subscriptions: Subscription[] = [];

  constructor(
    private apiService: ApiService,
    private themeService: ThemeService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.initializeApp();
  }

  ngOnDestroy(): void {
    this.subscriptions.forEach(sub => sub.unsubscribe());
  }

  private initializeApp(): void {
    // Initialize themes
    this.availableThemes = this.themeService.getAvailableThemes();
    this.subscriptions.push(
      this.themeService.currentTheme$.subscribe(theme => {
        this.currentTheme = theme;
        this.cdr.detectChanges();
      })
    );

    // Initialize API session
    if (!this.apiService.hasActiveSession()) {
      this.createSession();
    } else {
      this.generatePuzzle(0.5); // Default medium puzzle
    }

    // Initialize empty board
    this.initializeEmptyBoard();
  }

  private initializeEmptyBoard(): void {
    this.currentBoard = Array(9).fill(null).map(() => Array(9).fill(0));
    this.originalBoard = Array(9).fill(null).map(() => Array(9).fill(0));
  }

  createSession(): void {
    this.isLoading = true;
    this.loadingMessage = 'Initializing session...';
    
    this.subscriptions.push(
      this.apiService.createSession().subscribe({
        next: (response) => {
          this.statusMessage = `Session created. AI ${response.ai_available ? 'available' : 'unavailable'}.`;
          this.generatePuzzle(0.5); // Generate initial puzzle
        },
        error: (error) => {
          this.isLoading = false;
          this.statusMessage = `Failed to create session: ${error.message}`;
          this.cdr.detectChanges();
        }
      })
    );
  }

  generatePuzzle(difficulty: number): void {
    this.isLoading = true;
    this.loadingMessage = 'Generating puzzle...';
    this.hintCells.clear();
    this.errorCells.clear();
    this.selectedCell = null;
    this.selectedNumber = null;
    this.completionTime = null;
    this.startTime = Date.now();
    
    this.subscriptions.push(
      this.apiService.generatePuzzle(difficulty).subscribe({
        next: (response) => {
          this.currentBoard = response.puzzle.map(row => [...row]);
          this.originalBoard = response.puzzle.map(row => [...row]);
          this.isLoading = false;
          this.statusMessage = `New ${this.getDifficultyName(difficulty)} puzzle generated.`;
          this.cdr.detectChanges();
        },
        error: (error) => {
          this.isLoading = false;
          this.statusMessage = `Failed to generate puzzle: ${error.message}`;
          this.cdr.detectChanges();
        }
      })
    );
  }

  onCellSelected(event: {row: number, col: number}): void {
    if (event.row === -1 && event.col === -1) {
      // Clear selection
      this.selectedCell = null;
      this.clearNumberSelection();
    } else if (this.selectedCell?.row === event.row && this.selectedCell?.col === event.col) {
      // Deselect if clicking same cell
      this.selectedCell = null;
    } else {
      // Select new cell
      this.selectedCell = event;
      this.clearNumberSelection();
    }
    this.cdr.detectChanges();
  }

  onCellCleared(event: {row: number, col: number}): void {
    this.updateCell(event.row, event.col, 0);
  }

  onNumberEntered(event: {row: number, col: number, value: number}): void {
    this.updateCell(event.row, event.col, event.value);
  }

  private updateCell(row: number, col: number, value: number): void {
    // Update the board
    this.currentBoard[row][col] = value;
    
    // Clear any error highlighting for this cell
    const cellKey = `${row}-${col}`;
    this.errorCells.delete(cellKey);
    
    // In autocheck mode, validate the move
    if (this.gameMode === 'autocheck' && value !== 0) {
      this.subscriptions.push(
        this.apiService.validateMove(row, col, value, this.currentBoard).subscribe({
          next: (response) => {
            if (!response.valid) {
              this.errorCells.add(cellKey);
            }
            this.cdr.detectChanges();
          },
          error: (error) => {
            console.error('Validation error:', error);
          }
        })
      );
    }
    
    // Check for completion
    this.checkPuzzleCompletion();
    
    this.cdr.detectChanges();
  }

  selectNumber(number: number): void {
    if (this.selectedNumber === number) {
      this.clearNumberSelection();
    } else {
      this.selectedNumber = number;
      this.selectedCell = null; // Clear cell selection when entering number mode
    }
    this.cdr.detectChanges();
  }

  clearNumberSelection(): void {
    this.selectedNumber = null;
    this.cdr.detectChanges();
  }

  setGameMode(mode: 'classic' | 'autocheck'): void {
    this.gameMode = mode;
    this.errorCells.clear(); // Clear error highlighting when changing modes
    this.statusMessage = `Switched to ${mode} mode.`;
    this.cdr.detectChanges();
  }

  onThemeChange(event: Event): void {
    const target = event.target as HTMLSelectElement;
    this.themeService.setTheme(target.value);
  }

  private checkPuzzleCompletion(): void {
    // Check if all cells are filled
    const isComplete = this.currentBoard.every(row => row.every(cell => cell !== 0));
    
    if (isComplete) {
      this.subscriptions.push(
        this.apiService.checkCompletion(this.currentBoard).subscribe({
          next: (response) => {
            if (response.correct) {
              this.completionTime = Date.now() - (this.startTime || 0);
              this.statusMessage = 'Congratulations! Puzzle solved correctly!';
              // Show success animation
              const grid = document.querySelector('app-sudoku-grid') as any;
              if (grid && grid.showCompletionAnimation) {
                grid.showCompletionAnimation(true);
              }
            } else {
              this.statusMessage = 'Puzzle complete but has errors. Please review.';
              // Show error animation
              const grid = document.querySelector('app-sudoku-grid') as any;
              if (grid && grid.showCompletionAnimation) {
                grid.showCompletionAnimation(false);
              }
            }
            this.cdr.detectChanges();
          },
          error: (error) => {
            console.error('Completion check error:', error);
          }
        })
      );
    }
  }

  onPuzzleCompleted(event: {completed: boolean, correct: boolean}): void {
    if (event.completed) {
      if (event.correct) {
        this.completionTime = Date.now() - (this.startTime || 0);
        this.statusMessage = 'Congratulations! Puzzle solved correctly!';
      } else {
        this.statusMessage = 'Puzzle complete but has errors. Please review.';
      }
      this.cdr.detectChanges();
    }
  }

  private getDifficultyName(difficulty: number): string {
    if (difficulty <= 0.3) return 'Easy';
    if (difficulty <= 0.6) return 'Medium';
    if (difficulty <= 0.8) return 'Hard';
    return 'Expert';
  }

  formatTime(milliseconds: number): string {
    const seconds = Math.floor(milliseconds / 1000);
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  }
}
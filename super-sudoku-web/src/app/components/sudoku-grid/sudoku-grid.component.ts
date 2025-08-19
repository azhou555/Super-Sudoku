import { Component, Input, Output, EventEmitter, OnInit, OnDestroy, ChangeDetectionStrategy, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SudokuCellComponent } from '../sudoku-cell/sudoku-cell.component';
import { SudokuCell } from '../../models/sudoku.model';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-sudoku-grid',
  standalone: true,
  imports: [CommonModule, SudokuCellComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="sudoku-grid-container" 
         tabindex="0" 
         (keydown)="onKeyDown($event)"
         (click)="focusGrid()">
      <div class="sudoku-grid">
        <div class="grid-section" *ngFor="let section of gridSections; let sectionIndex = index">
          <app-sudoku-cell
            *ngFor="let cell of section; let cellIndex = index"
            [value]="cell.value"
            [row]="cell.row"
            [col]="cell.col"
            [isGiven]="cell.isGiven"
            [isSelected]="cell.isSelected"
            [isHighlighted]="cell.isHighlighted"
            [isHint]="cell.isHint"
            [isError]="cell.isError"
            (cellClick)="onCellClick($event)"
            (cellRightClick)="onCellRightClick($event)">
          </app-sudoku-cell>
        </div>
      </div>
      
      <!-- Success/Error Overlays -->
      <div class="completion-overlay success" *ngIf="showSuccessOverlay">
        <div class="overlay-content">
          <h2>🎉 Puzzle Completed!</h2>
          <p>Congratulations on solving the puzzle!</p>
        </div>
      </div>
      
      <div class="completion-overlay error" *ngIf="showErrorOverlay">
        <div class="overlay-content">
          <h2>❌ Puzzle has errors</h2>
          <p>Please review your entries</p>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .sudoku-grid-container {
      position: relative;
      display: inline-block;
      outline: none;
    }

    .sudoku-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      grid-template-rows: repeat(3, 1fr);
      gap: 3px;
      background-color: var(--border-thick);
      border: 3px solid var(--border-thick);
      border-radius: 8px;
      padding: 3px;
      background-color: var(--widget-background);
    }

    .grid-section {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      grid-template-rows: repeat(3, 1fr);
      gap: 1px;
      background-color: var(--border-thin);
    }

    .completion-overlay {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      border-radius: 8px;
      animation: fadeInOut 2s ease-in-out;
      pointer-events: none;
    }

    .completion-overlay.success {
      background-color: var(--success-overlay);
    }

    .completion-overlay.error {
      background-color: var(--error-overlay);
    }

    .overlay-content {
      text-align: center;
      padding: 20px;
    }

    .overlay-content h2 {
      margin: 0 0 10px 0;
      font-size: 24px;
    }

    .overlay-content.success h2 {
      color: var(--success-text);
    }

    .overlay-content.error h2 {
      color: var(--error-text);
    }

    .overlay-content p {
      margin: 0;
      font-size: 16px;
      opacity: 0.9;
    }

    @keyframes fadeInOut {
      0% { opacity: 0; transform: scale(0.9); }
      20% { opacity: 1; transform: scale(1); }
      80% { opacity: 1; transform: scale(1); }
      100% { opacity: 0; transform: scale(0.9); }
    }

    /* Focus styles */
    .sudoku-grid-container:focus {
      box-shadow: 0 0 0 2px var(--border-thick);
      border-radius: 8px;
    }
  `]
})
export class SudokuGridComponent implements OnInit, OnDestroy {
  @Input() board: number[][] = [];
  @Input() originalBoard: number[][] = [];
  @Input() selectedCell: {row: number, col: number} | null = null;
  @Input() selectedNumber: number | null = null;
  @Input() hintCells: Set<string> = new Set();
  @Input() errorCells: Set<string> = new Set();
  @Input() gameMode: 'classic' | 'autocheck' = 'classic';

  @Output() cellSelected = new EventEmitter<{row: number, col: number}>();
  @Output() cellCleared = new EventEmitter<{row: number, col: number}>();
  @Output() numberEntered = new EventEmitter<{row: number, col: number, value: number}>();
  @Output() puzzleCompleted = new EventEmitter<{completed: boolean, correct: boolean}>();

  cells: SudokuCell[][] = [];
  gridSections: SudokuCell[][] = [];
  showSuccessOverlay = false;
  showErrorOverlay = false;
  
  private subscriptions: Subscription[] = [];

  constructor(private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.initializeGrid();
  }

  ngOnDestroy(): void {
    this.subscriptions.forEach(sub => sub.unsubscribe());
  }

  ngOnChanges(): void {
    if (this.board.length > 0) {
      this.updateGrid();
    }
  }

  private initializeGrid(): void {
    this.cells = Array(9).fill(null).map(() => Array(9).fill(null));
    this.updateGrid();
  }

  private updateGrid(): void {
    if (this.board.length !== 9 || this.board[0].length !== 9) return;

    // Update cell data
    for (let row = 0; row < 9; row++) {
      for (let col = 0; col < 9; col++) {
        const value = this.board[row][col] || 0;
        const originalValue = this.originalBoard[row][col] || 0;
        const cellKey = `${row}-${col}`;
        
        this.cells[row][col] = {
          value: value,
          row: row,
          col: col,
          isGiven: originalValue !== 0,
          isSelected: this.selectedCell?.row === row && this.selectedCell?.col === col,
          isHighlighted: this.selectedNumber !== null && value === this.selectedNumber && value !== 0,
          isHint: this.hintCells.has(cellKey),
          isError: this.errorCells.has(cellKey)
        };
      }
    }

    // Organize cells into 3x3 sections for display
    this.gridSections = [];
    for (let sectionRow = 0; sectionRow < 3; sectionRow++) {
      for (let sectionCol = 0; sectionCol < 3; sectionCol++) {
        const section: SudokuCell[] = [];
        for (let cellRow = 0; cellRow < 3; cellRow++) {
          for (let cellCol = 0; cellCol < 3; cellCol++) {
            const row = sectionRow * 3 + cellRow;
            const col = sectionCol * 3 + cellCol;
            section.push(this.cells[row][col]);
          }
        }
        this.gridSections.push(section);
      }
    }

    this.cdr.detectChanges();
  }

  onCellClick(event: {row: number, col: number}): void {
    // If in number selection mode, try to enter the number
    if (this.selectedNumber !== null) {
      const originalValue = this.originalBoard[event.row][event.col] || 0;
      const cellKey = `${event.row}-${event.col}`;
      
      // Only allow input in empty cells or user-filled cells (not given numbers or hint cells)
      if (originalValue === 0 && !this.hintCells.has(cellKey)) {
        this.numberEntered.emit({
          row: event.row, 
          col: event.col, 
          value: this.selectedNumber
        });
      }
    } else {
      // Select the cell
      this.cellSelected.emit(event);
    }
  }

  onCellRightClick(event: {row: number, col: number}): void {
    const originalValue = this.originalBoard[event.row][event.col] || 0;
    const cellKey = `${event.row}-${event.col}`;
    
    // Only allow clearing user-entered cells (not given numbers or hints)
    if (originalValue === 0 && !this.hintCells.has(cellKey)) {
      this.cellCleared.emit(event);
    }
  }

  onKeyDown(event: KeyboardEvent): void {
    if (!this.selectedCell) return;

    const { row, col } = this.selectedCell;

    // Handle arrow key navigation
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(event.key)) {
      event.preventDefault();
      let newRow = row;
      let newCol = col;

      switch (event.key) {
        case 'ArrowUp':
          newRow = Math.max(0, row - 1);
          break;
        case 'ArrowDown':
          newRow = Math.min(8, row + 1);
          break;
        case 'ArrowLeft':
          newCol = Math.max(0, col - 1);
          break;
        case 'ArrowRight':
          newCol = Math.min(8, col + 1);
          break;
      }

      if (newRow !== row || newCol !== col) {
        this.cellSelected.emit({row: newRow, col: newCol});
      }
      return;
    }

    // Handle number keys
    const numberKeys = ['1', '2', '3', '4', '5', '6', '7', '8', '9'];
    if (numberKeys.includes(event.key)) {
      const number = parseInt(event.key);
      const originalValue = this.originalBoard[row][col] || 0;
      const cellKey = `${row}-${col}`;

      // Only allow input in empty cells (not given numbers or hint cells)
      if (originalValue === 0 && !this.hintCells.has(cellKey)) {
        this.numberEntered.emit({row, col, value: number});
      }
      return;
    }

    // Handle delete/backspace
    if (['Delete', 'Backspace', '0'].includes(event.key)) {
      const originalValue = this.originalBoard[row][col] || 0;
      const cellKey = `${row}-${col}`;

      if (originalValue === 0 && !this.hintCells.has(cellKey)) {
        this.cellCleared.emit({row, col});
      }
      return;
    }

    // Handle Escape key
    if (event.key === 'Escape') {
      this.cellSelected.emit({row: -1, col: -1}); // Signal to clear selection
      return;
    }
  }

  focusGrid(): void {
    // This ensures the grid can receive keyboard events
  }

  showCompletionAnimation(isCorrect: boolean): void {
    if (isCorrect) {
      this.showSuccessOverlay = true;
      setTimeout(() => {
        this.showSuccessOverlay = false;
        this.cdr.detectChanges();
      }, 2000);
    } else {
      this.showErrorOverlay = true;
      setTimeout(() => {
        this.showErrorOverlay = false;
        this.cdr.detectChanges();
      }, 2000);
    }
    this.cdr.detectChanges();
  }
}
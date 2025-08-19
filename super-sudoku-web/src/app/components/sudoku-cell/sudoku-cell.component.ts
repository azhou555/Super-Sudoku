import { Component, Input, Output, EventEmitter, ChangeDetectionStrategy } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-sudoku-cell',
  standalone: true,
  imports: [CommonModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="sudoku-cell"
         [class.selected]="isSelected"
         [class.highlighted]="isHighlighted"
         [class.hint]="isHint"
         [class.error]="isError"
         [class.given]="isGiven"
         [class.user-input]="!isGiven && value !== 0"
         (click)="onCellClick()"
         (contextmenu)="onRightClick($event)">
      {{ value === 0 ? '' : value }}
    </div>
  `,
  styles: [`
    .sudoku-cell {
      width: 60px;
      height: 60px;
      border: 1px solid var(--border-thin);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      font-weight: bold;
      cursor: pointer;
      user-select: none;
      background-color: var(--cell-normal);
      color: var(--text-user);
      transition: all 0.2s ease;
    }

    .sudoku-cell:nth-child(3n):not(:last-child) {
      border-right: 3px solid var(--border-thick);
    }

    .sudoku-cell:nth-child(3n+1) {
      border-left: 3px solid var(--border-thick);
    }

    .sudoku-cell.selected {
      background-color: var(--cell-selected);
      color: var(--text-selected);
      box-shadow: inset 0 0 0 2px var(--border-thick);
    }

    .sudoku-cell.highlighted {
      background-color: var(--cell-highlighted);
      color: var(--text-highlighted);
    }

    .sudoku-cell.hint {
      background-color: var(--cell-hint);
      color: var(--text-hint);
      animation: hintPulse 0.6s ease-out;
    }

    .sudoku-cell.error {
      background-color: var(--cell-error);
      color: var(--text-error);
      animation: errorShake 0.5s ease-out;
    }

    .sudoku-cell.given {
      color: var(--text-given);
      background-color: var(--cell-normal);
      font-weight: 900;
    }

    .sudoku-cell:hover {
      opacity: 0.8;
    }

    @keyframes hintPulse {
      0% { transform: scale(1); }
      50% { transform: scale(1.05); }
      100% { transform: scale(1); }
    }

    @keyframes errorShake {
      0%, 100% { transform: translateX(0); }
      25% { transform: translateX(-2px); }
      75% { transform: translateX(2px); }
    }

    /* Box borders for 3x3 sections */
    .sudoku-cell:nth-child(n):nth-child(-n+3),
    .sudoku-cell:nth-child(9n+1),
    .sudoku-cell:nth-child(9n+2),
    .sudoku-cell:nth-child(9n+3) {
      border-top: 3px solid var(--border-thick);
    }

    .sudoku-cell:nth-child(n+19):nth-child(-n+21),
    .sudoku-cell:nth-child(n+28):nth-child(-n+30),
    .sudoku-cell:nth-child(n+37):nth-child(-n+39),
    .sudoku-cell:nth-child(n+46):nth-child(-n+48),
    .sudoku-cell:nth-child(n+55):nth-child(-n+57),
    .sudoku-cell:nth-child(n+64):nth-child(-n+66),
    .sudoku-cell:nth-child(n+73):nth-child(-n+75) {
      border-top: 3px solid var(--border-thick);
    }

    .sudoku-cell:nth-child(n+73) {
      border-bottom: 3px solid var(--border-thick);
    }
  `]
})
export class SudokuCellComponent {
  @Input() value: number = 0;
  @Input() row: number = 0;
  @Input() col: number = 0;
  @Input() isGiven: boolean = false;
  @Input() isSelected: boolean = false;
  @Input() isHighlighted: boolean = false;
  @Input() isHint: boolean = false;
  @Input() isError: boolean = false;

  @Output() cellClick = new EventEmitter<{row: number, col: number}>();
  @Output() cellRightClick = new EventEmitter<{row: number, col: number}>();

  onCellClick(): void {
    this.cellClick.emit({row: this.row, col: this.col});
  }

  onRightClick(event: MouseEvent): void {
    event.preventDefault();
    this.cellRightClick.emit({row: this.row, col: this.col});
  }
}
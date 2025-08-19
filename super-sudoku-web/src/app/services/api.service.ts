import { Injectable } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Observable, throwError, BehaviorSubject } from 'rxjs';
import { catchError, map } from 'rxjs/operators';
import { 
  UserSession, 
  PuzzleResponse, 
  HintResponse, 
  ChatMessage 
} from '../models/sudoku.model';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = 'http://localhost:5000/api';
  private userIdSubject = new BehaviorSubject<string | null>(null);
  public userId$ = this.userIdSubject.asObservable();

  constructor(private http: HttpClient) {
    // Try to get existing user ID from localStorage
    const savedUserId = localStorage.getItem('super_sudoku_user_id');
    if (savedUserId) {
      this.userIdSubject.next(savedUserId);
    }
  }

  private handleError(error: HttpErrorResponse) {
    let errorMessage = 'An unknown error occurred!';
    if (error.error instanceof ErrorEvent) {
      // Client-side error
      errorMessage = `Error: ${error.error.message}`;
    } else {
      // Server-side error
      errorMessage = error.error?.error || `Error Code: ${error.status}\nMessage: ${error.message}`;
    }
    return throwError(() => new Error(errorMessage));
  }

  // Session Management
  createSession(): Observable<{ user_id: string; session_created: boolean; ai_available: boolean }> {
    return this.http.post<any>(`${this.baseUrl}/session`, {})
      .pipe(
        map(response => {
          if (response.user_id) {
            this.userIdSubject.next(response.user_id);
            localStorage.setItem('super_sudoku_user_id', response.user_id);
          }
          return response;
        }),
        catchError(this.handleError)
      );
  }

  getSession(userId: string): Observable<UserSession> {
    return this.http.get<UserSession>(`${this.baseUrl}/session/${userId}`)
      .pipe(catchError(this.handleError));
  }

  // Puzzle Operations
  generatePuzzle(difficulty: number = 0.5): Observable<PuzzleResponse> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<PuzzleResponse>(`${this.baseUrl}/puzzle/new`, {
      user_id: userId,
      difficulty: difficulty
    }).pipe(catchError(this.handleError));
  }

  validateMove(row: number, col: number, value: number, board: number[][]): Observable<{ valid: boolean; row: number; col: number; value: number }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<any>(`${this.baseUrl}/puzzle/validate`, {
      user_id: userId,
      row: row,
      col: col,
      value: value,
      board: board
    }).pipe(catchError(this.handleError));
  }

  checkCompletion(board: number[][]): Observable<{ complete: boolean; correct: boolean }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<any>(`${this.baseUrl}/puzzle/check-completion`, {
      user_id: userId,
      board: board
    }).pipe(catchError(this.handleError));
  }

  // AI Features
  getHint(): Observable<HintResponse> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<HintResponse>(`${this.baseUrl}/hint`, {
      user_id: userId
    }).pipe(catchError(this.handleError));
  }

  sendChatMessage(message: string): Observable<{ response: string; timestamp: string }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<any>(`${this.baseUrl}/chat`, {
      user_id: userId,
      message: message
    }).pipe(catchError(this.handleError));
  }

  getChatHistory(): Observable<{ chat_history: ChatMessage[]; user_id: string }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.get<any>(`${this.baseUrl}/chat/history/${userId}`)
      .pipe(catchError(this.handleError));
  }

  clearChatHistory(): Observable<{ cleared: boolean }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<any>(`${this.baseUrl}/chat/clear/${userId}`, {})
      .pipe(catchError(this.handleError));
  }

  // Theme Management
  getAvailableThemes(): Observable<{ themes: { [key: string]: string } }> {
    return this.http.get<any>(`${this.baseUrl}/themes`)
      .pipe(catchError(this.handleError));
  }

  getUserTheme(): Observable<{ theme: string; user_id: string }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.get<any>(`${this.baseUrl}/theme/${userId}`)
      .pipe(catchError(this.handleError));
  }

  setUserTheme(theme: string): Observable<{ theme: string; updated: boolean }> {
    const userId = this.userIdSubject.value;
    if (!userId) {
      return throwError(() => new Error('No user session found'));
    }

    return this.http.post<any>(`${this.baseUrl}/theme`, {
      user_id: userId,
      theme: theme
    }).pipe(catchError(this.handleError));
  }

  // Health Check
  healthCheck(): Observable<{ status: string; ai_available: boolean; timestamp: string }> {
    return this.http.get<any>(`${this.baseUrl}/health`)
      .pipe(catchError(this.handleError));
  }

  // Utility
  getCurrentUserId(): string | null {
    return this.userIdSubject.value;
  }

  hasActiveSession(): boolean {
    return this.userIdSubject.value !== null;
  }
}
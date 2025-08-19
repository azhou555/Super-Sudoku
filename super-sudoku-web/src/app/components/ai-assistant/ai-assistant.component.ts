import { Component, OnInit, OnDestroy, ChangeDetectionStrategy, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { ChatMessage } from '../../models/sudoku.model';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-ai-assistant',
  standalone: true,
  imports: [CommonModule, FormsModule],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="ai-assistant">
      <div class="ai-header">
        <h3>Arlo - Your Sudoku Assistant</h3>
        <div class="ai-status" [ngClass]="aiStatusClass">
          {{ aiStatusText }}
        </div>
      </div>

      <div class="chat-container">
        <div class="chat-messages" #chatMessages>
          <div *ngFor="let message of chatHistory" 
               class="message"
               [ngClass]="{'user-message': message.role === 'user', 'assistant-message': message.role === 'assistant', 'system-message': message.role === 'system'}">
            <div class="message-role">
              <strong>{{ message.role === 'user' ? 'You' : (message.role === 'system' ? 'System' : 'Arlo') }}:</strong>
            </div>
            <div class="message-content" [innerHTML]="formatMessage(message.message)"></div>
            <div class="message-time">{{ formatTime(message.timestamp) }}</div>
          </div>
          
          <div *ngIf="isLoadingHint" class="message system-message">
            <div class="message-role"><strong>Arlo:</strong></div>
            <div class="message-content loading">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              Analyzing the puzzle...
            </div>
          </div>
          
          <div *ngIf="isLoadingChat" class="message system-message">
            <div class="message-role"><strong>Arlo:</strong></div>
            <div class="message-content loading">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              Thinking...
            </div>
          </div>
        </div>

        <div class="chat-input-container">
          <textarea 
            [(ngModel)]="currentMessage" 
            placeholder="Ask Arlo..."
            class="chat-input"
            rows="3"
            (keydown)="onInputKeyDown($event)"
            [disabled]="isLoadingChat || isLoadingHint">
          </textarea>
          
          <div class="chat-buttons">
            <button 
              (click)="getHint()" 
              class="hint-button"
              [disabled]="isLoadingHint || isLoadingChat || !hasActiveSession">
              {{ isLoadingHint ? 'Getting Hint...' : 'Get Hint' }}
            </button>
            
            <button 
              (click)="sendMessage()" 
              class="send-button"
              [disabled]="isLoadingChat || isLoadingHint || !currentMessage.trim() || !hasActiveSession">
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .ai-assistant {
      display: flex;
      flex-direction: column;
      height: 100%;
      background-color: var(--widget-background);
      border-radius: 8px;
      overflow: hidden;
      border: 2px solid var(--border-thick);
    }

    .ai-header {
      padding: 16px;
      background-color: var(--menu-background);
      border-bottom: 1px solid var(--border-thin);
    }

    .ai-header h3 {
      margin: 0 0 8px 0;
      color: var(--ai-label);
      font-size: 16px;
      font-weight: bold;
    }

    .ai-status {
      font-size: 12px;
      font-style: italic;
    }

    .ai-status.normal { color: var(--ai-status-normal); }
    .ai-status.error { color: var(--ai-status-error); }
    .ai-status.success { color: var(--ai-status-success); }
    .ai-status.warning { color: var(--ai-status-warning); }

    .chat-container {
      display: flex;
      flex-direction: column;
      flex: 1;
      min-height: 0;
    }

    .chat-messages {
      flex: 1;
      overflow-y: auto;
      padding: 16px;
      min-height: 300px;
      max-height: 500px;
    }

    .message {
      margin-bottom: 16px;
      padding: 12px;
      border-radius: 8px;
      line-height: 1.4;
    }

    .user-message {
      background-color: var(--cell-selected);
      color: var(--text-selected);
      margin-left: 20px;
    }

    .assistant-message {
      background-color: var(--cell-highlighted);
      color: var(--text-highlighted);
      margin-right: 20px;
    }

    .system-message {
      background-color: var(--cell-hint);
      color: var(--text-hint);
      font-style: italic;
    }

    .message-role {
      margin-bottom: 4px;
      font-size: 14px;
    }

    .message-content {
      margin-bottom: 4px;
      word-wrap: break-word;
    }

    .message-content.loading {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .message-time {
      font-size: 11px;
      opacity: 0.7;
    }

    .typing-indicator {
      display: flex;
      gap: 2px;
    }

    .typing-indicator span {
      display: block;
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background-color: currentColor;
      animation: typing 1.4s infinite ease-in-out;
    }

    .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
    .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

    @keyframes typing {
      0%, 80%, 100% {
        transform: scale(0.8);
        opacity: 0.5;
      }
      40% {
        transform: scale(1);
        opacity: 1;
      }
    }

    .chat-input-container {
      padding: 16px;
      border-top: 1px solid var(--border-thin);
      background-color: var(--widget-background);
    }

    .chat-input {
      width: 100%;
      padding: 12px;
      border: 1px solid var(--input-border);
      border-radius: 4px;
      background-color: var(--input-background);
      color: var(--input-text);
      resize: vertical;
      min-height: 60px;
      font-family: inherit;
    }

    .chat-input:focus {
      outline: none;
      border-color: var(--border-thick);
      box-shadow: 0 0 0 2px var(--cell-selected);
    }

    .chat-buttons {
      display: flex;
      gap: 8px;
      margin-top: 12px;
    }

    .hint-button,
    .send-button {
      padding: 8px 16px;
      border: 1px solid var(--input-border);
      border-radius: 4px;
      background-color: var(--button-background);
      color: var(--button-text);
      cursor: pointer;
      font-weight: 500;
      transition: background-color 0.2s;
    }

    .hint-button:hover,
    .send-button:hover {
      background-color: var(--button-hover);
    }

    .hint-button:disabled,
    .send-button:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }

    .send-button {
      background-color: var(--cell-selected);
      color: var(--text-selected);
    }

    /* Markdown-like formatting in messages */
    .message-content :global(strong) {
      font-weight: bold;
    }

    .message-content :global(em) {
      font-style: italic;
    }

    .message-content :global(ul) {
      margin: 8px 0;
      padding-left: 20px;
    }

    .message-content :global(li) {
      margin: 4px 0;
    }
  `]
})
export class AiAssistantComponent implements OnInit, OnDestroy {
  chatHistory: ChatMessage[] = [];
  currentMessage = '';
  isLoadingHint = false;
  isLoadingChat = false;
  hasActiveSession = false;
  aiStatusText = 'Not initialized';
  aiStatusClass = 'normal';

  private subscriptions: Subscription[] = [];

  constructor(
    private apiService: ApiService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    // Subscribe to user session changes
    this.subscriptions.push(
      this.apiService.userId$.subscribe(userId => {
        this.hasActiveSession = !!userId;
        if (userId) {
          this.loadChatHistory();
          this.checkAiStatus();
        }
        this.cdr.detectChanges();
      })
    );

    // Initialize session if needed
    if (!this.apiService.hasActiveSession()) {
      this.createSession();
    }
  }

  ngOnDestroy(): void {
    this.subscriptions.forEach(sub => sub.unsubscribe());
  }

  createSession(): void {
    this.subscriptions.push(
      this.apiService.createSession().subscribe({
        next: (response) => {
          this.hasActiveSession = true;
          this.updateAiStatus(response.ai_available);
          this.cdr.detectChanges();
        },
        error: (error) => {
          console.error('Failed to create session:', error);
          this.aiStatusText = 'Session creation failed';
          this.aiStatusClass = 'error';
          this.cdr.detectChanges();
        }
      })
    );
  }

  loadChatHistory(): void {
    this.subscriptions.push(
      this.apiService.getChatHistory().subscribe({
        next: (response) => {
          this.chatHistory = response.chat_history || [];
          this.cdr.detectChanges();
        },
        error: (error) => {
          console.error('Failed to load chat history:', error);
        }
      })
    );
  }

  checkAiStatus(): void {
    this.subscriptions.push(
      this.apiService.healthCheck().subscribe({
        next: (response) => {
          this.updateAiStatus(response.ai_available);
          this.cdr.detectChanges();
        },
        error: (error) => {
          console.error('Health check failed:', error);
          this.aiStatusText = 'Connection failed';
          this.aiStatusClass = 'error';
          this.cdr.detectChanges();
        }
      })
    );
  }

  updateAiStatus(aiAvailable: boolean): void {
    if (aiAvailable) {
      this.aiStatusText = 'Arlo ready';
      this.aiStatusClass = 'success';
    } else {
      this.aiStatusText = 'AI features unavailable';
      this.aiStatusClass = 'warning';
    }
  }

  getHint(): void {
    if (!this.hasActiveSession || this.isLoadingHint || this.isLoadingChat) return;

    this.isLoadingHint = true;
    this.cdr.detectChanges();

    this.subscriptions.push(
      this.apiService.getHint().subscribe({
        next: (response) => {
          this.isLoadingHint = false;
          
          if (response.hint) {
            const hintMessage: ChatMessage = {
              role: 'assistant',
              message: `**Hint:** ${response.hint.explanation}`,
              timestamp: response.timestamp
            };
            this.chatHistory.push(hintMessage);
            
            // If hint includes a specific move, add that info
            if (typeof response.hint === 'object' && 'row' in response.hint) {
              const moveMessage: ChatMessage = {
                role: 'system',
                message: `Applied to row ${response.hint.row + 1}, column ${response.hint.col + 1}: ${response.hint.value}`,
                timestamp: response.timestamp
              };
              this.chatHistory.push(moveMessage);
            }
          }
          
          this.cdr.detectChanges();
          this.scrollToBottom();
        },
        error: (error) => {
          this.isLoadingHint = false;
          const errorMessage: ChatMessage = {
            role: 'system',
            message: `**Error:** ${error.message}`,
            timestamp: new Date().toISOString()
          };
          this.chatHistory.push(errorMessage);
          this.cdr.detectChanges();
          this.scrollToBottom();
        }
      })
    );
  }

  sendMessage(): void {
    if (!this.hasActiveSession || !this.currentMessage.trim() || this.isLoadingChat || this.isLoadingHint) return;

    const message = this.currentMessage.trim();
    this.currentMessage = '';
    this.isLoadingChat = true;

    // Add user message to history immediately
    const userMessage: ChatMessage = {
      role: 'user',
      message: message,
      timestamp: new Date().toISOString()
    };
    this.chatHistory.push(userMessage);
    this.cdr.detectChanges();
    this.scrollToBottom();

    this.subscriptions.push(
      this.apiService.sendChatMessage(message).subscribe({
        next: (response) => {
          this.isLoadingChat = false;
          const assistantMessage: ChatMessage = {
            role: 'assistant',
            message: response.response,
            timestamp: response.timestamp
          };
          this.chatHistory.push(assistantMessage);
          this.cdr.detectChanges();
          this.scrollToBottom();
        },
        error: (error) => {
          this.isLoadingChat = false;
          const errorMessage: ChatMessage = {
            role: 'system',
            message: `**Error:** ${error.message}`,
            timestamp: new Date().toISOString()
          };
          this.chatHistory.push(errorMessage);
          this.cdr.detectChanges();
          this.scrollToBottom();
        }
      })
    );
  }

  onInputKeyDown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  formatMessage(message: string): string {
    // Convert markdown-like formatting to HTML
    let formatted = message
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/^- (.*?)$/gm, '• $1')
      .replace(/^(\d+)\. (.*?)$/gm, '<strong>$1.</strong> $2')
      .replace(/\n/g, '<br>');
    
    return formatted;
  }

  formatTime(timestamp: string): string {
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  private scrollToBottom(): void {
    setTimeout(() => {
      const chatMessages = document.querySelector('.chat-messages');
      if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
      }
    }, 100);
  }
}
export interface SudokuCell {
  value: number;
  row: number;
  col: number;
  isGiven: boolean;
  isSelected: boolean;
  isHighlighted: boolean;
  isHint: boolean;
  isError: boolean;
}

export interface SudokuBoard {
  cells: number[][];
  originalBoard?: number[][];
}

export interface PuzzleResponse {
  puzzle: number[][];
  difficulty: number;
  generated_at: string;
}

export interface HintResponse {
  hint: {
    row?: number;
    col?: number;
    value?: number;
    explanation: string;
  };
  timestamp: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  message: string;
  timestamp: string;
}

export interface UserSession {
  user_id: string;
  chat_history: ChatMessage[];
  current_puzzle: number[][] | null;
  current_solution: number[][] | null;
  puzzle_state: number[][] | null;
  theme: string;
  created_at: string;
  last_activity: string;
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
  status: 'success' | 'error';
}

export interface Theme {
  name: string;
  displayName: string;
  colors: ThemeColors;
}

export interface ThemeColors {
  // Main background
  mainBackground: string;
  widgetBackground: string;
  
  // Cell colors
  cellNormal: string;
  cellSelected: string;
  cellHighlighted: string;
  cellHint: string;
  cellError: string;
  
  // Text colors
  textGiven: string;
  textUser: string;
  textSelected: string;
  textHighlighted: string;
  textHint: string;
  textError: string;
  
  // Border colors
  borderThick: string;
  borderThin: string;
  
  // Overlay colors
  successOverlay: string;
  errorOverlay: string;
  successText: string;
  errorText: string;
  
  // AI/Chat colors
  aiLabel: string;
  aiStatusNormal: string;
  aiStatusError: string;
  aiStatusSuccess: string;
  aiStatusWarning: string;
  
  // UI element colors
  buttonBackground: string;
  buttonText: string;
  buttonHover: string;
  inputBackground: string;
  inputText: string;
  inputBorder: string;
  
  // Menu and dialog colors
  dialogBackground: string;
  dialogText: string;
  menuBackground: string;
  menuText: string;
}
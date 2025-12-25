export type VoiceState = 'idle' | 'listening' | 'processing' | 'speaking';

export interface AssistantState {
  state: VoiceState;
  recognizedText?: string;
  speakingText?: string;
  isInputOpen: boolean;
}


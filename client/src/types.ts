export interface Document {
  id: string;
  title: string;
  content: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentState {
  content: string;
  version: number;
}

export interface TextChangeData {
  documentId: string;
  delta: Delta;
  version: number;
}

export interface UserJoinedData {
  userId: string;
  users: string[];
}

export interface Delta {
  ops?: DeltaOperation[];
}

export interface DeltaOperation {
  retain?: number;
  insert?: string | object;
  delete?: number;
}


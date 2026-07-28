// Mirrors app/schemas/*.py on the FastAPI backend.

export interface User {
  id: string;
  name: string;
  email: string;
  created_at: string;
  updated_at: string;
}

export interface UserCreate {
  name: string;
  email: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface Home {
  id: string;
  user_id: string;
  name: string;
  address: string;
  created_at: string;
  updated_at: string;
}

export interface HomeCreate {
  name: string;
  address: string;
}

export interface HomeUpdate {
  name?: string;
  address?: string;
}

export interface Room {
  id: string;
  home_id: string;
  name: string;
  created_at: string;
  updated_at: string;
}

export interface RoomCreate {
  name: string;
}

export interface RoomUpdate {
  name?: string;
}

export interface Appliance {
  id: string;
  room_id: string;
  name: string;
  brand: string | null;
  model: string | null;
  serial_number: string | null;
  purchase_date: string | null;
  installation_date: string | null;
  warranty_expiration_date: string | null;
  status: string | null;
  notes: string | null;
  appliance_type: string | null;
  created_at: string;
  updated_at: string;
}

export interface ApplianceCreate {
  name: string;
  brand?: string | null;
  model?: string | null;
  serial_number?: string | null;
  purchase_date?: string | null;
  installation_date?: string | null;
  warranty_expiration_date?: string | null;
  status?: string | null;
  notes?: string | null;
  appliance_type?: string | null;
}

export type ApplianceUpdate = Partial<ApplianceCreate>;

export interface Manual {
  id: string;
  appliance_id: string;
  filename: string;
  file_path: string;
  file_size: number;
  uploaded_at: string;
}

export interface ManualCreate {
  filename: string;
  file_path: string;
  file_size: number;
}

export interface ManualUpdate {
  filename?: string;
}

export interface MaintenanceRecord {
  id: string;
  appliance_id: string;
  maintenance_type: string;
  description: string | null;
  cost: string | null;
  performed_at: string | null;
  next_due_date: string | null;
  interval_days: number | null;
  created_at: string;
  updated_at: string;
}

export interface MaintenanceRecordCreate {
  maintenance_type: string;
  description?: string | null;
  cost?: number | null;
  performed_at?: string | null;
  next_due_date?: string | null;
  interval_days?: number | null;
}

export type MaintenanceRecordUpdate = Partial<MaintenanceRecordCreate>;

export interface Reminder {
  id: string;
  user_id: string;
  title: string;
  reminder_type: "warranty" | "maintenance" | "custom";
  appliance_id: string | null;
  maintenance_record_id: string | null;
  due_date: string;
  status: "pending" | "sent" | "dismissed";
  sent_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ReminderUpdate {
  status?: "pending" | "sent" | "dismissed";
}

export interface ChatResponse {
  response: string;
  conversation_id: string;
}

export interface ConversationResponse {
  id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
}

export interface MessageResponse {
  id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

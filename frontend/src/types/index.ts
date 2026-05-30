export interface Teacher {
  id: number;
  name: string;
  code: string;
  max_hours_per_week: number;
  max_hours_per_day: number;
}

export interface Subject {
  id: number;
  name: string;
  code: string;
  hours_per_week: number;
  requires_lab: boolean;
}

export interface SchoolGroup {
  id: number;
  name: string;
  code: string;
  size: number;
  year: number;
}

export interface Room {
  id: number;
  name: string;
  code: string;
  capacity: number;
  is_lab: boolean;
}

export interface TimeSlot {
  id: number;
  day: string;
  start_hour: number;
  start_minute: number;
  end_hour: number;
  end_minute: number;
}

export interface Lesson {
  id: number;
  subject_id: number;
  teacher_id: number;
  group_id: number;
  hours_per_week: number;
  preferred_room_type: string | null;
  fixed_slot: number | null;
}

export interface ConstraintData {
  id?: number;
  type: string;
  data: Record<string, unknown>;
  is_hard: boolean;
  weight: number;
  enabled?: boolean;
}

export interface ScheduledLesson {
  lesson_id: number;
  slot_index: number;
  room_id: number;
  subject_name: string;
  teacher_name: string;
  group_name: string;
  room_name: string;
  day: string;
  start_time: string;
  end_time: string;
}

export interface Schedule {
  id: number;
  name: string;
  score: number;
  lessons: ScheduledLesson[];
}

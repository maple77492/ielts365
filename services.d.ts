/** Future opt-in adapters. Never include provider secrets in the client. */
export interface Lesson {
  title: string
  body: string
}
export interface CourseSource {
  /** Days 1–365. Validate with validCourse. Local edits always take priority. */
  load(day: number, signal?: AbortSignal): Promise<Lesson | null>
}

export interface Snapshot<T> {
  revision: string
  data: T
}
export interface PrivateSync<T> {
  /** Server derives owner from the authenticated session. Validate before import. */
  pull(): Promise<Snapshot<T> | null>
  /** null creates only. Reject stale writes and ask the learner to resolve conflicts. */
  push(data: T, expectedRevision: string | null): Promise<
    { saved: true, revision: string } | { saved: false, conflict: true }
  >
}

export interface Tutor {
  /** Send only explicitly selected text to an authenticated backend. */
  explain(input: { day: number, question: string, excerpt?: string },
          signal?: AbortSignal): Promise<{ feedback: string }>
}

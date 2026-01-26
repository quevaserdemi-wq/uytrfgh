// src/verifier/trace.ts
export interface TraceEvent {
  type: string;
  timestamp: number;
  data?: any;
}

export interface Trace {
  traceId: string;
  events: TraceEvent[];
}

export class InMemoryTrace {
  public trace: Trace;

  constructor(options?: { maxEvents?: number; meta?: any }) {
    this.trace = {
      traceId: `trace_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      events: []
    };
  }

  addEvent(event: TraceEvent): void {
    this.trace.events.push(event);
  }
}
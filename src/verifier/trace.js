export class InMemoryTrace {
    constructor(options) {
        this.trace = {
            traceId: `trace_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
            events: []
        };
    }
    addEvent(event) {
        this.trace.events.push(event);
    }
}

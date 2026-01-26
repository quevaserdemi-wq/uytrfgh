export function invNoExternalWrites(trace) {
    // Check for external writes in trace
    const externalWrites = trace.events.filter((e) => e.type === 'external_write');
    return {
        name: 'no-external-writes',
        holds: externalWrites.length === 0,
        proof: externalWrites.length === 0 ? 'No external writes detected' : `${externalWrites.length} external writes found`
    };
}

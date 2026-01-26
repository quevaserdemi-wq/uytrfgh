export class KBPSClient {
    baseUrl;
    apiKey;
    timeoutMs;
    constructor(config) {
        this.baseUrl = config.baseUrl.replace(/\/$/, "");
        this.apiKey = config.apiKey;
        this.timeoutMs = config.timeoutMs ?? 10000;
    }
    headers() {
        const headers = {};
        if (this.apiKey) {
            headers.Authorization = `Bearer ${this.apiKey}`;
        }
        return headers;
    }
}

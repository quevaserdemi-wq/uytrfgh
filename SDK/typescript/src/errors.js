export class KBPSError extends Error {
    code;
    details;
    constructor(message, code = "KBPS_ERROR", details) {
        super(message);
        this.name = "KBPSError";
        this.code = code;
        this.details = details;
    }
}
export function wrapAxiosError(error) {
    if (error instanceof KBPSError) {
        return error;
    }
    const maybeAxios = error;
    const status = maybeAxios?.response?.status;
    const statusText = maybeAxios?.response?.statusText;
    const baseMessage = maybeAxios?.message ?? "Request failed";
    const message = status ? `${status} ${statusText ?? ""}`.trim() : baseMessage;
    return new KBPSError(message, "HTTP_ERROR", {
        status,
        statusText,
        data: maybeAxios?.response?.data,
        original: error,
    });
}

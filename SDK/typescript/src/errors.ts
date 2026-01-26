type AxiosLikeError = {
  message?: string;
  response?: {
    status?: number;
    statusText?: string;
    data?: unknown;
  };
};

export class KBPSError extends Error {
  readonly code: string;
  readonly details?: unknown;

  constructor(message: string, code = "KBPS_ERROR", details?: unknown) {
    super(message);
    this.name = "KBPSError";
    this.code = code;
    this.details = details;
  }
}

export function wrapAxiosError(error: unknown): KBPSError {
  if (error instanceof KBPSError) {
    return error;
  }
  const maybeAxios = error as AxiosLikeError;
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

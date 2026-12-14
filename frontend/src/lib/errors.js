// FastAPI returns `detail` as a string for HTTPException and as a list for
// validation errors; keep both readable in alerts.
export const formatError = (detail, fallback) => {
    if (typeof detail === "string") return detail;
    if (detail) return JSON.stringify(detail);
    return fallback;
};

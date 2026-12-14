// The API stores due dates as naive UTC datetimes; <input type="date"> works in
// local calendar days. The forms only need the day part.
export const dateInputToPayload = (value) => (value ? `${value}T00:00:00` : null);

export const dueDateToInput = (value) => (value ? value.slice(0, 10) : "");

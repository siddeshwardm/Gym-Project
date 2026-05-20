const MONTHS_SHORT = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
] as const;

function pad2(value: number): string {
  return String(value).padStart(2, "0");
}

// Minimal replacements for `date-fns` used in this project.
// Supported tokens (only what we currently use): yyyy, MMM, MM, dd, h, mm, a
export function format(date: Date, pattern: string): string {
  if (!(date instanceof Date) || Number.isNaN(date.getTime())) return "Invalid Date";

  const hours24 = date.getHours();
  const hours12 = hours24 % 12 === 0 ? 12 : hours24 % 12;
  const minutes = date.getMinutes();
  const month = date.getMonth();
  const day = date.getDate();
  const year = date.getFullYear();
  const ampm = hours24 >= 12 ? "PM" : "AM";

  return pattern.replace(/yyyy|MMM|MM|dd|h|mm|a/g, (token) => {
    switch (token) {
      case "yyyy":
        return String(year);
      case "MMM":
        return MONTHS_SHORT[month] ?? "";
      case "MM":
        return pad2(month + 1);
      case "dd":
        return pad2(day);
      case "h":
        return String(hours12);
      case "mm":
        return pad2(minutes);
      case "a":
        return ampm;
      default:
        return token;
    }
  });
}

export function parseISO(isoString: string): Date {
  // For our usage (API timestamps), native Date parsing is sufficient.
  return new Date(isoString);
}


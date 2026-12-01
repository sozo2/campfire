export function formatAmount(value) {
  const negative = value.startsWith("-");
  const [whole, fraction = "00"] = (negative ? value.slice(1) : value).split(".");
  const withCommas = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const formatted = `${withCommas}.${fraction}`;
  return negative ? `(${formatted})` : formatted;
}

export const number = (value, digits = 0) => value == null ? '—'
  : new Intl.NumberFormat('fa-IR', { maximumFractionDigits: digits }).format(value);

export const date = (value) => new Intl.DateTimeFormat('fa-IR', {
  day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Tehran',
}).format(new Date(value));

export function summarize(rows) {
  const valid = rows.filter((row) => row.score != null && Number.isFinite(Number(row.score)));
  const credits = valid.reduce((total, row) => total + (Number(row.credits) || 1), 0);
  return {
    count: rows.length,
    average: credits ? valid.reduce((sum, row) => sum + Number(row.score) * (Number(row.credits) || 1), 0) / credits : null,
    best: valid.length ? Math.max(...valid.map((row) => Number(row.score))) : null,
    passed: valid.filter((row) => Number(row.score) >= 10).length,
  };
}

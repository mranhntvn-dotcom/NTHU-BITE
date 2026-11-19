export function wholeTwd(text: string, optional = false): number | undefined {
  const value = text.trim();
  if (!value && optional) return undefined;
  if (!/^\d+$/.test(value)) throw new Error('Enter a whole TWD amount from 1 to 3000.');
  const number = Number(value);
  if (!Number.isSafeInteger(number) || number < 1 || number > 3000) {
    throw new Error('Enter a whole TWD amount from 1 to 3000.');
  }
  return number;
}

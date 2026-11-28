import { describe, expect, it } from 'vitest';
import { endMinutes } from './timeline';

describe('endMinutes', () => {
  it('converts an ordinary time to minutes since midnight', () => {
    expect(endMinutes('14:30')).toBe(14 * 60 + 30);
  });

  it('treats "00:00" as the end of the day (1440), not its start', () => {
    expect(endMinutes('00:00')).toBe(24 * 60);
  });

  it('handles the last minute before midnight normally', () => {
    expect(endMinutes('23:59')).toBe(23 * 60 + 59);
  });
});

import { describe, it, expect } from 'vitest';
import { getItem } from '../src/catalog.js';

describe('catalog', () => {
  it('價格跟網頁一致', () => {
    expect(getItem('love-like-you').price).toBe(100);
    expect(getItem('sabzeruz').price).toBe(120);
    expect(getItem('fontaine-easy').price).toBe(100);
    expect(getItem('fontaine-medium').price).toBe(150);
    expect(getItem('fontaine-duet').price).toBe(150);
    expect(getItem('my-dearest').price).toBe(120);
    expect(getItem('jinsei-yume-darake').price).toBe(100);
    expect(getItem('we-are-number-one').price).toBe(80);
    expect(getItem('wish-upon-a-star').price).toBe(120);
    expect(getItem('wish-easy-staff').price).toBe(80);
    expect(getItem('wish-easy-jianpu').price).toBe(80);
    expect(getItem('tong-nian').price).toBe(80);
    expect(getItem('white-christmas').price).toBe(80);
    expect(getItem('cant-help-simple').price).toBe(80);
    expect(getItem('cant-help-medium').price).toBe(100);
    expect(getItem('butterfly-duet').price).toBe(150);
    expect(getItem('butterfly-duet-medium').price).toBe(200);
    expect(getItem('butterfly-easy-staff').price).toBe(80);
    expect(getItem('butterfly-easy-jianpu').price).toBe(80);
    expect(getItem('butterfly-solo').price).toBe(120);
    expect(getItem('snowman-staff').price).toBe(100);
    expect(getItem('snowman-jianpu').price).toBe(80);
    expect(getItem('senbonzakura-jianpu').price).toBe(80);
    expect(getItem('senbonzakura-easy').price).toBe(80);
    expect(getItem('senbonzakura-medium').price).toBe(100);
    expect(getItem('lianren-jianpu').price).toBe(80);
    expect(getItem('lianren-easy').price).toBe(80);
    expect(getItem('lianren-medium').price).toBe(100);
    expect(getItem('sanbai-jianpu').price).toBe(80);
    expect(getItem('sanbai-easy').price).toBe(80);
    expect(getItem('sanbai-medium').price).toBe(100);
    expect(getItem('dream-jianpu').price).toBe(80);
    expect(getItem('dream-easy').price).toBe(80);
    expect(getItem('dream-medium').price).toBe(100);
    expect(getItem('umi-easy-staff').price).toBe(80);
    expect(getItem('umi-easy-jianpu').price).toBe(80);
    expect(getItem('umi-original').price).toBe(100);
  });
  it('不存在的商品回傳 null', () => {
    expect(getItem('nope')).toBeNull();
    expect(getItem('toString')).toBeNull();
  });
});

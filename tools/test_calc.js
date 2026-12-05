// Ҳисоблагич формулаларини синаш: node tools/test_calc.js
const C = require('../assets/calc.js');
let fail = 0;
function near(name, got, want, tol){ const ok = Math.abs(got - want) <= (tol || 0.5); console.log((ok ? 'OK  ' : 'FAIL') + ' ' + name + ': ' + got.toFixed(2) + ' (кутилган ' + want + ')'); if (!ok) fail++; }

// 1) 10 млн, 24%, 12 ой, капитализациясиз: 10 000 000 × 24% = 2 400 000
let d = C.deposit({ amount: 10e6, rate: 24, months: 12, cap: false });
near('Оддий фоиз, 12 ой', d.interest, 2400000);
near('Оддий фоиз, жами', d.total, 12400000);

// 2) Капитализация билан: 10 000 000 × 1.02^12 = 12 682 417.95
d = C.deposit({ amount: 10e6, rate: 24, months: 12, cap: true });
near('Капитализация, жами', d.total, 12682417.95);
near('Самарали ставка', d.effective, 26.824, 0.01);

// 3) Тўлдириш: 1 млн, 12%, 3 ой, ҳар ой 1 млн, капитализациясиз
// 1-ой: 1 000 000 × 1% = 10 000, кейин +1 млн → 2 млн; 2-ой: 20 000, +1 млн → 3 млн; 3-ой: 30 000 (тўлдириш йўқ)
d = C.deposit({ amount: 1e6, rate: 12, months: 3, topup: 1e6, cap: false });
near('Тўлдириш, фоиз', d.interest, 60000);
near('Тўлдириш, киритилган', d.invested, 3000000);
near('Тўлдириш, жами', d.total, 3060000);

// 4) Валюта: 100 USD, курс 12 084.47 → 1 208 447 сўм; 1 000 RUB (номинал 1, курс 150) → USD
const items = [{ ccy: 'USD', rate: 12084.47, nominal: 1 }, { ccy: 'RUB', rate: 150, nominal: 1 }, { ccy: 'JPY', rate: 80, nominal: 1 }];
near('USD → UZS', C.convert(100, 'USD', 'UZS', items), 1208447);
near('UZS → USD', C.convert(1208447, 'UZS', 'USD', items), 100, 0.001);
near('RUB → USD', C.convert(1000, 'RUB', 'USD', items), 1000 * 150 / 12084.47, 0.001);
console.log(fail ? fail + ' та хато' : 'Ҳаммаси тўғри');
process.exit(fail ? 1 : 0);

/* Омонат ва валюта ҳисоб-китоблари. Формулалар очиқ, tools/test_calc.js да синалган.
 *
 * ОМОНАТ (ойлик ҳисоб):
 *   r = йиллик фоиз / 100 / 12 (ойлик ставка)
 *   Ҳар ой: фоиз = қолдиқ × r
 *     капитализация бор бўлса  → фоиз қолдиққа қўшилади (мураккаб фоиз);
 *     капитализация йўқ бўлса  → фоиз алоҳида тўпланади (оддий фоиз).
 *   Ой охирида ойлик тўлдириш қолдиққа қўшилади (биринчи ойдан бошлаб, охирги ойдан ташқари).
 *   Самарали йиллик даромад = (1 + r)^12 − 1 (капитализация билан), акс ҳолда йиллик фоизнинг ўзи.
 *
 * ВАЛЮТА: сумма × (A валюта курси / A номинали) / (B курси / B номинали). Сўм курси = 1.
 */
(function(root){
  function deposit(o){
    var amount = +o.amount || 0, rate = +o.rate || 0, months = Math.max(0, Math.round(+o.months || 0)), topup = +o.topup || 0, cap = !!o.cap;
    var r = rate / 100 / 12, bal = amount, interest = 0, added = 0, rows = [];
    for (var m = 1; m <= months; m++){
      var it = bal * r;
      interest += it;
      if (cap) bal += it;
      if (topup && m < months){ bal += topup; added += topup; }
      rows.push({ m: m, interest: it, balance: cap ? bal : bal + interest });
    }
    var total = cap ? bal : bal + interest;
    return { total: total, interest: interest, invested: amount + added, rows: rows,
      effective: cap ? (Math.pow(1 + r, 12) - 1) * 100 : rate };
  }
  function convert(sum, from, to, items){
    function per(c){ if (c === 'UZS') return 1; for (var i = 0; i < items.length; i++) if (items[i].ccy === c) return items[i].rate / (items[i].nominal || 1); return null; }
    var a = per(from), b = per(to);
    if (a == null || b == null) return null;
    return (+sum || 0) * a / b;
  }
  var api = { deposit: deposit, convert: convert };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Calc = api;
})(this);

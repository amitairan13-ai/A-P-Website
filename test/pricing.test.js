const test = require('node:test');
const assert = require('node:assert');
const { dormbookEstimate } = require('../website/pricing.js');

test('DormBook bed fee: free up to 100, ₹200 per started extra 100', () => {
  assert.equal(dormbookEstimate(0, 400, 1).bedFee, 0);
  assert.equal(dormbookEstimate(100, 400, 1).bedFee, 0);
  assert.equal(dormbookEstimate(101, 400, 1).bedFee, 200);
  assert.equal(dormbookEstimate(200, 400, 1).bedFee, 200);
  assert.equal(dormbookEstimate(250, 400, 1).bedFee, 400);
});

test('DormBook commission: 1% at ₹500 or less, 2% above', () => {
  assert.deepEqual(dormbookEstimate(10, 500, 10), { bedFee: 0, pct: 1, perCheckin: 5, commission: 50 });
  assert.deepEqual(dormbookEstimate(10, 501, 1), { bedFee: 0, pct: 2, perCheckin: 10.02, commission: 10.02 });
  assert.equal(dormbookEstimate(10, 0, 5).commission, 0);
});

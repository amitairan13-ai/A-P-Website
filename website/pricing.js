// DormBook pricing rules as stated by the owner. Shared by the page and test/pricing.test.js.
(function (root) {
  function dormbookEstimate(beds, nightly, checkins) {
    const extraBlocks = Math.ceil(Math.max(0, beds - 100) / 100); // shortcut: assumes a started block of 100 is charged in full, confirm with owner
    const pct = nightly <= 500 ? 1 : 2;
    const perCheckin = (nightly * pct) / 100;
    return { bedFee: extraBlocks * 200, pct, perCheckin, commission: perCheckin * checkins };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { dormbookEstimate };
  else root.dormbookEstimate = dormbookEstimate;
})(this);

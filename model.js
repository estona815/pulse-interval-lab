"use strict";

function trial(gap, tau = 20, pulse = 4, threshold = 6) {
  const limit = tau * Math.log(pulse / (threshold - pulse));
  const residual = pulse * Math.exp(-gap / tau);
  return { limit, residual, peak: pulse + residual, fires: gap <= limit };
}

function observe(ticks, unit) {
  if (!Number.isInteger(ticks) || ticks<0 || ticks>4000 || ![10,100].includes(unit)) throw RangeError();
  const center = Math.floor((ticks + unit/2)/unit)*unit*2;
  const report = center/200;
  const low = Math.max(0,center-unit)/200, high = Math.min(8000,center+unit)/200;
  const limit = trial(0).limit;
  const label = low>limit ? 'Below threshold' : high<=limit ? 'Fires' : 'Could go either way';
  return {report,low,high,label,point:trial(report).fires,actual:trial(ticks/100).fires};
}
if(typeof module!=='undefined')module.exports={observe};

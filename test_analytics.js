// Run with node test_analytics.js
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const core = script.split('function render()')[0];
const context = { structuredClone, localStorage: { getItem: () => null }, console };
vm.createContext(context);
vm.runInContext(core, context);
assert.equal(vm.runInContext('v().health', context), 94);
assert.equal(vm.runInContext('sessions().length', context), 12);
assert.equal(vm.runInContext('risks().length', context), 3);
assert.ok(vm.runInContext('forecast().change < 0', context));
vm.runInContext("v().telemetry = [{date:'2026-01-01',capacity_kwh:71},{date:'2026-01-31',capacity_kwh:69}]", context);
assert.ok(vm.runInContext('forecast().change < 0', context));
assert.equal(vm.runInContext("series(30,'health').length", context), 2);
console.log('Battery analytics checks: OK');

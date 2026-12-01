import { test } from "node:test";
import assert from "node:assert/strict";
import { keepOutermost } from "./outermost.ts";

const setup = () => {
  const calls = [];
  class Icon {
    async _set(x) {
      calls.push(`base:${x}`);
    }
  }
  keepOutermost(Icon.prototype, "_set", async function (x) {
    calls.push(`after:${x}:${this instanceof Icon}`);
  });
  return { Icon, calls };
};

test("runs after the method it wraps", async () => {
  const { Icon, calls } = setup();
  await new Icon()._set(1);
  assert.deepEqual(calls, ["base:1", "after:1:true"]);
});

// What Cupertino Icons does: assign its own function and never call the previous one.
test("still runs when a later script replaces the method", async () => {
  const { Icon, calls } = setup();
  Icon.prototype._set = async function (x) {
    calls.push(`replacement:${x}`);
  };
  await new Icon()._set(2);
  assert.deepEqual(calls, ["replacement:2", "after:2:true"]);
});

test("a later script that wraps the method does not recurse", async () => {
  const { Icon, calls } = setup();
  const previous = Icon.prototype._set;
  Icon.prototype._set = async function (x) {
    await previous.call(this, x);
    calls.push(`wrapper:${x}`);
  };
  await new Icon()._set(3);
  assert.deepEqual(calls.filter((c) => c.startsWith("base")), ["base:3"]);
  assert.equal(calls.at(-1), "after:3:true");
});

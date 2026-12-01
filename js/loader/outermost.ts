// Run `after` once proto[name] has finished, and keep doing so when another script later
// ASSIGNS proto[name]. Cupertino Icons replaces ha-icon's _setCustomPath without calling the
// previous one, so a plain wrapper survived only when this module happened to load second.
// A later script that wraps instead makes `after` run twice, so `after` must be repeatable.
export const keepOutermost = (proto, name, after) => {
  const wrap = (fn) =>
    async function (...args) {
      await fn?.apply(this, args);
      await after.apply(this, args);
    };
  let current = wrap(proto[name]);
  Object.defineProperty(proto, name, {
    configurable: true,
    get: () => current,
    set: (fn) => {
      current = wrap(fn);
    },
  });
};

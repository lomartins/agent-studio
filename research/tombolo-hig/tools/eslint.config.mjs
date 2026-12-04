// Static check for the mockup JS (concatenated in build order, as index.html runs it): undefined names,
// redeclarations, duplicate keys, unused top-level names. Run: ./lint-mockup.sh
import globals from "globals";
export default [{
  languageOptions: {ecmaVersion: 2024, sourceType: "script", globals: {...globals.browser}},
  rules: {"no-undef": "error", "no-redeclare": ["error", {builtinGlobals: false}], "no-dupe-keys": "error", "no-unreachable": "error",
    "no-unused-vars": ["warn", {args: "none", caughtErrors: "none", vars: "all"}]}
}];

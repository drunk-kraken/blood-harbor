(function () {
  "use strict";
  // Blood error decoder, by The Drunk Kraken. Matches run in the browser only; nothing pasted here is sent anywhere.
  var rules = [
    { re: /let mut.{0,40}removed|\blet mut\b/i, title: "let mut was removed", fix: "Locals are mutable by default in Blood. Delete mut and write let.", ex: "let n = 0" },
    { re: /unbound_name:\s*`?Some\b|Some\(x\) is \.Some/i, title: "Some needs a leading dot", fix: "Blood writes option and result variants with a leading dot.", ex: ".Some(1)" },
    { re: /unbound_name:\s*`?(Ok|Err|None)\b/i, title: "Variant written without the leading dot", fix: "Option and result variants start with a dot in Blood.", ex: ".None, .Ok(x), .Err(e)" },
    { re: /a path uses dots|\bstd::/i, title: "Paths use dots, not ::", fix: "Replace :: with . in paths.", ex: "std.text.join(parts, \", \")" },
    { re: /has no import|Blood has no `?import/i, title: "Blood has no import", fix: "Write the full path of a name where you use it. Delete the import line.", ex: "std.text.trim(s)" },
    { re: /str has no \+/i, title: "Strings are not joined with +", fix: "Interpolate the values, or append to an owned copy.", ex: "\"${a}${b}\"" },
    { re: /no as cast|\bas\b.{0,30}cast/i, title: "Blood has no as cast", fix: "Use the conversion method for the target type.", ex: "x.to_u8()" },
    { re: /block comments/i, title: "Blood has no /* */ comments", fix: "Write each comment line with //.", ex: "// comment" },
    { re: /String is str|`String`/, title: "The string type is str", fix: "Replace String with str.", ex: "fn greet() -> str" },
    { re: /region is a keyword|r#region/, title: "region is a keyword", fix: "If you need region as a name, write it as a raw identifier.", ex: "fn r#region()" },
    { re: /duplicate_definition/i, title: "Two definitions share a name", fix: "A test and a function cannot share a name. Rename one of them.", ex: "test \"c works\" next to fn c" },
    { re: /moved_read_param|cannot move out of read parameter/i, title: "Moving out of a borrowed parameter", fix: "Parameters borrow by default. If the function must own the value, declare the parameter with move (and pass move at call sites), or clone it.", ex: "pub fn k(move v: Vec<u64>) -> Vec<u64>" },
    { re: /service_wiring|needs `[^`]+`, which the enclosing definition does not hold/i, title: "Missing needs", fix: "Host access is declared. Add a needs clause after the return type, or provide an implementation.", ex: "needs { std.sys.Fs }" },
    { re: /unhandled_failure|is not handled here/i, title: "Unhandled failure", fix: "Add the error to the function's fails clause, handle it with try/catch, or use ?? with a fallback. Inside a test block no fails clause is needed.", ex: "fails { std.Overflow, std.Malformed }" },
    { re: /untyped_literal|literal has no type/i, title: "Untyped literal", fix: "Give the literal a type: annotate the binding, add a suffix, or type the field or parameter it fills.", ex: "let n: u64 = 0   or   1u64" },
    { re: /no Blood workspace or package found/i, title: "No project found", fix: "blood check, blood test and blood build must run inside a project. Create one with blood new, then cd into it.", ex: "blood new app && cd app" },
    { re: /integer_overflow/i, title: "Runtime trap: integer overflow", fix: "+, - or * overflowed. Use a wider type, check first, or use @overflow(wrap) where wrapping is intended.", ex: "@overflow(wrap)" },
    { re: /division_by_zero/i, title: "Runtime trap: division by zero", fix: "The divisor was 0. Check the divisor before dividing.", ex: "if d != 0 { n / d } else { 0 }" },
    { re: /bounds_check/i, title: "Runtime trap: index out of bounds", fix: "The index was past the end. Use get, which returns an option, or check the index against the length.", ex: "v.get(i)?" },
    { re: /utf8_boundary/i, title: "Runtime trap: slice cuts a character", fix: "A string slice landed inside a multi-byte character. Slice at a character boundary.", ex: "s.floor_char_boundary(...) or s.chars()" },
    { re: /assertion_failed/i, title: "A test assertion failed", fix: "An assert in a test was false. Read the printed values to see which side differs.", ex: "blood test -k name" }
  ];

  function ready(fn) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fn);
    else fn();
  }

  ready(function () {
    var input = document.getElementById("decoder-input");
    var button = document.getElementById("decoder-run");
    var out = document.getElementById("decoder-out");
    if (!input || !button || !out) return;

    function line(tag, cls, text) {
      var el = document.createElement(tag);
      if (cls) el.className = cls;
      el.textContent = text;
      return el;
    }

    function decode() {
      var text = input.value || "";
      while (out.firstChild) out.removeChild(out.firstChild);
      if (!text.trim()) {
        out.appendChild(line("p", "note", "Paste a Blood compiler error or runtime trap first."));
        return;
      }
      var hits = rules.filter(function (r) { return r.re.test(text); });
      if (!hits.length) {
        out.appendChild(line("p", null, "No match in this decoder yet. The compiler message usually names the fix; the common errors guide lists more of them."));
      }
      hits.forEach(function (r) {
        var box = document.createElement("div");
        box.className = "decoder-hit";
        box.appendChild(line("h3", null, r.title));
        box.appendChild(line("p", null, r.fix));
        var pre = document.createElement("pre");
        pre.appendChild(line("code", null, r.ex));
        box.appendChild(pre);
        out.appendChild(box);
      });
      count();
    }

    function count() {
      try {
        if (location.hostname !== "drunk-kraken.github.io") return;
        var day = new Date(Date.now() - 3 * 60 * 60 * 1000).toISOString().slice(0, 10);
        fetch("https://abacus.jasoncameron.dev/hit/drunk-kraken.github.io/clicks-decoder-" + day, {
          method: "GET", keepalive: true, credentials: "omit", referrerPolicy: "no-referrer"
        }).catch(function () {});
      } catch (e) {}
    }

    button.addEventListener("click", decode);
    input.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") decode();
    });
    document.querySelectorAll("[data-decoder-sample]").forEach(function (b) {
      b.addEventListener("click", function () {
        input.value = b.getAttribute("data-decoder-sample") || "";
        decode();
      });
    });
  });
})();

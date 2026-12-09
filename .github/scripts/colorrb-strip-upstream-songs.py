"""Remove upstream demo song bytes from the browser engine build."""
import re
from pathlib import Path


path = Path("crates/orb-web-demo/src/lib.rs")
source = path.read_text(encoding="utf-8")

song_block = re.compile(
    r"(?ms)^/// The shipped corpus songs the page offers \(tests/songs/shipped\)\.\n"
    r"const SONGS: \[\(&str, &\[u8\]\); 3\] = \[\n.*?^\];\n\n"
)
matches = list(song_block.finditer(source))
if len(matches) != 1 or matches[0].group(0).count("include_bytes!") != 3:
    raise SystemExit("Expected the three upstream shipped song fixtures exactly once")
source = song_block.sub("", source, count=1)

builtin_methods = """    /// The names of the songs built in.
    pub fn songs() -> Vec<String> {
        SONGS.iter().map(|(n, _)| n.to_string()).collect()
    }

    /// Opens built-in song `i`.
    pub fn load_builtin(&mut self, i: usize) -> Result<(), JsValue> {
        let (_, b) = SONGS.get(i).ok_or("no such song")?;
        self.load_file(b)
    }

"""
if source.count(builtin_methods) != 1:
    raise SystemExit("Expected the upstream built-in song methods exactly once")
source = source.replace(builtin_methods, "", 1)

if "tests/songs/shipped" in source or "SONGS" in source:
    raise SystemExit("Upstream song references remain in the browser engine source")

path.write_text(source, encoding="utf-8")

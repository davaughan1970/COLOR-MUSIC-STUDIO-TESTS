from pathlib import Path

source_path = Path("crates/orb-web-demo/src/lib.rs")
source = source_path.read_text(encoding="utf-8")
needle = """    pub fn stop(&mut self) {
        self.send(Command::Stop);
    }
"""
addition = needle + """\n    /// Locates the current song to a ReBirth tick position.\n    pub fn seek(&mut self, tick: u32) {\n        self.send(Command::Locate(tick));\n    }\n"""
if source.count(needle) != 1:
    raise SystemExit("Expected one Demo::stop method; upstream API changed")
source_path.write_text(source.replace(needle, addition, 1), encoding="utf-8")

from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn drum_params(&mut self) -> String {
        let s = *self.player.snapshot();
        if s.pending || s.generation == 0 { return "[null,null]".into(); }
        format!("[{:?},{:?}]", s.live[3].as_slice(), s.live[4].as_slice())
    }

'''+anchor)
p.write_text(s)

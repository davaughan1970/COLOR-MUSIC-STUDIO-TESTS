from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn mixer_live(&mut self) -> String {
        let s = *self.player.snapshot();
        if s.pending || s.generation == 0 { return "null".into(); }
        let m = s.mixer;
        let channels = m.channels.map(|c| [c.level, c.pan, c.dist, c.send, c.enabled]);
        format!("[{}, {:?}]", m.master, channels)
    }

'''+anchor)
p.write_text(s)

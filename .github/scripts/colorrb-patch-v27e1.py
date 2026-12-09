from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn params303(&mut self) -> String {
        let s = *self.player.snapshot();
        let values: Vec<String> = (1..=2).map(|k| {
            if s.pending || s.generation == 0 { return "null".into(); }
            s.live[k].as_slice().get(2..9).map_or("null".into(), |v| format!("{:?}", v))
        }).collect();
        format!("[{}]", values.join(","))
    }

'''+anchor)
p.write_text(s)

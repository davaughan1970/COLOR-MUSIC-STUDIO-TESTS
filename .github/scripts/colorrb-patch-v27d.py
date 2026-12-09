from pathlib import Path
p=Path("crates/orb-web-demo/src/lib.rs")
s=p.read_text()
anchor="    pub fn poll(&mut self) -> String {"
assert s.count(anchor)==1
s=s.replace(anchor, '''    pub fn active_patterns(&mut self) -> String {
        let s = *self.player.snapshot();
        let values: Vec<String> = s.patterns.iter().map(|p| {
            if s.pending || s.generation == 0 { return "null".into(); }
            p.filter(|v| *v < 32).map_or("null".into(), |v| v.to_string())
        }).collect();
        format!("[{}]", values.join(","))
    }

'''+anchor)
p.write_text(s)
